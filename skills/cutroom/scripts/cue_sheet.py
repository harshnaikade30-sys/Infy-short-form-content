#!/usr/bin/env python3
"""Turn the filled edit plan into 02_script/cue-sheet.md for the sound pass."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, project_root  # noqa: E402

SOUNDS = [
    (re.compile(r"notification|pop[- ]?up|stripe|alert", re.I),
     "soft click, 40-80ms, low volume"),
    (re.compile(r"counter|ring|timer|number", re.I),
     "tick bed under the count, fading as it settles"),
    (re.compile(r"listicle|chapter|rhombus|list pop", re.I),
     "one light tick per item, matching the 140ms stagger"),
    (re.compile(r"full[- ]?screen|fullscreen|scene", re.I),
     "whoosh 200-400ms, pitched low"),
    (re.compile(r"zoom|pull back|out[- ]?of[- ]?frame", re.I),
     "longer whoosh 500ms with a soft landing"),
    (re.compile(r"before\s*/?\s*after|comparison", re.I),
     "two-part swish, second slightly higher"),
    (re.compile(r"a-?roll|captions only", re.I), "SILENT"),
]

BEAT = re.compile(r"^###\s+(\d+)\.\s+`([^`]+)`", re.M)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()

    root = project_root()
    plan_path = root / "02_script" / "edit-plan.md"
    if not plan_path.exists():
        die("No edit-plan.md. Run make_plan.py and have the user fill it in.")
    plan = plan_path.read_text(encoding="utf-8")

    blocks = re.split(r"^### ", plan, flags=re.M)[1:]
    rows, unfilled = [], []
    for block in blocks:
        header = re.match(r"(\d+)\.\s+`([^`]+)`", block)
        if not header:
            continue
        number, timing = header.group(1), header.group(2)
        scene = re.search(r"\*\*Scene:\*\*\s*(.+)", block)
        scene_text = (scene.group(1).strip() if scene else "")
        if not scene_text:
            unfilled.append(number)
            continue
        sound = next((s for pattern, s in SOUNDS if pattern.search(scene_text)), "SILENT")
        rows.append((number, timing, scene_text, sound))

    if unfilled:
        print(f"warning: beats with no Scene filled in: {', '.join(unfilled)}")
        print("Ask the user about these rather than guessing.\n")

    audible = [r for r in rows if r[3] != "SILENT"]
    lines = [
        "# Cue sheet",
        "",
        f"{len(rows)} scenes | {len(audible)} with sound | {len(rows) - len(audible)} silent",
        "",
        "Roughly half of all events should end up silent. If this sheet is mostly",
        "audible, cut cues rather than adding more.",
        "",
        "| # | Time | Scene | Sound |",
        "|---|---|---|---|",
    ]
    for number, timing, scene_text, sound in rows:
        safe = scene_text.replace("|", "\\|")[:80]
        lines.append(f"| {number} | `{timing}` | {safe} | {sound} |")
    lines += [
        "",
        "## Levels",
        "",
        "- SFX peak 12-18 dB below voice",
        "- Music 18-24 dB below voice, ducking a further 3 dB under narration",
        "- Master -14 LUFS integrated, -1 dBTP",
        "",
        "Claude cannot hear this. The user must listen to the preview before mastering.",
    ]

    dest = root / "02_script" / "cue-sheet.md"
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"written: {dest}  ({len(rows)} scenes, {len(audible)} with sound)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
