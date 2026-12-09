#!/usr/bin/env python3
"""
Thumbnail helper.

--extract  pull candidate hero frames from the master and rank them
--check    render every crop the platform applies, so you can see what survives
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, fmt_spec, load_project, project_root, run  # noqa: E402

SIZES = {"landscape": (1280, 720), "vertical": (1080, 1920), "square": (1080, 1080)}


def find_master(root: Path, explicit: str | None) -> Path:
    if explicit:
        path = root / explicit
        if not path.exists():
            die(f"No file at {path}.")
        return path
    candidates = sorted((root / "04_output").glob("*master*.mp4"))
    candidates += sorted((root / "04_output").glob("*.mp4"))
    if not candidates:
        die("No video in 04_output/. Run the master encode first, or pass --input.")
    return candidates[0]


def extract(root: Path, master: Path, count: int) -> None:
    """Sample frames, score them on sharpness, keep the best."""
    out = root / "04_output" / "thumbnail" / "candidates"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.png"):
        old.unlink()

    # Sample widely, then rank. 'thumbnail' picks the most representative frame
    # of each batch, which already filters most motion blur.
    run(["ffmpeg", "-y", "-v", "error", "-i", str(master),
         "-vf", "thumbnail=90,fps=1/2", "-frames:v", str(count * 3),
         str(out / "raw-%03d.png")])

    raws = sorted(out.glob("raw-*.png"))
    if not raws:
        die("ffmpeg produced no frames — is the master readable?")

    scored = []
    for frame in raws:
        proc = subprocess.run(
            ["ffmpeg", "-v", "info", "-i", str(frame),
             "-vf", "signalstats,metadata=print", "-f", "null", "-"],
            capture_output=True, text=True)
        import re
        ymax = re.search(r"YMAX=(\d+)", proc.stderr)
        ymin = re.search(r"YMIN=(\d+)", proc.stderr)
        yavg = re.search(r"YAVG=([\d.]+)", proc.stderr)
        spread = (int(ymax.group(1)) - int(ymin.group(1))) if (ymax and ymin) else 0
        mid = abs(float(yavg.group(1)) - 128) if yavg else 128
        scored.append((spread - mid * 0.5, frame))

    scored.sort(reverse=True, key=lambda pair: pair[0])
    kept = []
    for rank, (score, frame) in enumerate(scored[:count], 1):
        dest = out / f"candidate-{rank:02d}.png"
        frame.rename(dest)
        kept.append({"rank": rank, "file": dest.name, "score": round(score, 1)})
    for leftover in out.glob("raw-*.png"):
        leftover.unlink()

    (out / "candidates.json").write_text(
        json.dumps({"source": master.name, "candidates": kept}, indent=2) + "\n",
        encoding="utf-8")

    print(f"{len(kept)} candidate frames in {out}")
    print("\nRanked by contrast spread and exposure — a heuristic for 'not blurry,")
    print("not blown out'. It says nothing about expression or composition.")
    print("Show these to the user and let them choose.")


def check(root: Path, cover: Path, fmt: str) -> None:
    """Render every crop the platform will apply."""
    out = root / "04_output" / "thumbnail" / "crops"
    out.mkdir(parents=True, exist_ok=True)

    if fmt == "landscape":
        run(["ffmpeg", "-y", "-v", "error", "-i", str(cover),
             "-vf", "crop=iw:ih/2:0:0", str(out / "tv-top-half.png")])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(cover),
             "-vf", "drawbox=x=0:y=ih/2:w=iw:h=ih/2:color=black@0.92:t=fill",
             str(out / "50-percent-test.png")])
        print(f"written: {out}")
        print("\nOpen 50-percent-test.png. If what is still visible would not make")
        print("someone press down on the remote, move the important elements up or")
        print("add text to the top third.")
    else:
        run(["ffmpeg", "-y", "-v", "error", "-i", str(cover),
             "-vf", "crop=iw:iw*5/4:0:(ih-iw*5/4)/2", str(out / "feed-4x5.png")])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(cover),
             "-vf", "crop=iw:iw:0:(ih-iw)/2", str(out / "grid-1x1.png")])
        run(["ffmpeg", "-y", "-v", "error", "-i", str(cover),
             "-vf", "scale=150:-1", str(out / "grid-thumb-150px.png")])
        print(f"written: {out}")
        print("\nCheck grid-1x1.png: everything that carries meaning must survive")
        print("that crop. Then check grid-thumb-150px.png — if the text is not")
        print("readable there, it is too small or too long.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--extract", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--input", default=None, help="master video, for --extract")
    parser.add_argument("--cover", default=None, help="cover image, for --check")
    parser.add_argument("--count", type=int, default=8)
    args = parser.parse_args()

    if not (args.extract or args.check):
        parser.error("pass --extract or --check")

    root = project_root()
    project = load_project(root)
    fmt = project.get("format", "vertical")

    if args.extract:
        extract(root, find_master(root, args.input), args.count)

    if args.check:
        cover = root / (args.cover or "04_output/thumbnail/cover.png")
        if not cover.exists():
            die(f"No cover at {cover}. Build it first, or pass --cover.")
        width, height = SIZES.get(fmt, SIZES["vertical"])
        print(f"checking a {fmt} cover (expected {width}x{height})\n")
        check(root, cover, fmt)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
