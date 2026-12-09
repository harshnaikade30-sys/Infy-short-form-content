#!/usr/bin/env python3
"""Build 04_output/rough-cut.mp4 from the approved cut list."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, fmt_spec, input_clips, load_project, project_root, run, ts  # noqa: E402


def keep_ranges(cuts: list[dict], total: float) -> list[tuple[float, float]]:
    keeps, cursor = [], 0.0
    for cut in sorted(cuts, key=lambda c: c["start"]):
        if cut["start"] > cursor:
            keeps.append((cursor, cut["start"]))
        cursor = max(cursor, cut["end"])
    if cursor < total:
        keeps.append((cursor, total))
    return [(a, b) for a, b in keeps if b - a > 0.12]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crossfade", type=float, default=0.0,
                        help="seconds; 0 means hard cuts (the default and usually right)")
    args = parser.parse_args()

    root = project_root()
    project = load_project(root)
    spec = fmt_spec(project)

    transcript = json.loads((root / "02_script" / "transcript.json").read_text(encoding="utf-8"))
    cuts_path = root / "02_script" / "cuts.json"
    if not cuts_path.exists():
        die("No cuts.json. Run silence_cuts.py and get the list approved first.")
    cuts = json.loads(cuts_path.read_text(encoding="utf-8"))["cuts"]

    total = transcript["total_duration"]
    keeps = keep_ranges(cuts, total)
    if not keeps:
        die("The cut list removes everything. Check the silence threshold.")

    clips = input_clips(root)
    by_name = {c.name: c for c in clips}
    timeline = [(by_name[c["file"]], c["offset"], c["duration"])
                for c in transcript["clips"] if c["file"] in by_name]

    out_dir = root / "04_output"
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "rough-cut.mp4"

    with tempfile.TemporaryDirectory() as tmp:
        pieces = []
        for i, (start, end) in enumerate(keeps):
            source = next((p for p, off, dur in timeline if off <= start < off + dur), None)
            if source is None:
                continue
            offset = next(off for p, off, dur in timeline if p == source)
            piece = Path(tmp) / f"part{i:04d}.mp4"
            run([
                "ffmpeg", "-y", "-v", "error",
                "-ss", f"{start - offset:.3f}", "-to", f"{end - offset:.3f}",
                "-i", str(source),
                "-vf", f"scale={spec['w']}:{spec['h']}:force_original_aspect_ratio=increase,"
                       f"crop={spec['w']}:{spec['h']},fps=30",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                "-c:a", "aac", "-ar", "48000", "-ac", "2",
                str(piece),
            ])
            pieces.append(piece)

        if not pieces:
            die("No segments survived the cut list.")

        listing = Path(tmp) / "concat.txt"
        listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in pieces), encoding="utf-8")
        run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
             "-i", str(listing), "-c", "copy", str(dest)])

    kept = sum(b - a for a, b in keeps)
    print(f"rough cut: {len(pieces)} segments, {ts(kept)} (was {ts(total)})")
    print(f"written: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
