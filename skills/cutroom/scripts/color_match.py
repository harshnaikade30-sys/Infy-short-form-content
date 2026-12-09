#!/usr/bin/env python3
"""Measure every clip against a reference and emit modest ffmpeg correction filters."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, input_clips, project_root  # noqa: E402

MAX_BRIGHTNESS = 0.15
MAX_BALANCE = 0.10


def stats(path: Path) -> dict:
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(path), "-vf",
         "select='not(mod(n,60))',signalstats,metadata=print", "-frames:v", "20",
         "-f", "null", "-"],
        capture_output=True, text=True)
    out: dict[str, list[float]] = {}
    for key in ("YAVG", "UAVG", "VAVG"):
        values = [float(m) for m in re.findall(rf"lavfi\.signalstats\.{key}=([\d.]+)", proc.stderr)]
        if values:
            out[key] = values
    if not out:
        die(f"Could not read signal stats from {path.name}. Is ffmpeg built with signalstats?")
    return {k: sum(v) / len(v) for k, v in out.items()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", help="filename in 01_input/ to match to; "
                                            "defaults to the longest clip")
    args = parser.parse_args()

    root = project_root()
    clips = input_clips(root)
    if len(clips) < 2:
        print("Only one clip - nothing to match.")
        return 0

    measured = {clip: stats(clip) for clip in clips}

    if args.reference:
        ref = next((c for c in clips if c.name == args.reference), None)
        if ref is None:
            die(f"{args.reference} is not in 01_input/.")
    else:
        ref = max(clips, key=lambda c: c.stat().st_size)

    base = measured[ref]
    print(f"reference: {ref.name}  (Y {base['YAVG']:.1f})\n")

    plan = {"reference": ref.name, "corrections": {}}
    for clip in clips:
        if clip == ref:
            continue
        s = measured[clip]
        brightness = round((base["YAVG"] - s["YAVG"]) / 255.0, 4)
        blue = round((base["UAVG"] - s["UAVG"]) / 255.0, 4)
        red = round((base["VAVG"] - s["VAVG"]) / 255.0, 4)

        flagged = (abs(brightness) > MAX_BRIGHTNESS
                   or abs(blue) > MAX_BALANCE or abs(red) > MAX_BALANCE)
        brightness = max(-MAX_BRIGHTNESS, min(MAX_BRIGHTNESS, brightness))
        blue = max(-MAX_BALANCE, min(MAX_BALANCE, blue))
        red = max(-MAX_BALANCE, min(MAX_BALANCE, red))

        vf = f"eq=brightness={brightness}:contrast=1.0:saturation=1.0," \
             f"colorbalance=rm={red}:bm={blue}"
        plan["corrections"][clip.name] = {"vf": vf, "clipped": flagged}

        mark = "  <-- beyond safe range, shot differs too much; tell the user" if flagged else ""
        print(f"{clip.name:<34} brightness {brightness:+.3f}  "
              f"red {red:+.3f}  blue {blue:+.3f}{mark}")

    dest = root / "02_script" / "color-match.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print(f"\nwritten: {dest}")
    print("These are shot-matching moves only - not a grade. See references/09-color-match.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
