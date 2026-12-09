# Project context

A cold-start briefing. Read this first in a new chat, on a new machine, or
after a gap. It covers what exists, what was decided and why, what is still
open, and where the sharp edges are.

Last updated: 2026-12-09.

---

## 1. What this is

Two things, built together:

1. **A shareable Claude skill** (`skills/video-edit/`) that turns raw footage
   into a finished short-form edit — cuts, captions, motion graphics, sound,
   cover — rendered with Remotion. It is meant to produce the same result on
   any machine, for anyone on the team.
2. **A demo reel** being made with it, to prove the thing works end to end.

The owner is Harsh (product design / marketing at Board Infinity, owns the
InfyLearn design system). He works through Claude chat and does not want to be
handed terminal commands to run himself — build it, push it, and tell him what
changed.

**Repo:** `github.com/harshnaikade30-sys/Infy-short-form-content` (private)
**Head at writing:** `cda7c17`, 10 commits, 55 tracked files.

---

## 2. Where the ideas came from

Three public walkthroughs. None of their material is in the repo; this is an
independent implementation of the approaches.

| Source | What was taken |
|---|---|
| Joseph (Ultimate Editors), "How to Edit Premium Instagram Reels Using ONLY Claude" | The five-key style system; the reference-folder + Figma-breakdown training method; **the planning document**, which is the step that matters most |
| Dheeraj Mehra, "Claude Edited My Next YouTube Video in 90 Minutes" | The four-tool local setup (ffmpeg, Whisper, Remotion, yt-dlp) and the Reference / Input / Output folder convention |
| Aprilynne Alter, "give me 9 minutes, I'll make your thumbnails 81% better" | Cover briefing: question-and-emotion before subject; survive the crop; collect mechanisms not images; the three quick fixes |

The five keys, in full in `skills/video-edit/references/02-rulebook.md`:
captions, UI listicles, UI pops and counters, the hook, full-screen animations.
Plus a fifth device added from the transcript — **the pattern break** (track the
subject, desaturate, reverb, no graphic) for the line that undercuts.

---

## 3. Decisions, and why

These are the ones that would be easy to undo by accident.

**Remotion renders everything; no Premiere.** A paid, Mac/Windows-only NLE
driven by GUI automation cannot give the same output on every machine, which is
the whole premise. Remotion is code, so it can.

**Captions are assembled, not flowed.** Accent words are placed first; the body
words are fitted into the gaps *around* them. The result is deliberately
irregular. A centred two-line block with one word coloured is the wrong thing
even though it holds the same words. `Captions.tsx` takes **rows** with per-row
`align`, `scale` and `offset` for this reason; a flat token list still renders,
as one centred row, which is the look the style exists to avoid.

**Two type layers.** Poppins for the film's own captions and titles; the
product's own face (Lato) inside any rebuilt UI. Caption type at 64px and UI
type at 14px are different jobs.

**Garamond, not Apple Garamond.** Harsh asked for the italic serif accent face
Joseph uses. Apple Garamond is Apple-proprietary — not on Windows, not on Google
Fonts, not redistributable. A render on a Mac would not match a render on his
PC. So `style/brands/*.json` records `accentPreferred: "Apple Garamond"` as
intent and `accent: "EB Garamond"` as what renders. Move it into `accent` if the
real face ever gets licensed everywhere.

**Board Infinity and InfyLearn share tokens** for now; InfyLearn sits under
Board Infinity. The two brand files are identical apart from the logo path.
Fork them if the brands ever diverge.

**A brand file with a `TODO` value refuses to build.** A wrong brand colour is
worse than a stopped build.

**Native Windows, no WSL.** The usual reason these pipelines demand WSL is
Whisper.cpp needing `make` and a C compiler. `pip install faster-whisper` ships
prebuilt wheels for every dependency, so nothing compiles.

**Reference reels are committed; working media is not.** `.gitignore` blocks
video everywhere except `style/inspiration/videos/`. What makes the style
portable is the *derived* material — rulebook, tokens, animation breakdowns,
screenshots — all small and diffable.

**Two hard stops in the pipeline.** Step 0 asks platform, aspect, duration and
brand on every run. Step 5 generates the planning document and halts for the
user to fill in. Skipping Step 5 is what produces generic AI edits; the skill is
written to push back once and offer to draft the plan rather than skip it.

---

## 4. Harsh's machine

Windows 11, PowerShell 5.1. Intel integrated graphics, so everything is CPU.

| Thing | State |
|---|---|
| Python | **3.13, Microsoft Store build** — packages land in a redirected user path |
| ffmpeg / ffprobe | 9.1, via winget |
| Node | 22.22.0 |
| yt-dlp | 2026.12.06 |
| faster-whisper | 1.2.1, `medium` model downloaded and cached |
| Remotion | installed in `C:\Users\harsh\Infy-short-form-content\reels` (242 packages) |
| Skill | installed at `C:\Users\harsh\.claude\skills\video-edit` |
| Freepik key | in `reels\.env`, gitignored. **Never commit it, never print it back.** |

Setup is `setup-windows.ps1` (winget + PATH refresh) handing off to `setup.py`,
which does all the real work and is testable on any platform.

---

## 5. Where the pipeline can and cannot run

**On Harsh's machine:** everything.

**In a Claude chat session:** not the whole thing. The egress proxy allowlists
hosts, and three that matter are blocked:

| Host | Needed for | Status |
|---|---|---|
| `huggingface.co` | Whisper model weights | blocked |
| `storage.googleapis.com`, `edgedl.me.gvt1.com` | Remotion's headless Chrome | blocked |
| `api.freepik.com` | generated assets | blocked |
| `registry.npmjs.org`, `pypi.org` | package installs | reachable |

**This is fixable by Harsh**, in claude.ai → Settings → Capabilities → allowed
domains. Add those plus `cdn-lfs.huggingface.co` and the full pipeline runs in
chat. Until then: ffmpeg works fully in-session (probe, silence detection, cuts,
colour match, encode), and `/usr/bin/google-chrome` + Playwright can render HTML
to images — which also suggests Remotion could work in-session via its
`browserExecutable` option. Untested.

Do not route around a 403 from that proxy; it is policy, not a glitch.

---

## 6. The demo reel in flight

**Script:** "Can you tell which dashboard card is clickable?" — 90 s, vertical
9:16, conversational. A UX teardown of the InfyLearn student dashboard: three
cards (Courses, Assignments, Attendance), only a tiny corner arrow opens the
assignment list, fixed by naming the action and making the whole card
clickable. Harsh wrote it with visuals and spoken lines per time block, so
**Step 5 is already done** — map his table onto `edit-plan.md` rather than
generating suggestions.

**Footage on hand:** one 61 s clip, `BITS_maths_probability_4K`, 3840x2160,
25 fps, h264, stereo. It is a **green screen** (`#0FC54B`, evenly lit, keys
cleanly at chromakey similarity 0.14) of a BITS Pilani Digital presenter talking
about probability. Audio is at -18.1 LUFS.

Two things follow from that. First, **the green screen removes the rotoscoping
limitation** — text-behind-subject is an ffmpeg filter, not a Mac-only Vision
call. Second, the audio is about probability and the script is about dashboards,
so the decision was: **use it as silent A-roll with the script's captions**.
Honest as a pipeline demo, not publishable.

**Missing:** the two screen recordings (broken dashboard with failed clicks;
revised dashboard with the tinted click area). Harsh asked for Claude Motion to
supply them.

### The Motion film

**`Which card is clickable?`** — slug `87b96063-ce36-45fd-a578-9f5b04376239`,
url `https://claude.ai/artifact/Hm4wtqm67N5cy9BrtQBSjJ`. 1080x1920, 60 fps, 30 s,
five scenes, stage `final`.

| id | dur | what |
|---|---|---|
| `ask` | 5 s | The dashboard, three cards, the question. Barely moves, so there is time to choose |
| `miss` | 9 s | Cursor clicks the heading, then the card body. Nothing. Finds the arrow; the list runs open |
| `guess` | 5 s | Hard cut to near-black. Type alone: the point of the film |
| `name` | 5.5 s | The arrow is replaced by "View assignments" with a blue chevron |
| `whole` | 5.5 s | Tint shows the full target area; the heading click works; camera pulls back on the closing line |

Scored at 120 bpm so every cut lands on a beat, with 14 s and 30 s on bar lines.
Original music, marimba / electric piano / pad.

The dashboard UI is **invented from the script's labels**, not lifted from the
real product — there was no repo access. Real screens would replace it. It is
built from the Board Infinity app tokens (Lato, neutral ramp, `#0066CC`) so the
proportions are right, scaled 2.3x so 14 px UI text reads at phone size.

Motion exports MP4 from the film's own page; Claude cannot render a video file.

---

## 7. Design systems

Two artifacts are listed to this account:

| Title | Slug |
|---|---|
| Board Infinity | `c4f08ed0-9978-4618-acfc-a13f162daf1f` |
| Board Hub | `b1cedaf3-96c9-4c73-9cde-c1a3c84b70b4` |

Board Infinity's `project/tokens.json` is the real source for product UI:
marketing type is Inter, **product type is Lato**, app blue `#0066CC`, brand
blue `#0075EB`, neutral ramp `#FFFFFF` through `#000000`, card radius 18,
navy-tinted shadows. `style/brands/infylearn.json` in this repo mirrors the
colour and shape tokens for video.

---

## 8. Style references

Supplied as targets for the reel. They are **two different styles**, and the
tension is unresolved:

- `o1DLUZm3eqg` — @ping.motiongraphics, pure UI motion design, no presenter.
  Before/after, 3D-tilted UI, big bold type. Matches "premium".
- `or4-ie0Psg8` and `4-bXPPHk3qI` — @BuildersCentral. Much rawer: footage plus
  bold captions, and a split-screen with product on top and presenter below.
  **That split-screen is structurally closest to the script.**

Two of the three are simpler than the rulebook's five-key density. If they are
the real target, the rulebook is over-specified and should be adjusted
deliberately rather than left to fight the references.

---

## 9. Still open

1. **Screen recordings** for the reel — the Motion film covers the dashboard
   beats; the rest of the script's screen work does not exist yet.
2. **Reference reels and thumbnail references** — `style/inspiration/videos/`
   and `style/thumbnails/references/` are empty. Until they are filled, the
   style has structure but no observed pacing. `prompts/01-train-from-references.md`
   derives the breakdowns once they are in.
3. **Green-screen scene type** — proposed, not built. Keying, background
   compositing and text-behind-subject as a first-class scene.
4. **Rulebook density vs the references** — see section 8.
5. **The allowed-domains change** — see section 5.
6. **Nothing has been rendered yet.** The Remotion components parse and the
   brand tokens wire through, but they have never been executed. `SMOKE-TEST.md`
   is the plan for the first real run.

---

## 10. Sharp edges

**Run scripts, do not just compile them.** Two bugs reached Harsh because
`py_compile` passed: a `NameError` from a function deleted by a careless
slice-replace, and a `shutil` import that was never added. `tools/check_encoding.py`
now runs pyflakes as well; use it before every commit.

**`.ps1` files must be pure ASCII with a UTF-8 BOM.** Windows PowerShell 5.1
reads them as the system ANSI codepage without a BOM, so a UTF-8 em dash decodes
as three cp1252 characters ending in a **right smart quote** — which PowerShell
treats as a string delimiter. The string closes early, every later brace
unbalances, and the parser blames an unrelated line. The same class of bug makes
Python's `print()` raise `UnicodeEncodeError` on a legacy Windows console. The
guard enforces both rules; it found 25 further latent crashes on first run.

**Assert what survives an edit, not just what arrives.** The deleted-function
bug passed its own assertion because the assertion only checked the new text was
present.

**Claude cannot watch or hear a render.** Never claim a video looks good. The
skill is written to say so; keep it that way.

**Long-form is expensive.** A 30-60 s vertical edit is 1.5-2 hours end to end.
A 7-minute 16:9 edit is several hours. Say so before starting.

---

## 11. Picking this up

1. Read `README.md`, then `skills/video-edit/SKILL.md`.
2. `skills/video-edit/references/` holds the pipeline, rulebook, lookbook, brand
   layer, formats, Freepik, planning doc, sound, colour match, pitfalls, covers
   and review notes, numbered in pipeline order.
3. `prompts/00-bootstrap.md` sets up a project folder on a new machine.
4. `SMOKE-TEST.md` is the first-run plan, with a test script written to trigger
   every scene type.
