# Smoke test

Run this once, on a throwaway clip, before trusting the pipeline with real
work. It takes about 45 minutes and exercises every stage.

## 0. Prerequisites

```powershell
cd C:\Users\harsh\Infy-short-form-content
git pull
python skills\video-edit\scripts\setup_check.py reels
```

Everything must say `[ok]`. In particular **whisper** — nothing transcribes
without it, and transcription is step 3 of every edit.

## 1. Record the test clip

Phone, vertical, ~30 seconds, in reasonable light. Read the script below.

It is written to trigger every scene type, so the planner has something to
suggest for each. Deliberately includes two silences, one fluff word and one
retake, so the rough cut has something to find.

> Most college placement cells are still running on spreadsheets.
>
> *(pause 2 seconds)*
>
> The problem is, um, nobody actually knows how bad it is until results day.
>
> We looked at thirty institutions last year. Thirty institutions. And the
> average time to shortlist a single batch was eleven days.
>
> *(pause 2 seconds)*
>
> Eleven days with a spreadsheet. Four hours with Infy Recruit.
>
> There are three things that change when you stop doing this by hand.
>
> First, the shortlist builds itself. Second, students get told the same day.
> Third, nobody rebuilds the same filter twice.
>
> That is the whole point. The work does not get faster. It stops being work.

What each part should trigger:

| Line | Expected suggestion |
|---|---|
| Opening | Hook (Key 4) |
| "The problem is..." | Pattern break (Key 3) |
| "thirty institutions", "eleven days" | Circular counter (Key 3) |
| "Eleven days ... Four hours" | Before / after (Key 3) |
| "three things that change" | Listicle (Key 2) |
| "First / Second / Third" | List pop or chapter recall |
| "That is the whole point" | Full-screen text (Key 5) |

**Say "Infy Recruit" twice** — once badly, once well. The retake detector
should catch it.

## 2. Create the project

```powershell
python skills\video-edit\scripts\new_project.py "smoke test" --format vertical --duration 30
```

Copy the clip into `smoke-test\01_input\`, and your Freepik key into
`smoke-test\.env`.

## 3. Run it

Connect `smoke-test` to Claude, then:

> Edit this with the video-edit skill.

## What to check at each stage

| Stage | Passes if |
|---|---|
| **Step 0** | It asks format, duration and brand before touching anything. It must not assume vertical. |
| **Step 3** | `02_script/transcript.json` has word-level timings and the words are right. Indian English place and product names are where accuracy usually slips. |
| **Step 4** | The cut list finds both pauses, the "um", and the "Infy Recruit" retake — and it **stops for your approval** rather than cutting. |
| **Step 5** | `edit-plan.md` exists, has ~10 beats, and the suggestions roughly match the table above. Then it **stops** and waits. This is the one that matters most. |
| **Step 7** | Scenes match what you wrote in the plan. Nothing invented. |
| **Step 8** | A 540p preview you can actually watch. Captions irregular, not a centred block. Type is Poppins with italic Garamond accents. |
| **Step 9** | Cue sheet exists and roughly half the events are marked SILENT. |
| **Step 10** | A master that plays on your phone, with captions inside the safe area. |
| **Step 11** | A cover, plus crop renders. Check `grid-1x1.png` — the headline must survive it. |

## Things that would not surprise me

These are the untested seams. If one breaks, it is a bug, not your fault:

- **Fonts** rendering as fallbacks if `@remotion/google-fonts` resolves Poppins
  or EB Garamond differently than expected.
- **Long paths.** Windows has a 260-character limit by default and Remotion
  nests deeply. Keep the project near the drive root if you hit it.
- **Frame rate.** Phone footage at 60fps or variable frame rate getting
  concatenated against 30fps assumptions.
- **Retake detection** being too eager or too shy. The threshold is a guess
  until it sees real speech.
- **The Remotion build.** The components parse, but they have never been
  rendered — this is their first run.

Report whatever breaks with the error text and I will fix it.

## What "passing" means

Not "the video is good". The first smoke-test edit will be mediocre, because
the plan will be rushed and the style has no references behind it yet.

Passing means every stage ran, stopped where it should have stopped, and
produced a file you can open. Quality comes after, from references and from
the planning document.
