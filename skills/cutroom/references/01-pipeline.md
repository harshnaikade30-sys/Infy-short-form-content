# Pipeline in full

## Step 0 — Format gate

Ask, every run, before touching footage:

1. **Platform and aspect** — vertical 9:16, landscape 16:9, or square 1:1?
2. **Target duration** — a number, even a rough one.
3. **Brand** — which brand file applies?

Use a question UI if one is available; otherwise ask in plain text. If the user
has already stated all three in their request, confirm them back in one line
rather than asking again.

Record the answers in `project.json` at the project root so a resumed session
does not re-ask.

## Step 1 — Checklist

`python scripts/setup_check.py`. It exits non-zero on a missing tool and prints
the install command for the current OS. Do not proceed past a failure; a
half-installed pipeline fails three steps later in a confusing way.

## Step 2 — Project folders

If `project.json` is absent, create the tree below and tell the user to connect
the project folder.

## Project folder tree

Create this beside (not inside) the skill, named after the video:

```
<project>/
  project.json          format, duration target, brand
  .env                  FREEPIK_API_KEY=...   (never commit)
  01_input/             raw footage, screen recordings, B-roll
  02_script/            script, transcript.json, cuts.json, edit-plan.md, cue-sheet.md
  03_assets/
    brand/              logo files
    generated/          Freepik output, cached with .json sidecars
  04_output/
    preview/            540p review renders
                        masters land directly in 04_output/
```

`project.json` holds the Step 0 answers so a resumed session does not re-ask:

```json
{ "name": "hiring-reel", "format": "vertical", "brand": "infylearn", "duration_target": 45 }
```

The folders are numbered so they sort in pipeline order, and so a glance tells
you how far along an edit is.


## Step 3 — Ingest and transcribe

- `ffprobe` every file in `01_input/` — resolution, fps, duration, audio
  layout. Report anything inconsistent (mixed frame rates especially).
- `python scripts/transcribe.py` writes `02_script/transcript.json` with
  word-level timings.
- If the user supplied a written script in `02_script/`, reconcile it against
  the transcript and flag lines that were not actually said.

## Step 4 — Rough cut

- `python scripts/silence_cuts.py` proposes cuts: silences over the threshold,
  repeated takes, filler words.
- **Show the cut list. Wait for approval.** Report how much runtime it removes.
- `python scripts/build_rough_cut.py` builds `04_output/rough-cut.mp4`.
- `python scripts/color_match.py` matches shots. See `09-color-match.md`.

## Step 5 — Planning document

`python scripts/make_plan.py`, then stop. See `07-planning-doc.md`. This is a
hard stop, not a checkpoint you pass through.

## Step 6 — Assets

Walk the filled plan. For each scene, list what it needs. Resolve from
`01_input/` and `03_assets/` first; generate the remainder through Freepik
(`06-freepik.md`). Report anything you could not resolve before building.

## Step 7 — Build

Translate the plan into Remotion compositions, one per beat, using
`templates/remotion/`. Work in plan order. Build in batches of roughly ten
beats and check the project still compiles between batches — a single broken
component otherwise takes the whole render down with an unhelpful error.

Do not improvise scenes the user did not plan. If a planned scene cannot be
built as described, say so and propose the nearest thing rather than
substituting silently.

## Step 8 — Preview and notes

Render 540p to `04_output/preview/`. Describe what you built, scene by scene,
in a short list — this is how the user knows where to look. Collect notes,
apply them, re-render only affected compositions. Two rounds is normal.

## Step 9 — Sound

Picture must be locked. See `08-sound.md`.

## Step 10 — Master

`python scripts/encode.py --format <format>`. Write to `04_output/`. Report
path, duration, file size, and measured loudness. Remind the user that the
loudness is measured but the mix has not been heard.

## Step 11 — Cover

Run after the master. Full detail in `11-thumbnails.md`; the shape is:

1. Write the brief — what the viewer should wonder and feel — before designing.
2. `python scripts/make_thumbnail.py --extract` for candidate hero frames.
   Show them to the user; the ranking is a sharpness heuristic, not taste.
3. Build the cover as a Remotion still from `templates/remotion/Thumbnail.tsx`.
4. `python scripts/make_thumbnail.py --check` to see every crop the platform
   applies — the TV 50% test for landscape, the 4:5 and 1:1 crops for vertical.
5. Write 3-4 headline variants. On landscape, tell the user to A/B test them.

Report the cover path alongside the master.
