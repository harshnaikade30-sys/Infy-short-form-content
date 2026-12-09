# The planning document

This is the step that separates a good edit from AI slop. The user decides what
each moment shows; Claude decides how to build it.

## Generating it

`scripts/make_plan.py` reads `02_script/transcript.json` and writes
`02_script/edit-plan.md`. One row per script beat — a beat is a sentence or a
clause that makes one point, not a fixed time slice.

Each row carries:

| Column | Filled by | Contains |
|---|---|---|
| `#` | script | beat number |
| `in` / `out` | script | timestamps from the transcript |
| `line` | script | the words spoken |
| `suggestions` | Claude | up to 4 scene options from the rulebook, with why |
| `intent` | **the user** | what they want this beat to show |
| `scene` | **the user** | which suggestion they picked, or their own |

## Writing good suggestions

Suggestions come from what the line *says*, matched against Key 3's table and
Key 5's families. A line with a number wants a counter. A line comparing two
things wants a before/after. A line naming a tool wants a notification pop. A
line that is the thesis of the video wants full-screen text.

Offer fewer than four when fewer genuinely fit. Four weak options is worse than
one strong one. Never suggest a graphic for a line that makes no claim — "and
so" deserves A-roll.

## Handing it over

Write the file, tell the user where it is, and say roughly how long it will
take them (15 minutes for a 60-second reel is realistic). Then **stop**. Do not
start gathering assets, do not pre-build scenes, do not offer to fill it in
unless asked.

## Reading it back

When it comes back:

1. Check every beat has a `scene`. Ask about blanks rather than inventing.
2. Check the density — if more than half the beats have a full-screen
   animation, say so; it will feel relentless.
3. Check runtime: each full-screen scene adds build time. Give an estimate
   before you start Step 7.
4. If the user wrote intent in plain language rather than picking a suggestion,
   translate it into a rulebook scene type and confirm your reading in one
   line before building.

## If the user won't plan

Offer to draft the `intent` and `scene` columns yourself and hand it back for
approval. That keeps the human decision point intact at a fraction of the
effort. Building straight from the transcript with no plan is the one path to
refuse.
