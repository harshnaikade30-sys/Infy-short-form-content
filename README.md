# video-edit

A Claude skill that turns raw footage into a finished, premium edit — cuts,
captions, motion graphics, sound design and music — rendered with Remotion.

Install it on any machine, point it at a folder of footage, and it produces the
same house style every time. That reproducibility is the whole point: the style
lives in this repo as text and tokens, not in one person's head or one laptop.

Runs natively on **Windows, macOS and Linux**. No WSL. No Premiere Pro.

New here, or picking this up after a gap? **[`CONTEXT.md`](CONTEXT.md)** is the
cold-start briefing: what exists, what was decided and why, what is still open,
and the sharp edges.

---

## Quick start

**Windows — one command, everything:**

```powershell
git clone https://github.com/harshnaikade30-sys/Infy-short-form-content.git
cd Infy-short-form-content
powershell -ExecutionPolicy Bypass -File .\setup-windows.ps1
```

The `.ps1` only installs the toolchain via winget and refreshes PATH; all the
real work is in `setup.py`, which runs the same on every platform. It creates
the Remotion project with the templates and brand tokens, installs the skill,
and prompts once for the Freepik key (stored in a gitignored `.env`, never
committed).

**macOS / Linux:**

```bash
python3 setup.py
```

**Already have the toolchain?** Skip winget entirely:

```powershell
python setup.py --brand infylearn --project .\reels
```

Then paste [`prompts/00-bootstrap.md`](prompts/00-bootstrap.md) into Claude. It
asks for your format, creates the project folders, and stops.

---

## How it works

Claude can't see or hear a video. It reads one, through tools:

| Tool | Job |
|---|---|
| ffmpeg / ffprobe | cuts, concatenation, colour matching, encoding |
| Faster-Whisper | word-level transcript, so Claude knows what is said when |
| Remotion | motion graphics as React code, rendered to MP4 |
| yt-dlp | pulling reference reels |
| Freepik API | generating images and clips a scene needs (optional) |

The pipeline runs in eleven steps, detailed in
[`skills/video-edit/references/01-pipeline.md`](skills/video-edit/references/01-pipeline.md).
Two of them are hard stops where Claude waits for you:

**Step 0 — the format gate.** Every run begins by asking which platform,
aspect ratio, duration and brand. Nothing is assumed.

**Step 5 — the planning document.** Claude generates a document with every
script beat and up to four suggested scene designs, then stops. You decide what
each moment shows; Claude decides how to build it. This is the step that
separates a real edit from AI slop, and the skill will not skip it.

It finishes at **Step 11 — the cover**, because a video without a thumbnail
isn't done. Covers are briefed from what the viewer should *wonder* and *feel*,
built as a Remotion still so they're brand-locked, then checked against every
crop the platform applies: the TV 50% test for YouTube, the 4:5 feed and 1:1
grid crops for Reels.

---

## The style, in three layers

| Layer | Fixes | Lives in |
|---|---|---|
| **Structure** | Which scene types exist and how they animate | `skills/video-edit/references/02-rulebook.md` |
| **Brand** | Colour, type, radius, motion timing, tone | `style/brands/<id>.json` |
| **Reference** | Pacing and vocabulary from your own reels | `style/animations/`, `style/inspiration/` |

Later layers only override what they explicitly define. A reference reel never
overrides a brand token — that is how the look stays consistent while still
learning from new material.

Type is Poppins throughout, with an italic Garamond for the one or two
highlighted words per caption line. Video type deliberately differs from
product UI type (Lato/Inter) — caption type at 64px and UI type at 14px are
different jobs.

### The five keys

The scene vocabulary, in full in the rulebook:

1. **Captions** — lower third, gradient scrim, two type weights, phrase-grouped pops
2. **UI listicles** — rhombus chapter markers, introduced once and recalled
3. **UI pops and counters** — before/after, notification, circular counter, list pop
4. **Hooks** — speaker + text + one visual, eyes on the upper third
5. **Full-screen animations** — listicle walks, single-element scenes, full-screen text, out-of-frame zooms

---

## Repo layout

```
skills/video-edit/
  SKILL.md              what Claude reads first
  references/           the style definition and the pipeline
  scripts/              transcribe, cut, colour-match, plan, cue, encode
  templates/remotion/   React components implementing the five keys + the cover
style/
  brands/               brand token files — the single source of truth for colour and type
  animations/           per-animation breakdowns derived from reference reels
  inspiration/          screenshots (videos are gitignored — see below)
  thumbnails/           cover references and their mechanisms
prompts/
  00-bootstrap.md       paste into Claude on a new machine
  01-train-from-references.md
```

### Why reference *videos* aren't in the repo

Git handles text and images well and video badly. What makes the output
reproducible is the *derived* material — the rulebook, the brand tokens, the
animation breakdowns, the screenshots — and all of that is small, diffable and
reviewable. Raw reels are gitignored; keep them in shared storage and link them
from `style/inspiration/README.md` if you need the originals.

---

## Adding a brand

Copy `style/brands/infylearn.json`, change `id` and `name`, fill every field.

A brand file with a `TODO` value is incomplete, and the skill **refuses to
build** with it rather than guessing a colour. `board-infinity.json` ships in
that state deliberately — fill it in before using it.

---

## Working on this repo

Run before committing:

```bash
python tools/check_encoding.py && git commit ...
```

Mind the `&&`. Piping it into anything (`| tail`) throws away its exit code,
and a failing guard then lets the commit through — which has already happened
once.

It enforces two rules that exist because breaking them cost a debugging round:
`.ps1` files must be pure ASCII **and** carry a UTF-8 BOM, and `.py` files must
be pure ASCII.

Windows PowerShell 5.1 reads a `.ps1` as the system ANSI codepage unless the
file has a BOM. A UTF-8 em dash then decodes as three cp1252 characters, the
last being a right smart quote -- which PowerShell treats as a string
delimiter. The string closes early, every subsequent brace unbalances, and the
parser blames a line nowhere near the real problem. The same class of bug makes
Python's `print()` raise `UnicodeEncodeError` on a legacy Windows console.

So: plain hyphens, straight quotes, no arrows or middle dots in code. Markdown
is unaffected -- write prose normally.

## Honest limits

- **Claude cannot watch the render.** Every preview needs human eyes. The skill
  is written never to claim a video looks good.
- **Long-form is slow.** A 7-minute edit is hours of build time and a large
  chunk of a usage window. Short-form is where this pays off.
- **Rotoscoping is optional.** Text-behind-subject needs a matte; on Windows
  and Linux you supply alpha PNGs or skip it.
- **Colour is matched, not graded.** Shots are matched to each other. There is
  no log conversion and no creative look.
- **Freepik bills separately** from a consumer subscription, and the key is
  per-machine: every new device needs its own `.env`.
- **Covers are checked, not judged.** Claude can verify the crops, contrast and
  clutter. Whether a cover earns a click is your call, then the data's.

---

## Credit

The pipeline shape draws on three public walkthroughs: Joseph's five-key
short-form style and his reference-folder-plus-breakdown training method,
Dheeraj Mehra's four-tool setup and Reference/Input/Output folder convention,
and Aprilynne Alter's thumbnail notes — the 50% test, question-and-emotion-first
briefing, and sourcing mechanisms rather than images. No author's own skill or
material is included here; this is an independent implementation of the
approaches.
