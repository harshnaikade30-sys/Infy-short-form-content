#!/usr/bin/env python3
"""
Create a video-edit project folder.

    python new_project.py "hiring reel" --format vertical --brand infylearn

Creates the tree, writes project.json, and tells you what to do next.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import FORMATS, die  # noqa: E402

TREE = [
    "01_input",
    "02_script",
    "03_assets/brand",
    "03_assets/generated",
    "04_output/preview",
    "04_output/thumbnail",
]

READMES = {
    "01_input": "Raw footage, screen recordings, B-roll. Any common video format.\n"
                "Mixed frame rates are reported but not silently fixed.\n",
    "02_script": "Written script (optional), then transcript.json, cuts.json,\n"
                 "edit-plan.md and cue-sheet.md as the pipeline fills them in.\n",
    "03_assets/brand": "Logo files as SVG. Named <brand>-logo.svg.\n",
    "03_assets/generated": "Freepik output, cached with .json sidecars so a re-run\n"
                           "reuses instead of paying for the same asset twice.\n",
    "04_output": "Masters land here. preview/ holds 540p review renders,\n"
                 "thumbnail/ holds the cover, candidate frames and crop checks.\n",
}


def slugify(name: str) -> str:
    out = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return out or "project"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="what the video is called")
    parser.add_argument("--format", choices=sorted(FORMATS), required=True)
    parser.add_argument("--brand", default="infylearn")
    parser.add_argument("--duration", type=int, default=None,
                        help="target length in seconds")
    parser.add_argument("--at", default=".", help="where to create it")
    args = parser.parse_args()

    root = Path(args.at).expanduser().resolve() / slugify(args.name)
    if (root / "project.json").exists():
        die(f"{root} is already a project.")

    for folder in TREE:
        (root / folder).mkdir(parents=True, exist_ok=True)
    for folder, text in READMES.items():
        (root / folder / "README.txt").write_text(text, encoding="utf-8")

    project = {
        "name": args.name,
        "format": args.format,
        "brand": args.brand,
        "duration_target": args.duration,
    }
    (root / "project.json").write_text(
        json.dumps(project, indent=2) + "\n", encoding="utf-8")

    (root / ".env").write_text(
        "# Per-machine. Never commit this file.\n"
        "FREEPIK_API_KEY=\n"
        "WHISPER_BIN=\n", encoding="utf-8")

    (root / ".gitignore").write_text(
        "# A project folder is working media, not source.\n*\n", encoding="utf-8")

    spec = FORMATS[args.format]
    print(f"created: {root}")
    print(f"  {args.format}  {spec['w']}x{spec['h']}  brand={args.brand}"
          + (f"  target={args.duration}s" if args.duration else ""))
    print("\nNext:")
    print(f"  1. Put footage in {root / '01_input'}")
    print(f"  2. Copy your Freepik key into {root / '.env'}")
    print(f"  3. Connect {root} to Claude and ask it to edit with the video-edit skill")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
