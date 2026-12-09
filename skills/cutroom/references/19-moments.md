# Moments, and the three layers of motion

The rulebook taught a vocabulary but never said *how much*. That is why edits
come back over-decorated: every technique that is available gets used, every
scene gets treated, and the result reads as a demo of effects rather than as a
film. This file sets the budget.

## The rule: a cut moves in three places, and nothing else moves

1. **The entrance.** The first beat of a scene arrives — type sets, the subject
   lands, the frame settles. About 0.8-1.2s, then the scene stands.
2. **One dealt moment**, in a beat of its own, big enough to remember.
3. **The baseline layer**, continuous and nearly invisible: the slow drift that
   keeps a held shot alive, the captions doing their job, the cut itself.

Nothing else moves. No element slides in because it can. No card staggers, no
counter runs, no element pulses, unless it *is* the dealt moment of that film.

A technique with no stated purpose is cut. The manifest names every motion and
what it is for in one line — "the card lifts so the eye goes there before the
line lands". If that sentence cannot be written, the motion does not belong.

## The budget

| Film length | Moments | Never |
|---|---|---|
| Under 20s | 1 | 2 |
| 20-45s | 1, 2 if it earns it | 3 |
| 45-90s | 2, in different beats | 3 |
| Over 90s | 2, 3 only if the film has acts | 4 |

Two moments never sit in the same beat, and never next to each other. A film
with three moments has no moments: the viewer stops noticing by the second.

Everything that is *not* the moment runs on the baseline layer. That is the
whole point. A moment reads as a moment because the film around it is calm.

## The pool

A moment is one identifiable idea, not a stack of them.

| id | what it is | mediums it suits |
|---|---|---|
| `match-cut` | two shots share a shape; the cut lands on it | a-roll, product |
| `type-takeover` | the screen becomes the sentence | typography |
| `pull-to-detail` | the camera goes in until one thing fills the frame | product, graphics |
| `reveal-in-place` | the thing that was wrong becomes the thing that is right | product, graphics |
| `count-lands` | a number arrives and settles, once | graphics |
| `freeze-and-mark` | motion stops, the frame is annotated, motion resumes | a-roll, b-roll |
| `stack-builds` | items land one by one and stay | graphics |
| `ground-flip` | the field inverts, light to dark or dark to light | typography |
| `one-word-held` | a single word fills the frame for a full beat | typography |
| `cursor-answers` | a dead interaction is shown, then a live one | product |

## Deal them; do not choose them

Choosing by taste is how every film ends up with the same two moves. Deal:

```bash
python scripts/deal.py --profile product-walkthrough --seconds 30 \
  --mediums product,typography,graphics --history 04_output/.history.json
```

The deal takes the profile's pool, drops anything the mediums in the manifest
cannot carry, drops what the last three films used, and returns the count the
budget allows. Record it in the manifest as `moments`.

Override the deal only with a reason written in the manifest — "match-cut,
because the script names the same shape twice". A taste override with no reason
is the thing this file exists to prevent.

## What this changes in the rulebook

`02-rulebook.md` keeps its vocabulary. It stops being a checklist. The five
keys describe what the graphics medium *can* do; this file decides how often
anything is allowed to happen at all. Where the two disagree, this file wins.
