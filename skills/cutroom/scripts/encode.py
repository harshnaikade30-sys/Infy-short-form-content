#!/usr/bin/env python3
"""Master encode with the platform preset: 2-pass VBR H.264 High + loudness normalisation."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FORMATS, die, fmt_spec, load_project, project_root, run  # noqa: E402


def measure_loudness(path: Path) -> dict | None:
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-af",
         "loudnorm=I=-14:TP=-1:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    match = re.search(r"\{[^{}]*input_i[^{}]*\}", proc.stderr, re.S)
    return json.loads(match.group(0)) if match else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="04_output/edit.mp4")
    parser.add_argument("--output", default=None)
    parser.add_argument("--format", choices=sorted(FORMATS), default=None)
    args = parser.parse_args()

    root = project_root()
    project = load_project(root)
    spec = FORMATS[args.format] if args.format else fmt_spec(project)

    src = root / args.input
    if not src.exists():
        die(f"No input at {src}.")
    dest = root / (args.output or f"04_output/{root.name}-{project.get('format')}-master.mp4")
    dest.parent.mkdir(parents=True, exist_ok=True)

    measured = measure_loudness(src)
    if measured:
        af = ("loudnorm=I=-14:TP=-1:LRA=11:"
              f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
              f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
              f"offset={measured['target_offset']}:linear=true")
        print(f"input loudness {measured['input_i']} LUFS -> normalising to -14")
    else:
        af = "loudnorm=I=-14:TP=-1:LRA=11"
        print("could not measure loudness; using single-pass normalisation")

    common = [
        "-c:v", "libx264", "-profile:v", "high", "-level", "4.2", "-pix_fmt", "yuv420p",
        "-b:v", spec["bitrate"], "-maxrate", spec["maxrate"], "-bufsize", spec["maxrate"],
        "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
        "-vf", f"scale={spec['w']}:{spec['h']}:flags=lanczos,fps=30",
    ]

    with tempfile.TemporaryDirectory() as tmp:
        log = str(Path(tmp) / "pass")
        print("pass 1/2 ...", flush=True)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), *common,
             "-pass", "1", "-passlogfile", log, "-an", "-f", "mp4",
             "NUL" if sys.platform == "win32" else "/dev/null"])
        print("pass 2/2 ...", flush=True)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(src), *common,
             "-pass", "2", "-passlogfile", log,
             "-af", af, "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
             "-movflags", "+faststart", str(dest)])

    size_mb = dest.stat().st_size / 1_048_576
    print(f"\nmaster: {dest}")
    print(f"{spec['w']}x{spec['h']} | {size_mb:.1f} MB | target -14 LUFS / -1 dBTP")
    print("Loudness is measured, but the mix has not been heard - ask the user to listen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
