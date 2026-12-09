#!/usr/bin/env python3
"""
Derive a working palette from the footage.

    python extract_palette.py 01_input/clip.mp4

Finds the colour that genuinely stands out in the A-roll, then derives the four
values the style uses everywhere: a bright vibrant, a deep vibrant, a near-white
and a near-black. Prints contrast ratios so nothing unreadable gets picked.

Use this when the content has no brand of its own - a client's podcast, a reel
cut from someone else's footage. Branded work takes its accent from the brand
file instead.
"""
from __future__ import annotations

import argparse
import colorsys
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, project_root, run  # noqa: E402

try:
    from PIL import Image
except ImportError:
    die("Pillow is needed: pip install pillow")

# Skin occupies a broad warm band. It is the biggest saturated area in most
# talking-head footage and it is never the design accent, so it is excluded.
SKIN_HUE = (0.015, 0.11)


def luminance(rgb) -> float:
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(x) for x in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def hexof(rgb) -> str:
    return "#%02X%02X%02X" % tuple(max(0, min(255, int(round(c)))) for c in rgb)


def dominant_hue(frames: list[Path], skip_skin: bool) -> tuple[float, float]:
    """Returns the standout hue and the share of the frame it covers."""
    buckets = [0.0] * 36
    counts = [0] * 36
    total = 0
    for f in frames:
        im = Image.open(f).convert("RGB").resize((160, 90))
        for r, g, b in im.getdata():
            total += 1
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if s < 0.35 or v < 0.25 or v > 0.97:
                continue
            if skip_skin and SKIN_HUE[0] <= h <= SKIN_HUE[1] and s < 0.72:
                continue
            i = min(35, int(h * 36))
            buckets[i] += s * v
            counts[i] += 1
    if max(buckets) <= 0:
        return -1.0, 0.0
    i = buckets.index(max(buckets))
    return (i + 0.5) / 36, counts[i] / max(1, total)


# A chroma screen is a technical backdrop, not a design accent. It is the most
# saturated thing in the frame and it covers half of it, so it wins this
# measurement every time unless it is named and excluded.
CHROMA = {"green": (0.28, 0.42), "blue": (0.52, 0.65)}


def chroma_screen(hue: float, share: float) -> str | None:
    if share < 0.22:
        return None
    for name, (lo, hi) in CHROMA.items():
        if lo <= hue <= hi:
            return name
    return None


def derive(hue: float) -> dict:
    def rgb(h, s, v):
        return tuple(c * 255 for c in colorsys.hsv_to_rgb(h, s, v))
    return {
        "accent_bright": hexof(rgb(hue, 0.78, 0.97)),
        "accent_deep": hexof(rgb(hue, 0.92, 0.62)),
        "dull_light": hexof(rgb(hue, 0.05, 0.98)),
        "dull_dark": hexof(rgb(hue, 0.30, 0.10)),
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--include-skin", action="store_true",
                    help="do not exclude the warm skin band")
    ap.add_argument("--allow-screen", action="store_true",
                    help="accept a chroma-key backdrop as the accent")
    ap.add_argument("--write", action="store_true",
                    help="save to 02_script/palette.json")
    args = ap.parse_args()

    root = project_root()
    src = Path(args.video)
    src = src if src.is_absolute() else root / src
    if not src.exists():
        die(f"No video at {src}")

    with tempfile.TemporaryDirectory() as tmp:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
             "-vf", "thumbnail=60,scale=320:-1", "-frames:v", str(args.samples),
             str(Path(tmp) / "s-%02d.png")])
        frames = sorted(Path(tmp).glob("s-*.png"))
        if not frames:
            die("ffmpeg produced no frames.")
        hue, share = dominant_hue(frames, skip_skin=not args.include_skin)

    if hue < 0:
        print("No colour stands out in this footage - it is mostly neutral.")
        print("Pick the accent from the brand file, or name one yourself.")
        return 1

    screen = chroma_screen(hue, share)
    if screen and not args.allow_screen:
        print(f"That is a {screen} screen, not an accent colour.\n")
        print(f"The dominant hue is {hue * 360:.0f} degrees covering {share * 100:.0f}% of")
        print("the frame, which is the backdrop the subject was shot against.")
        print("\nEither key it out first and run this on the composited footage,")
        print("take the accent from the brand file, or pass --allow-screen if you")
        print("really do want the screen colour.")
        return 1

    pal = derive(hue)
    white, black = (255, 255, 255), (20, 20, 20)

    def un(h):
        return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

    print(f"dominant hue: {hue * 360:.0f} degrees, {share * 100:.0f}% of frame\n")
    print(f"{'role':<14} {'hex':<9} {'on white':>9} {'on black':>9}")
    for k, v in pal.items():
        print(f"{k:<14} {v:<9} {contrast(un(v), white):>9} {contrast(un(v), black):>9}")

    print("\nUse these five - the four above plus the footage itself - and nothing")
    print("else. A second accent from another scene breaks the style faster than")
    print("a bad animation does.")
    warn = [k for k, v in pal.items()
            if k.startswith("accent") and max(contrast(un(v), white), contrast(un(v), black)) < 4.5]
    if warn:
        print(f"\nnote: {', '.join(warn)} is under 4.5:1 on both grounds - "
              "use it as a fill, not as text.")

    if args.write:
        dest = root / "02_script" / "palette.json"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps({"hue": round(hue, 4), **pal}, indent=2) + "\n",
                        encoding="utf-8")
        print(f"\nwritten: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
