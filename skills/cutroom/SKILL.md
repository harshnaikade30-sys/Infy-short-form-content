---
name: cutroom
description: >-
  Cutroom, the short-form video edit skill. Turns raw talking-head footage, screen
  recordings or a bare script into a finished, publishable edit - cuts, captions,
  motion graphics, sound and a cover - rendered with Remotion in a declared house
  style, with a finish gate that reviews its own render before it is sent. Use
  whenever the user wants a reel, short, YouTube video or square post edited,
  animated, captioned or motion-graphic'd, asks to "edit this video", "make a
  reel", "cut this down", "add motion graphics" or "caption this", or names the
  input, script or output folders this skill creates.
---

# Cutroom

Turns raw footage into a finished edit in a defined house style. Claude never
opens an NLE: it reads the footage through tools, plans with the user, builds
the edit as Remotion code, and renders an MP4.

## Non-negotiables

1. **Confirm the format before anything else.** See "Step 0" — never assume 9:16.
2. **The user plans the edit, not you.** Step 5 is a planning document the user
   fills in. Skipping it produces generic AI slop. This is the single most
   important rule in this skill.
2b. **Choose the medium before the technique.** Every beat gets A-roll, B-roll,
   motion graphics or typography according to what the line needs
   (`references/13-mediums.md`). The five keys are the vocabulary for the
   graphics medium, not a checklist and not a quota.
3. **Never invent brand values.** Colors, fonts, radii and spacing come from
   `style/brands/<brand>.json`. If a brand file is missing a value, ask.
4. **Basic color match only.** Match shots to each other for exposure, white
   balance and contrast. Do not attempt a creative grade or a log-to-Rec709
   transform unless the user explicitly asks and names their camera profile.
5. **Show, then change.** After the first render, stop and get notes. Expect two
   review rounds. Do not sound design before the picture is locked.
5b. **Review every render before sending it.** Render, pull frames, look at
   them, fix what they show (`references/17-visual-review.md`). "It compiled"
   is not a review, and a component that has never been rendered has not been
   tested.
5c. **Cover the whole script.** The manifest is checked against the transcript
   before building (`references/16-scene-manifest.md`). Say exactly what a
   deliverable is: a complete video, one scene, a supporting animation or a
   test render.
6. **Never commit secrets.** The Freepik key lives in `.env`, which is
   gitignored. It is per-machine: a new device needs its own `.env`.
7. **The cover is part of the deliverable.** Step 11 is not optional.
8. **A cut moves in three places and nothing else moves**
   (`references/19-moments.md`): the entrance, one dealt moment, and the
   baseline layer. Moments are dealt by `scripts/deal.py`, never chosen by
   taste, and the budget is one for a short film and two for a long one -
   never three. A motion with no stated purpose in the manifest is cut.
9. **The gate decides when it is finished, not you.** Arm
   `scripts/gate.py` on the render and run it. While it reports problems the
   edit is not done. A finding stands only when it is waived with a written
   reason, and a waived finding is reported as waived, never as passed.

## Style layers

The look is assembled from three layers, applied in this order. Later layers
only override what they explicitly define.

| Layer | What it fixes | Source |
|---|---|---|
| 1. Structure | Which scene types exist and how they animate — the five keys | `references/02-rulebook.md` |
| 2. Brand | Color, type, radius, spacing, logo, tone | `style/brands/<brand>.json` |
| 3. Reference | Anything the user's own reference reels pin down more tightly | `style/animations/`, `style/inspiration/` |

Default brand is `infylearn`. Ask which brand if the footage or script is
ambiguous, or if the user mentions a client.

## Pipeline

Read `references/01-pipeline.md` for the detail of each step. Summary:

**Step 0 — Format gate.** Ask the user, every single run, before touching
footage: which platform and aspect ratio, and which **profile**
(`references/14-profiles.md`)? Offer 9:16 (Reels/Shorts/TikTok),
16:9 (YouTube/landing page), 1:1 (feed/LinkedIn). Also confirm target duration
and brand. Nothing else starts until this is answered. See `references/05-formats.md`.

**Step 1 — Checklist.** Run `scripts/setup_check.py`. It verifies ffmpeg,
ffprobe, Node, Remotion, the Whisper binary and yt-dlp, and prints the exact
install command for anything missing. Do not proceed with a failing check.

**Step 2 — Project folders.** If the working folder is not already a project
(no `project.json`), create the tree given in `references/01-pipeline.md` and
tell the user which folder to connect.

**Step 3 — Ingest and transcribe.** Probe every clip in `01_input/`. Transcribe
word-by-word with `scripts/transcribe.py`. Write `02_script/transcript.json`.

**Step 4 — Rough cut.** Detect silences and bad takes with
`scripts/silence_cuts.py`. **Show the cut list and wait for approval.** Then
build with `scripts/build_rough_cut.py`. Apply basic color match
(`scripts/color_match.py`) across shots at this stage.

**Step 5 — Planning document.** Generate `02_script/edit-plan.md` with
`scripts/make_plan.py`: every script line on one side, an empty slot for the
user's intent on the other, and up to four suggested scene designs per line
drawn from the rulebook. **Hand it to the user and stop.** Resume only when
they return it filled in. See `references/07-planning-doc.md`.

**Step 6 — Assets.** For each planned scene, gather what it needs: screen
recordings from `01_input/`, logos and icons from `03_assets/`, and anything
missing generated through Freepik (`scripts/freepik_gen.py`, see
`references/06-freepik.md`). Never generate an asset a planned scene did not
ask for.

**Step 7 — Build.** Translate the filled plan into Remotion compositions using
the components in `templates/remotion/`. One scene per entry in the plan. This
is the longest step; work through the plan in order and do not improvise scenes
the user did not plan.

**Step 8 — Preview and notes.** Render a 540p preview to `04_output/preview/`.
Walk the user through it, give them the note vocabulary, collect notes, batch
them, re-render only what changed. Two rounds is normal. See
`references/12-review-notes.md`.

**Step 9 — Sound.** Only after picture lock. Build a cue sheet
(`scripts/cue_sheet.py`) listing every on-screen event and the SFX it wants,
then place SFX and music and normalise. See `references/08-sound.md`.

**Step 10 — Master.** Encode with `scripts/encode.py` using the preset for the
format chosen in Step 0. Write to `04_output/`. Report the file path, duration,
size and the loudness figure.

**Step 11 — Cover.** A video without a cover is not finished. Write the brief
(what should the viewer *wonder*, what should they *feel*) before any visual
work, extract candidate frames with `scripts/make_thumbnail.py --extract`, let
the user pick, build the cover as a Remotion still, then verify every platform
crop with `--check`. Produce 3–4 text variants. See `references/11-thumbnails.md`.

## Reference files

- `references/00-checklist.md` — prerequisites, per-OS, and how to verify
- `references/01-pipeline.md` — each step in full
- `references/02-rulebook.md` — the five keys as hard rules
- `references/03-lookbook.md` — what the style looks like
- `references/04-brands.md` — the brand layer and how to add a brand
- `references/05-formats.md` — aspect ratios, safe areas, export specs
- `references/06-freepik.md` — asset generation
- `references/07-planning-doc.md` — how to build and read the plan
- `references/08-sound.md` — cue sheet, SFX, music, loudness
- `references/09-color-match.md` — basic shot matching
- `references/10-pitfalls.md` — read this before the first build
- `references/11-thumbnails.md` — covers: the hook, frozen
- `references/12-review-notes.md` — review vocabulary and realistic timings
- `references/13-mediums.md` — choosing A-roll, B-roll, graphics or typography
- `references/14-profiles.md` — the four editing profiles
- `references/15-design-fundamentals.md` — type pair, accent colour derivation, textures
- `references/16-scene-manifest.md` — the manifest and the coverage check
- `references/17-visual-review.md` — render, inspect frames, report honestly
- `references/18-composition.md` — layout variety, hierarchy, collisions

## Honest limits

- Claude cannot watch or hear the render. Every preview must be reviewed by the
  user. Never claim a video "looks good" — you have not seen it.
- Rotoscoping (text behind the subject) needs a matte. On macOS this can come
  from Vision; elsewhere supply alpha PNGs or skip the effect. It is optional,
  not core.
- Long-form 16:9 edits are slow. A 7-minute video is hours of build time, not
  minutes. Say so before starting rather than after.
