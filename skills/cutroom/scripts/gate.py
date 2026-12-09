"""The finish gate.

An edit is not finished while the review still finds a problem it could fix.
This counts rounds, so a build iterates for real and still ends rather than
looping on the same note forever.

    python scripts/gate.py --arm 04_output/edit.mp4 --rounds 3
    python scripts/gate.py            # run a round
    python scripts/gate.py --waive "bottom bleed is the dashboard, deliberate"

A waiver needs a reason in the user's words or yours, written down. A problem
that is waived is recorded as waived, never as passed.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STATE = Path("04_output/.gate.json")


def load():
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except ValueError:
            pass
    return {}


def save(s):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(s, indent=2), encoding="ascii")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--arm", metavar="VIDEO",
                    help="start a build on this render")
    ap.add_argument("--rounds", type=int, default=3,
                    help="how many rounds before the gate stops asking (3)")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--waive", action="append", default=[],
                    help="a reason; records the open problems as waived")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()

    s = load()

    if args.arm:
        s = {"video": args.arm, "rounds": args.rounds, "used": 0,
             "scale": args.scale, "waived": []}
        save(s)
        print(f"gate armed on {args.arm}, {args.rounds} rounds")
        return 0

    if not s:
        print("no build is open. Arm one:\n"
              "  python scripts/gate.py --arm 04_output/edit.mp4", file=sys.stderr)
        return 2

    if args.waive:
        s["waived"].extend(args.waive)
        save(s)
        for w in args.waive:
            print(f"waived: {w}")
        return 0

    video = Path(s["video"])
    if not video.exists():
        print(f"the armed render is gone: {video}", file=sys.stderr)
        return 2

    if args.status:
        print(f"{video}  round {s['used']}/{s['rounds']}  "
              f"{len(s['waived'])} waived")
        return 0

    out = subprocess.run(
        [sys.executable, str(HERE / "review.py"), str(video),
         "--scale", str(s.get("scale", 1.0))],
        capture_output=True, text=True)
    print(out.stdout, end="")
    if out.stderr:
        print(out.stderr, file=sys.stderr, end="")

    first = out.stdout.splitlines()[0] if out.stdout else ""
    for line in out.stdout.splitlines():
        if line.startswith("PROBLEMS"):
            first = line
            break

    s["used"] += 1
    save(s)

    clean = first.startswith("PROBLEMS: none")
    left = s["rounds"] - s["used"]

    print()
    if clean:
        print(f"GATE PASSED on round {s['used']}.")
        if s["waived"]:
            print(f"{len(s['waived'])} finding(s) stand waived, not passed:")
            for w in s["waived"]:
                print(f"  - {w}")
        print("Look at the contact sheet before you send it. The gate checks "
              "what a machine can measure; it cannot tell you whether the "
              "film is any good.")
        return 0

    print(f"GATE OPEN. Round {s['used']} of {s['rounds']}.")
    if left > 0:
        print(f"Fix what is listed, re-render, run the gate again. "
              f"{left} round(s) left.")
        return 1
    print("Rounds are spent. Either fix the rest and run with --rounds to "
          "extend, or waive each remaining finding with a written reason:")
    print('  python scripts/gate.py --waive "why this one stands"')
    return 1


if __name__ == "__main__":
    sys.exit(main())
