#!/usr/bin/env python3
"""Propose cuts: silences, filler words, repeated takes. Prints a list for approval."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, project_root, ts  # noqa: E402

FILLERS = {"um", "uh", "erm", "ah", "like", "basically", "actually", "literally",
           "you know", "i mean", "sort of", "kind of", "right", "so yeah"}


def normalise(text: str) -> str:
    return re.sub(r"[^\w\s]", "", text.lower()).strip()


def find_silences(words: list[dict], gap: float, offset: float) -> list[dict]:
    cuts = []
    for prev, nxt in zip(words, words[1:]):
        length = nxt["start"] - prev["end"]
        if length >= gap:
            cuts.append({
                "kind": "silence",
                "start": round(prev["end"] + offset + 0.08, 3),
                "end": round(nxt["start"] + offset - 0.08, 3),
                "note": f"{length:.2f}s gap",
            })
    return [c for c in cuts if c["end"] > c["start"]]


def find_fillers(words: list[dict], offset: float) -> list[dict]:
    cuts = []
    for word in words:
        if normalise(word["w"]) in FILLERS and (word["end"] - word["start"]) < 0.6:
            cuts.append({
                "kind": "filler",
                "start": round(word["start"] + offset, 3),
                "end": round(word["end"] + offset, 3),
                "note": word["w"].strip(),
            })
    return cuts


def find_retakes(words: list[dict], offset: float, window: int = 6) -> list[dict]:
    """A retake looks like the same phrase said twice in a row; keep the later one."""
    cuts = []
    tokens = [normalise(w["w"]) for w in words]
    i = 0
    while i < len(tokens):
        matched = 0
        for size in range(window, 2, -1):
            if i + 2 * size > len(tokens):
                continue
            first = tokens[i:i + size]
            second = tokens[i + size:i + 2 * size]
            if first == second and all(first):
                cuts.append({
                    "kind": "retake",
                    "start": round(words[i]["start"] + offset, 3),
                    "end": round(words[i + size - 1]["end"] + offset, 3),
                    "note": f'repeated: "{" ".join(first)}"',
                })
                matched = size
                break
        i += matched if matched else 1
    return cuts


def merge(cuts: list[dict]) -> list[dict]:
    cuts = sorted(cuts, key=lambda c: c["start"])
    out: list[dict] = []
    for cut in cuts:
        if out and cut["start"] <= out[-1]["end"] + 0.05:
            out[-1]["end"] = max(out[-1]["end"], cut["end"])
            if cut["kind"] not in out[-1]["kind"]:
                out[-1]["kind"] += "+" + cut["kind"]
        else:
            out.append(dict(cut))
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gap", type=float, default=0.6, help="silence threshold, seconds")
    parser.add_argument("--keep-fillers", action="store_true")
    parser.add_argument("--no-retakes", action="store_true")
    args = parser.parse_args()

    root = project_root()
    path = root / "02_script" / "transcript.json"
    if not path.exists():
        die("No transcript.json. Run transcribe.py first.")
    data = json.loads(path.read_text(encoding="utf-8"))

    cuts: list[dict] = []
    for clip in data["clips"]:
        words, offset = clip["words"], clip["offset"]
        if not words:
            continue
        cuts += find_silences(words, args.gap, offset)
        if not args.keep_fillers:
            cuts += find_fillers(words, offset)
        if not args.no_retakes:
            cuts += find_retakes(words, offset)

    cuts = merge(cuts)
    removed = sum(c["end"] - c["start"] for c in cuts)
    total = data.get("total_duration", 0)

    print(f"{len(cuts)} cuts proposed - removes {removed:.1f}s of {total:.1f}s "
          f"({removed / total * 100:.0f}%), leaving {total - removed:.1f}s\n")
    for i, cut in enumerate(cuts, 1):
        print(f"{i:>3}. {ts(cut['start'])} -> {ts(cut['end'])}  "
              f"{cut['end'] - cut['start']:>5.2f}s  {cut['kind']:<16} {cut['note']}")

    dest = root / "02_script" / "cuts.json"
    dest.write_text(json.dumps({"cuts": cuts, "removed": round(removed, 3)},
                               indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nwritten: {dest}")
    print("Show this list to the user and wait for approval before building.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
