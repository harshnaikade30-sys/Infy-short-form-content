#!/usr/bin/env python3
"""
Inspect a rendered video before anyone watches it.

    python review.py 04_output/preview/edit.mp4

Renders the checks a machine can actually do - technical specs, blank and
frozen frames, content inside the platform's unsafe margins, content touching
the frame edge - and lays out contact sheets so the frames can be looked at.

It does NOT judge pacing, smoothness or audio. Those need human playback, and
the report says so rather than pretending otherwise.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FORMATS, die, project_root, run, ts  # noqa: E402

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    die("Pillow is needed: pip install pillow")

# Content is measured by edge density, not by difference from the background.
# A white card on a near-white ground is the normal composition in a product
# film, and it differs from its ground by about five levels of luma - judging
# by colour distance would call that frame empty, which it plainly is not.
EDGE_LEVEL = 24         # edge response that counts as an edge
EDGE_BAND = 14          # px from the frame edge that should stay clear
BLANK_INK = 0.002       # below this fraction of edge pixels a frame is empty


def probe(path: Path) -> dict:
    out = run(["ffprobe", "-v", "error", "-print_format", "json",
               "-show_format", "-show_streams", str(path)]).stdout
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        die(f"{path} has no video stream.")
    num, _, den = v["r_frame_rate"].partition("/")
    return {
        "duration": round(float(d["format"]["duration"]), 3),
        "w": v["width"], "h": v["height"],
        "fps": round(float(num) / float(den or 1), 3),
        "codec": v["codec_name"],
        "audio": bool(a),
        "audio_codec": a["codec_name"] if a else None,
        "mb": round(int(d["format"]["size"]) / 1_048_576, 2),
    }


def grab(src: Path, at: float, dest: Path, width: int = 540) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, at):.3f}", "-i", str(src),
         "-frames:v", "1", "-vf", f"scale={width}:-1", str(dest)])
    return dest


def ink_map(img: Image.Image) -> Image.Image:
    """An edge map: where anything is drawn, whatever colour it is."""
    return img.convert("L").filter(ImageFilter.FIND_EDGES)


def ink_fraction(edges: Image.Image, box) -> float:
    region = edges.crop(box)
    w, h = region.size
    if w <= 0 or h <= 0:
        return 0.0
    # FIND_EDGES leaves a bright 1px frame of its own; ignore the outermost ring.
    if w > 4 and h > 4:
        region = region.crop((1, 1, w - 1, h - 1))
        w, h = region.size
    hist = region.histogram()
    strong = sum(hist[EDGE_LEVEL:])
    return strong / max(1, w * h)


def freeze_and_black(src: Path) -> dict:
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(src),
         "-vf", "freezedetect=n=-58dB:d=0.8,blackdetect=d=0.2:pix_th=0.10",
         "-f", "null", "-"], capture_output=True, text=True)
    err = proc.stderr
    freezes = [float(m) for m in re.findall(r"freeze_start: ([\d.]+)", err)]
    freeze_ends = [float(m) for m in re.findall(r"freeze_end: ([\d.]+)", err)]
    blacks = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)
    return {
        "freezes": list(zip(freezes, freeze_ends + [None] * (len(freezes) - len(freeze_ends)))),
        "blacks": [(float(a), float(b)) for a, b in blacks],
    }


def contact_sheet(frames: list[tuple[str, Path]], dest: Path, cols: int = 5) -> Path:
    if not frames:
        return dest
    thumbs = [(label, Image.open(p).convert("RGB")) for label, p in frames]
    tw, th = thumbs[0][1].size
    scale = 300 / tw
    tw, th = int(tw * scale), int(th * scale)
    rows = (len(thumbs) + cols - 1) // cols
    pad, bar = 14, 30
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + bar + pad) + pad), "#1b1b1b")
    draw = ImageDraw.Draw(sheet)
    for i, (label, im) in enumerate(thumbs):
        c, r = i % cols, i // cols
        x = pad + c * (tw + pad)
        y = pad + r * (th + bar + pad)
        sheet.paste(im.resize((tw, th)), (x, y))
        draw.text((x + 2, y + th + 8), label[:46], fill="#e6e6e6")
    dest.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(dest)
    return dest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video")
    ap.add_argument("--manifest", default="02_script/manifest.json")
    ap.add_argument("--format", choices=sorted(FORMATS), default=None)
    ap.add_argument("--scale", type=float, default=1.0,
                    help="the --scale the render used, so a preview is not "
                         "reported as the wrong resolution")
    ap.add_argument("--dense", type=float, default=0.5,
                    help="seconds either side of each cut to sample closely")
    args = ap.parse_args()

    root = project_root()
    src = Path(args.video)
    src = src if src.is_absolute() else root / src
    if not src.exists():
        die(f"No video at {src}")

    info = probe(src)
    out = root / "04_output" / "review"
    frames_dir = out / "frames"

    manifest = None
    mpath = root / args.manifest
    if mpath.exists():
        manifest = json.loads(mpath.read_text(encoding="utf-8"))

    fmt_name = args.format or (manifest or {}).get("format")
    if not fmt_name:
        fmt_name = ("vertical" if info["h"] > info["w"]
                    else "square" if info["h"] == info["w"] else "landscape")
    spec = FORMATS[fmt_name]

    problems, notes = [], []

    # --- technical ----------------------------------------------------------
    want_w = round(spec["w"] * args.scale)
    want_h = round(spec["h"] * args.scale)
    if (info["w"], info["h"]) != (want_w, want_h):
        problems.append(f"resolution is {info['w']}x{info['h']}, expected "
                        f"{want_w}x{want_h} for {fmt_name}"
                        + (f" at scale {args.scale}" if args.scale != 1 else ""))
    elif args.scale != 1:
        notes.append(f"this is a {args.scale}x preview, not a master")
    if not info["audio"]:
        notes.append("no audio stream")
    if manifest and manifest.get("scenes"):
        want = max(s["end"] for s in manifest["scenes"])
        if abs(info["duration"] - want) > 0.25:
            problems.append(f"duration is {info['duration']}s, manifest says {want}s")

    # --- frozen / black -----------------------------------------------------
    fb = freeze_and_black(src)
    for a, b in fb["freezes"]:
        problems.append(f"frozen from {ts(a)}" + (f" to {ts(b)}" if b else " to the end"))
    for a, b in fb["blacks"]:
        problems.append(f"black frames {ts(a)} to {ts(b)}")

    # --- frames: one per scene, plus dense sampling across every cut --------
    picks: list[tuple[str, Path]] = []
    scenes = (manifest or {}).get("scenes") or []
    if scenes:
        for s in scenes:
            mid = (s["start"] + s["end"]) / 2
            picks.append((f"{s['id']} mid {ts(mid)}",
                          grab(src, mid, frames_dir / f"scene-{s['id']}.png")))
    else:
        n = max(6, int(info["duration"] // 3))
        for i in range(n):
            at = info["duration"] * (i + 0.5) / n
            picks.append((f"{ts(at)}", grab(src, at, frames_dir / f"t-{i:03d}.png")))

    cuts = [s["start"] for s in scenes[1:]] if scenes else []
    dense: list[tuple[str, Path]] = []
    for c in cuts:
        for k, off in enumerate((-args.dense, -0.1, 0.1, args.dense)):
            at = c + off
            if 0 <= at <= info["duration"]:
                dense.append((f"cut {ts(c)} {off:+.1f}s",
                              grab(src, at, frames_dir / f"cut-{c:.1f}-{k}.png")))

    # --- geometry on every frame we pulled ----------------------------------
    top = spec["safe"]["top"]
    bottom = spec["safe"]["bottom"]
    side = spec["safe"]["x"]
    for label, path in picks + dense:
        im = Image.open(path).convert("RGB")
        w, h = im.size
        g = ink_map(im)
        # Judge emptiness by how much is drawn on, not by spread: a minimal
        # composition on a flat ground has a low standard deviation and is
        # still a perfectly good frame.
        whole = ink_fraction(g, (0, 0, w, h))
        if whole < BLANK_INK:
            problems.append(f"{label}: frame is effectively blank "
                            f"({whole * 100:.2f}% drawn)")
            continue
        if ink_fraction(g, (0, 0, w, int(h * top))) > 0.012:
            notes.append(f"{label}: content in the top {int(top*100)}% "
                         "(platform chrome sits there)")
        if ink_fraction(g, (0, int(h * (1 - bottom)), w, h)) > 0.012:
            notes.append(f"{label}: content in the bottom {int(bottom*100)}% "
                         "(caption bar and action rail sit there)")
        # A surface that bleeds to the edge is normal and gives a thin, quiet
        # band. Clipped text and detail give a dense one. Only the dense case
        # is worth stopping for.
        for name, box in (("left", (0, 0, EDGE_BAND, h)),
                          ("right", (w - EDGE_BAND, 0, w, h)),
                          ("top", (0, 0, w, EDGE_BAND)),
                          ("bottom", (0, h - EDGE_BAND, w, h))):
            density = ink_fraction(g, box)
            if density > 0.10:
                problems.append(f"{label}: dense content at the {name} edge "
                                f"({density * 100:.0f}%) - likely clipped")
            elif density > 0.03:
                notes.append(f"{label}: something reaches the {name} edge - "
                             "check it is a deliberate bleed, not clipping")
        if ink_fraction(g, (int(w * side), 0, int(w * (1 - side)), h)) < 0.0015:
            notes.append(f"{label}: almost nothing inside the safe box")

        # How much of the readable band is actually used. A scene can clear
        # every other check and still be mostly nothing - a line of type
        # floating in a field with the rest of the frame unspent. Measured in
        # bands so that a composition which deliberately leaves air at one end
        # is not punished for it: what matters is how many bands are empty.
        band_top = int(h * top)
        band_bot = int(h * (1 - bottom))
        band_h = band_bot - band_top
        if band_h > 40:
            bands = 6
            used = 0
            for i in range(bands):
                y0 = band_top + (band_h * i) // bands
                y1 = band_top + (band_h * (i + 1)) // bands
                if ink_fraction(g, (int(w * side), y0, int(w * (1 - side)), y1)) > 0.004:
                    used += 1
            share = used / bands
            if share <= 1 / 3:
                problems.append(f"{label}: {int((1 - share) * 100)}% of the "
                                "readable band is empty - the frame is mostly "
                                "unspent space")
            elif share <= 0.5:
                notes.append(f"{label}: {int((1 - share) * 100)}% of the "
                             "readable band is empty - check this is air, not "
                             "an unfinished composition")

    sheet = contact_sheet(picks, out / "contact-scenes.png")
    dense_sheet = contact_sheet(dense, out / "contact-cuts.png", cols=4) if dense else None

    # --- report -------------------------------------------------------------
    print(f"{src.name}  {info['w']}x{info['h']}  {info['fps']}fps  "
          f"{info['duration']}s  {info['mb']}MB  {info['codec']}"
          + (f" + {info['audio_codec']}" if info["audio"] else "  (no audio)"))
    print(f"format: {fmt_name}" + (f"  scenes: {len(scenes)}" if scenes else ""))

    print("\nCHECKED AUTOMATICALLY")
    for line in ["resolution against the format", "duration against the manifest",
                 "blank and black frames", "frozen sections",
                 "content inside the platform's unsafe margins",
                 "content touching the frame edge", "audio stream present"]:
        print(f"  - {line}")

    if problems:
        print(f"\nPROBLEMS ({len(problems)})")
        for p in problems:
            print(f"  ! {p}")
    else:
        print("\nPROBLEMS: none found")

    if notes:
        print(f"\nWORTH A LOOK ({len(notes)})")
        for n in dict.fromkeys(notes):
            print(f"  . {n}")

    print(f"\ncontact sheet : {sheet}")
    if dense_sheet:
        print(f"across cuts   : {dense_sheet}")
    print(f"frames        : {frames_dir}")

    print("\nSTILL NEEDS HUMAN PLAYBACK")
    for line in ["whether the motion reads as smooth and deliberate",
                 "whether the pacing gives time to read and understand",
                 "audio: levels, music fit, abrupt cuts",
                 "whether the edit actually communicates the script"]:
        print(f"  - {line}")

    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
