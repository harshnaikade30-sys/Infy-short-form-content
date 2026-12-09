"""Deal the moments for a film instead of choosing them by taste.

Choosing is how every edit ends up with the same two moves. The deal takes the
pool that suits the film's profile and mediums, drops what the last few films
used, and returns only as many as the budget in references/19-moments.md
allows.
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from _common import die

# id -> (mediums it can be carried by, profiles it suits)
POOL = {
    "match-cut":      ({"a-roll", "product"},                {"educational-talking-head", "educational-hybrid", "premium-motion-graphics"}),
    "type-takeover":  ({"typography"},                       {"educational-hybrid", "premium-motion-graphics", "educational-talking-head"}),
    "pull-to-detail": ({"product", "graphics"},              {"product-walkthrough", "educational-hybrid", "premium-motion-graphics"}),
    "reveal-in-place":({"product", "graphics"},              {"product-walkthrough", "educational-hybrid"}),
    "count-lands":    ({"graphics"},                         {"premium-motion-graphics", "educational-hybrid"}),
    "freeze-and-mark":({"a-roll", "b-roll"},                 {"educational-talking-head", "educational-hybrid"}),
    "stack-builds":   ({"graphics"},                         {"premium-motion-graphics", "educational-hybrid"}),
    "ground-flip":    ({"typography"},                       {"premium-motion-graphics", "educational-hybrid"}),
    "one-word-held":  ({"typography"},                       {"educational-talking-head", "educational-hybrid", "premium-motion-graphics"}),
    "cursor-answers": ({"product"},                          {"product-walkthrough", "educational-hybrid"}),
}

# Two moments that do the same job to the eye never belong in one film.
TWINS = [
    {"type-takeover", "one-word-held"},
    {"pull-to-detail", "reveal-in-place"},
    {"stack-builds", "count-lands"},
]


def budget(seconds: float) -> int:
    if seconds < 20:
        return 1
    if seconds < 45:
        return 1
    if seconds < 90:
        return 2
    return 2


def deal(profile, mediums, seconds, history, seed=None):
    want = budget(seconds)
    pool = [
        mid for mid, (meds, profs) in POOL.items()
        if meds & mediums and profile in profs
    ]
    if not pool:
        die(f"no moment in the pool suits profile '{profile}' with mediums "
            f"{sorted(mediums)}. Either the profile is wrong or the manifest "
            f"has no beat that could carry a moment.")

    recent = [m for film in history[-3:] for m in film]
    fresh = [m for m in pool if m not in recent] or pool

    rng = random.Random(seed)
    rng.shuffle(fresh)

    picked: list[str] = []
    for mid in fresh:
        if len(picked) == want:
            break
        if any(mid in t and t & set(picked) for t in TWINS):
            continue
        picked.append(mid)
    return picked, want


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--seconds", type=float, required=True)
    ap.add_argument("--mediums", required=True,
                    help="comma-separated mediums the manifest actually uses")
    ap.add_argument("--history", type=Path,
                    help="json list of previous films' moments; it is updated")
    ap.add_argument("--seed", type=int)
    args = ap.parse_args()

    history = []
    if args.history and args.history.exists():
        try:
            history = json.loads(args.history.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            history = []

    mediums = {m.strip() for m in args.mediums.split(",") if m.strip()}
    picked, want = deal(args.profile, mediums, args.seconds, history, args.seed)

    print(f"budget  : {want} for {args.seconds:g}s")
    print(f"dealt   : {', '.join(picked)}")
    if len(picked) < want:
        print(f"note    : only {len(picked)} left after the twin and history "
              f"rules; that is the deal, not a shortfall")
    print()
    print("Put this in the manifest as \"moments\", and give each one the beat "
          "it belongs to.")
    print("Override only with a reason written beside it.")

    if args.history:
        history.append(picked)
        args.history.parent.mkdir(parents=True, exist_ok=True)
        args.history.write_text(json.dumps(history[-12:], indent=2),
                                encoding="ascii")


if __name__ == "__main__":
    main()
