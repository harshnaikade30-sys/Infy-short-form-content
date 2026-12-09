# Training prompt — deriving style from reference reels

Optional. Use when you want the skill to pick up pacing and scene vocabulary
from a specific set of reels, rather than relying on the rulebook alone.

Put 8–15 reference videos in `style/inspiration/videos/` first. `yt-dlp` will
fetch them if they are public.

---

```
Study the reference videos in style/inspiration/videos/ and extend the
video-edit skill's style definition from them.

For each video:
  1. Transcribe it word by word with scripts/transcribe.py.
  2. Extract a frame every 0.5s into style/inspiration/frames/<video>/.
  3. Note every distinct on-screen design you see: what it is, when it appears
     relative to what is being said, how it enters and leaves, how long it holds.

Then, across all of them, write:
  - style/animations/<nn>-<name>.md — one file per distinct animation, each with
    the frames that show it, a keyframe description, and the script context that
    triggered it.
  - A short report telling me: how often a graphic appears per minute, the ratio
    of A-roll to full-screen, the average scene length, and anything these reels
    do that references/02-rulebook.md does not already cover.

Rules:
  - Do not change style/brands/*.json. References never override brand tokens.
  - Do not change references/02-rulebook.md. Propose additions to me instead.
  - If a reference does something the rulebook forbids (bounce easing, per-word
    captions, three accent colours), say so rather than copying it.
```

---

## Why this is separate from the rulebook

The rulebook is the structure and it is stable. References are observations and
they are a snapshot. Keeping them apart is what stops the style drifting every
time someone adds a reel they liked.
