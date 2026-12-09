#!/usr/bin/env python3
"""Generate 02_script/edit-plan.md - the document the user fills in before any build."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, load_project, project_root, ts  # noqa: E402

NUMERIC = re.compile(r"\b(\d+[\d,.]*)\s*(%|percent|x|times|seconds?|minutes?|hours?|days?|weeks?|months?|years?|k|m|crore|lakh)?\b", re.I)
COMPARE = re.compile(r"\b(versus|vs\.?|instead of|rather than|before|after|used to|now|but now|compared to)\b", re.I)
TOOLS = re.compile(r"\b(figma|notion|slack|excel|sheets|canva|photoshop|premiere|claude|chatgpt|linkedin|instagram|youtube|zoom|teams|github)\b", re.I)
ENUM = re.compile(r"\b(first|second|third|finally|step \d|three|four|five|reasons?|ways?|things?|points?)\b", re.I)
THESIS = re.compile(r"\b(the point is|here'?s the thing|the truth is|what matters|the real|remember|bottom line)\b", re.I)
BREAK = re.compile(r"\b(the problem is|but|however|the catch|nobody tells you|here'?s the thing|truth is|except|unfortunately|most people)\b", re.I)


def beats(transcript: dict) -> list[dict]:
    """Split the word stream into sentence-ish beats, keeping timings."""
    out, current = [], []
    for clip in transcript["clips"]:
        for word in clip["words"]:
            current.append({**word, "start": word["start"] + clip["offset"],
                            "end": word["end"] + clip["offset"]})
            if re.search(r"[.!?]$", word["w"]) and len(current) >= 4:
                out.append(current)
                current = []
        if current:
            out.append(current)
            current = []
    beats_out = []
    for group in out:
        if not group:
            continue
        beats_out.append({
            "start": round(group[0]["start"], 2),
            "end": round(group[-1]["end"], 2),
            "line": " ".join(w["w"] for w in group).strip(),
        })
    return beats_out


def suggest(line: str, index: int, total: int) -> list[str]:
    ideas: list[str] = []
    if index == 0:
        ideas.append("**Hook** - reframe eyes to upper third, large hook text, one supporting visual (Key 4)")
    if NUMERIC.search(line):
        ideas.append("**Circular counter** - ring animating up to the number named (Key 3)")
    if COMPARE.search(line):
        ideas.append("**Before / after** - two cards linked by one arrow (Key 3)")
    if TOOLS.search(line):
        ideas.append("**Notification pop** - product logo, title, one line of body (Key 3)")
    if ENUM.search(line):
        ideas.append("**Listicle** - rhombus chapters, or a list pop if it is a flat list (Key 2 / 3)")
    if THESIS.search(line):
        ideas.append("**Full-screen text** - high contrast, one idea (Key 5)")
    if BREAK.search(line) and index > 0:
        ideas.append("**Pattern break** - track the subject, desaturate, reverb on the "
                     "voice, no graphic at all (Key 3). Once or twice per video, max")
    if len(line.split()) > 22:
        ideas.append("**Single-element scene** - screen recording or image filling frame (Key 5)")
    if not ideas:
        ideas.append("**A-roll with captions only** - this line makes no claim that wants a graphic")
    return ideas[:4]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="overwrite an existing plan")
    args = parser.parse_args()

    root = project_root()
    project = load_project(root)
    path = root / "02_script" / "transcript.json"
    if not path.exists():
        die("No transcript.json. Run transcribe.py first.")
    transcript = json.loads(path.read_text(encoding="utf-8"))

    dest = root / "02_script" / "edit-plan.md"
    if dest.exists() and not args.force:
        die(f"{dest} already exists. Pass --force to regenerate (this discards the user's work).")

    rows = beats(transcript)
    lines = [
        f"# Edit plan - {project.get('name', root.name)}",
        "",
        f"Format **{project.get('format')}** | brand **{project.get('brand')}** | "
        f"{len(rows)} beats | {ts(transcript.get('total_duration', 0))} raw",
        "",
        "Fill in **Intent** and **Scene** for every beat. Intent is what you want the",
        "viewer to get from this moment; Scene is which design delivers it. Pick from",
        "the suggestions or write your own - they are prompts, not a menu.",
        "",
        "Leave Scene as `A-roll` where the line should just be the speaker and captions.",
        "Roughly a third of beats carrying a graphic is a good target; more than half",
        "and the edit feels relentless.",
        "",
        "---",
        "",
    ]
    for i, row in enumerate(rows):
        lines += [
            f"### {i + 1}. `{ts(row['start'])} -> {ts(row['end'])}`",
            "",
            f"> {row['line']}",
            "",
            "**Suggestions**",
            "",
        ]
        lines += [f"- {idea}" for idea in suggest(row["line"], i, len(rows))]
        lines += [
            "",
            "**Intent:** ",
            "",
            "**Scene:** ",
            "",
            "---",
            "",
        ]

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text("\n".join(lines), encoding="utf-8")
    print(f"written: {dest}  ({len(rows)} beats)")
    print("\nHand this to the user and STOP. Do not gather assets or build until it comes back filled in.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
