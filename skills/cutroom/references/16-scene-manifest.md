# The scene manifest

The plan is the source of truth. The manifest is the plan in a form a machine
can check the finished edit against, so that a beat cannot quietly go missing.

Written to `02_script/manifest.json` after the plan comes back filled in, and
before any scene is built.

## Shape

```json
{
  "format": "vertical",
  "profile": "educational-hybrid",
  "brand": "infylearn",
  "fps": 30,
  "scenes": [
    {
      "id": "hook",
      "start": 0,
      "end": 4.2,
      "dialogue": "Quick test. You have one assignment due today.",
      "purpose": "Make the viewer pick a card before being told the answer",
      "medium": "a-roll",
      "assets": ["01_input/presenter.mp4"],
      "captions": [{ "at": 0.3, "text": "Quick test", "accent": "test" }],
      "motion": "Hold. Eyes on the upper third. No camera move until 2.5s",
      "outcome": "Viewer has chosen a card and is waiting to be told"
    }
  ]
}
```

Every field earns its place:

- `dialogue` — the exact words spoken over this scene, from the transcript. It
  is what the coverage check compares against.
- `purpose` — what this beat is *for*. If it cannot be written in one sentence,
  the beat has not been thought through.
- `medium` — `a-roll`, `b-roll`, `product`, `graphics` or `typography`. See
  `13-mediums.md`.
- `assets` — every file the scene needs. Missing ones are reported before the
  build, not discovered during it.
- `motion` — what moves and when, in plain words.
- `outcome` — what the viewer understands by the end.

## The coverage check

`python scripts/manifest.py --check` compares the manifest against the
transcript and the plan, and reports:

- **lines in the script with no scene covering them** — the failure that
  produced a 30-second cut from a 90-second script
- scenes with no assets listed but a medium that needs them
- assets named but not present on disk
- gaps and overlaps in the timeline
- total runtime against the target
- the medium mix against the profile's expectation

Run it before building and again before the master. A plan that does not cover
the script is not a plan.

## Naming what a deliverable is

Say exactly what has been produced, every time:

| Term | Means |
|---|---|
| **complete video** | every scene in the manifest, rendered and mastered |
| **scene** | one scene from the manifest, rendered alone |
| **supporting animation** | a graphic built to sit inside a larger edit |
| **test render** | a check on one component, not for viewing as content |

Never let one pass for another. A supporting animation presented as a finished
reel is the kind of mistake that wastes a reviewer's afternoon.

## Substituted footage

Where the real asset does not exist and something stands in, the manifest
records it:

```json
"assets": ["01_input/stand-in.mp4"],
"substitution": "Unrelated footage standing in for the presenter. Not this script's speaker."
```

**Footage of a person talking is never presented as them speaking the script's
words.** If a stand-in is used, it is silent, and both the manifest and the
hand-off say so plainly.
