# Reviewing the render

Claude cannot press play. It **can** render, pull frames out, and look at them
— and that closes most of the gap. What follows is what gets checked by
machine, what gets checked by eye, and what genuinely needs a human watching.

Nothing goes to the user unreviewed. "It compiled" is not a review.

## 1. Render

```
python scripts/render.py Edit --out 04_output/preview/edit.mp4 --scale 0.5
```

Remotion normally downloads its own browser. Where that download is blocked,
pass `--browser /path/to/chrome` or set `BROWSER_EXECUTABLE` in `.env`; the
script finds an installed Chrome on its own in most cases.

Render a 540p preview for review and a full-size master only at the end.

## 2. Check

```
python scripts/review.py 04_output/preview/edit.mp4
```

**Checked automatically:**

- resolution against the chosen format
- duration against the manifest
- blank and black frames
- frozen sections — an animation that stops midway, or a scene that holds a
  dead frame, both show up here
- content inside the platform's unsafe margins
- content touching the frame edge, which usually means clipping
- audio stream present

Content is measured by **edge density**, not colour distance. A white card on a
near-white ground differs from its ground by about five levels of luma; judging
by colour would call that frame empty when it plainly is not.

**Produced for looking at:**

- `04_output/review/contact-scenes.png` — one frame per scene
- `04_output/review/contact-cuts.png` — four frames across every cut, which is
  where blank frames, overlaps and incoming text colliding with outgoing text
  actually show up
- `04_output/review/frames/` — every frame it pulled

## 3. Look

Open both contact sheets. This is not optional and it is not the same as
reading the report. Specifically:

- does each scene have one obvious subject?
- do two scenes in a row look the same? That is the most common failure
- is any text sitting on top of other text, or on a busy part of the picture?
- is anything cropped by a camera move?
- at the cuts: does the incoming frame overlap the outgoing one?
- is the type readable at thumbnail size? If not, it is too small for a phone

Fix what the frames show before sending anything.

## 4. Component tests

Before building a whole edit from a new component, render it alone:

```
python scripts/render.py Edit --frames 0-60 --out 04_output/preview/test.mp4
```

Compiling proves nothing about how a thing looks. A component that has never
been rendered has not been tested.

## 5. Report honestly

Say which checks ran and what they covered, then say plainly what still needs
a person:

- whether the motion reads as smooth and deliberate
- whether the pacing gives time to read and understand
- **audio** — levels, music fit, abrupt cuts. Claude cannot hear it, and no
  frame inspection substitutes
- whether the edit communicates the script

Never claim to have watched it. Say what was inspected.
