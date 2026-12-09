#!/usr/bin/env python3
"""
Build and verify the scene manifest.

    python manifest.py --init     # skeleton from the filled edit plan
    python manifest.py --check    # does it actually cover the script?

The check is the point. A plan that leaves half the script uncovered produces a
30-second cut from a 90-second script, and nothing else in the pipeline notices.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, load_project, project_root, ts  # noqa: E402

MEDIA = ("a-roll", "b-roll", "product", "graphics", "typography")

# From references/14-profiles.md. Checked as expectations, not quotas.
PROFILE_MIX = {
    "educational-talking-head": {"a-roll": 0.55, "graphics": 0.20, "b-roll": 0.15, "typography": 0.10},
    "product-walkthrough": {"product": 0.65, "a-roll": 0.20, "typography": 0.15},
    "premium-motion-graphics": {"graphics": 0.70, "typography": 0.30},
    "educational-hybrid": {"a-roll": 0.30, "b-roll": 0.25, "graphics": 0.30, "typography": 0.15},
}
TOLERANCE = 0.20   # how far a mix may drift before it is worth mentioning


def load(path: Path) -> dict:
    if not path.exists():
        die(f"No manifest at {path}. Run --init first.")
    return json.loads(path.read_text(encoding="utf-8"))


def beats_from_plan(plan: str) -> list[dict]:
    out = []
    for block in re.split(r"^### ", plan, flags=re.M)[1:]:
        head = re.match(r"(\d+)\.\s+`([^`]+)`", block)
        if not head:
            continue
        span = head.group(2).replace("\u2192", "->")
        a, _, b = span.partition("->")

        def secs(x: str) -> float:
            x = x.strip()
            m, _, s = x.partition(":")
            return float(m) * 60 + float(s) if s else float(x)

        line = re.search(r"^> (.+)$", block, re.M)
        intent = re.search(r"\*\*Intent:\*\*\s*(.+)", block)
        scene = re.search(r"\*\*Scene:\*\*\s*(.+)", block)
        out.append({
            "n": int(head.group(1)),
            "start": round(secs(a), 2), "end": round(secs(b), 2),
            "dialogue": line.group(1).strip() if line else "",
            "purpose": intent.group(1).strip() if intent else "",
            "scene": scene.group(1).strip() if scene else "",
        })
    return out


def guess_medium(scene: str) -> str:
    s = scene.lower()
    if not s or "a-roll" in s or "a roll" in s or "presenter" in s:
        return "a-roll"
    if "b-roll" in s or "b roll" in s or "footage" in s:
        return "b-roll"
    if "full-screen text" in s or "full screen text" in s or "type" in s:
        return "typography"
    if any(w in s for w in ("screen", "dashboard", "cursor", "click", "ui", "product")):
        return "product"
    return "graphics"


def do_init(root: Path, force: bool) -> int:
    project = load_project(root)
    plan_path = root / "02_script" / "edit-plan.md"
    if not plan_path.exists():
        die("No edit-plan.md. Generate it with make_plan.py and have it filled in.")
    beats = beats_from_plan(plan_path.read_text(encoding="utf-8"))
    if not beats:
        die("Could not read any beats out of edit-plan.md.")

    dest = root / "02_script" / "manifest.json"
    if dest.exists() and not force:
        die(f"{dest} exists. Pass --force to rebuild (this discards hand edits).")

    scenes = []
    for b in beats:
        scenes.append({
            "id": f"s{b['n']:02d}",
            "start": b["start"], "end": b["end"],
            "dialogue": b["dialogue"],
            "purpose": b["purpose"] or "TODO",
            "medium": guess_medium(b["scene"]),
            "assets": [],
            "captions": [],
            "motion": b["scene"] or "TODO",
            "outcome": "TODO",
        })
    data = {
        "format": project.get("format"),
        "profile": project.get("profile", "educational-hybrid"),
        "brand": project.get("brand"),
        "fps": project.get("fps", 30),
        "scenes": scenes,
    }
    dest.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"written: {dest}  ({len(scenes)} scenes)")
    print("Fill in assets, captions and outcome, then run --check.")
    return 0


def do_check(root: Path) -> int:
    m = load(root / "02_script" / "manifest.json")
    scenes = sorted(m.get("scenes", []), key=lambda s: s["start"])
    if not scenes:
        die("The manifest has no scenes.")
    problems, notes = [], []

    # timeline continuity
    for a, b in zip(scenes, scenes[1:]):
        gap = round(b["start"] - a["end"], 3)
        if gap > 0.05:
            problems.append(f"{gap}s gap between {a['id']} and {b['id']} "
                            f"({ts(a['end'])} to {ts(b['start'])})")
        elif gap < -0.05:
            problems.append(f"{abs(gap)}s overlap between {a['id']} and {b['id']}")
    for s in scenes:
        if s["end"] <= s["start"]:
            problems.append(f"{s['id']} ends before it starts")
        if s.get("medium") not in MEDIA:
            problems.append(f"{s['id']}: medium {s.get('medium')!r} is not one of {MEDIA}")
        for field in ("purpose", "outcome"):
            if str(s.get(field, "")).strip() in ("", "TODO"):
                notes.append(f"{s['id']}: {field} not filled in")
        if s.get("medium") in ("a-roll", "b-roll", "product") and not s.get("assets"):
            notes.append(f"{s['id']}: medium is {s['medium']} but no assets listed")
        for a in s.get("assets", []):
            if not (root / a).exists():
                problems.append(f"{s['id']}: asset not on disk - {a}")
        if s.get("substitution"):
            notes.append(f"{s['id']}: SUBSTITUTED - {s['substitution']}")

    # script coverage, the check this file exists for
    tpath = root / "02_script" / "transcript.json"
    if tpath.exists():
        tr = json.loads(tpath.read_text(encoding="utf-8"))
        words = [{"w": w["w"], "t": w["start"] + c["offset"]}
                 for c in tr["clips"] for w in c["words"]]
        covered = []
        for w in words:
            if not any(s["start"] - 0.05 <= w["t"] <= s["end"] + 0.05 for s in scenes):
                covered.append(w)
        if covered:
            runs, cur = [], [covered[0]]
            for w in covered[1:]:
                if w["t"] - cur[-1]["t"] < 1.2:
                    cur.append(w)
                else:
                    runs.append(cur); cur = [w]
            runs.append(cur)
            for r in runs:
                text = " ".join(x["w"] for x in r)[:90]
                problems.append(f"script not covered, {ts(r[0]['t'])}-{ts(r[-1]['t'])}: \"{text}\"")
        total_words = len(words)
        print(f"script coverage: {total_words - len(covered)}/{total_words} words"
              f"  ({100 * (total_words - len(covered)) / max(1, total_words):.0f}%)")
    else:
        notes.append("no transcript.json, so script coverage was not checked")

    # medium mix against the profile
    runtime = scenes[-1]["end"] - scenes[0]["start"]
    mix = {}
    for s in scenes:
        mix[s.get("medium")] = mix.get(s.get("medium"), 0) + (s["end"] - s["start"])
    want = PROFILE_MIX.get(m.get("profile"))
    print(f"runtime: {runtime:.1f}s across {len(scenes)} scenes"
          f"  profile: {m.get('profile')}\n")
    print(f"{'medium':<12} {'share':>7}" + (f" {'expected':>9}" if want else ""))
    for k in sorted(mix, key=lambda x: -mix[x]):
        share = mix[k] / max(1e-6, runtime)
        line = f"{k:<12} {share * 100:>6.0f}%"
        if want:
            exp = want.get(k, 0)
            line += f" {exp * 100:>8.0f}%"
            if abs(share - exp) > TOLERANCE:
                notes.append(f"{k} is {share*100:.0f}% of the runtime, "
                             f"{m['profile']} expects about {exp*100:.0f}%")
        print(line)

    print()
    if problems:
        print(f"PROBLEMS ({len(problems)})")
        for p in problems:
            print(f"  ! {p}")
    else:
        print("PROBLEMS: none")
    if notes:
        print(f"\nWORTH A LOOK ({len(notes)})")
        for n in dict.fromkeys(notes):
            print(f"  . {n}")
    return 1 if problems else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--init", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    if not (args.init or args.check):
        ap.error("pass --init or --check")
    root = project_root()
    return do_init(root, args.force) if args.init else do_check(root)


if __name__ == "__main__":
    raise SystemExit(main())
