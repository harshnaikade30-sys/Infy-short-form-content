# Thumbnails and covers

Runs as Step 11, after the master. A video without a cover is not finished.

What this produces depends on the format chosen in Step 0 — the constraints are
genuinely different, and treating them the same is the usual mistake.

| Format | Artefact | Size | Real constraint |
|---|---|---|---|
| landscape | YouTube thumbnail | 1280 × 720 | The TV interface hides the bottom half |
| vertical | Reel / Short cover | 1080 × 1920 | Feed crops to 4:5, profile grid crops to 1:1 |
| square | Feed cover | 1080 × 1080 | Little cropping; text legible at ~150px wide |

---

## Rule 1 — Survive the crop

**Landscape: the 50% test.** YouTube's TV interface shows only the top portion
of a recommended video; the viewer has to press down on the remote to see the
rest. So cover the bottom half of the thumbnail and ask: is there still enough
to tell someone what this is about and make them press down? If not, move the
important elements up, or put text in the top third.

This matters in proportion to how much of the audience watches on a TV. Under
roughly 10% of views from TV and it is a nicety; above that it is the single
highest-impact fix.

**Vertical: the double crop.** A 9:16 cover is shown cropped to 4:5 in the feed
and 1:1 in the profile grid, both centred. So the cover has to work three ways.
Keep everything that carries meaning inside the centre square — the top and
bottom 23% of the frame are decoration only. Never put the headline there.

`scripts/make_thumbnail.py --check` renders the crops so you can see all three
at once rather than guessing.

---

## Rule 2 — Lead with the question, not the subject

Relevance alone does not earn a click. A thumbnail has to generate interest on
its own, because titles have been shrinking relative to thumbnails and viewers
read a title only as a deliberate second step.

So do not start from "what should I show". Start from two questions:

1. **What do I want the viewer to wonder?**
2. **What do I want them to feel?**

Then design backwards from those, so every element has a psychological job.
Write both answers into the thumbnail brief before any visual work. If an
element on the finished thumbnail serves neither, remove it.

Questions and emotions beat relevance. A thumbnail that accurately depicts the
video and makes nobody curious is a failed thumbnail.

**For InfyLearn and Board Infinity**, the honest curiosity lives in the
specifics of the problem — a timetable that doesn't fit, an assessment that
takes three weeks to grade, a placement cell drowning in spreadsheets. Not
manufactured shock, not open mouths and red arrows. The brand voice rules in
`style/brands/<brand>.json` apply to the cover as much as to the video.

---

## Rule 3 — Never start from scratch

Gather **10–15 references** before designing, from five sources:

1. **Internal outliers** — your own past videos that beat your average
2. **External outliers** — other people's videos that beat *their* average
3. **Model channels** — same format, different subject
4. **Bookmarks** — thumbnails that caught your eye while browsing
5. **Off-platform** — billboards, film posters, album covers, ads

Don't match the topic. You are collecting *approaches*.

Then for each reference, extract the mechanism — this is the step people skip:

- What question, if any, does this make me ask?
- What emotion, if any, does this make me feel?
- **How** does it do that?

The third question is the one that transfers. "It feels novel" is not reusable;
"it feels novel because it takes something normally 2D and makes it 3D" is.

Store these in `style/thumbnails/references/` as one short file per reference
with the image and its mechanism.

---

## Rule 4 — The three quick fixes

Apply to every cover before calling it done.

**Remove clutter.** It does not matter what the scene actually looked like.
Anything not actively working for you is working against you. Railings, extra
furniture, background text, stray UI — cut them.

**Make the main character obvious.** The subject should be the first thing
taken in. Separate it from everything around it: change its colour, raise its
contrast, blur what is behind it, add a small label. If you have to hunt for
the subject, so will the viewer.

**Vary the text.** Whatever text you put on, spend five more minutes writing
three or four alternatives. On landscape, A/B test them — YouTube supports it
and it is the cheapest performance gain available. Instagram does not offer
thumbnail tests, so on vertical and square, pick the strongest and move on.

---

## Text on covers

- Landscape: 3–6 words, top third if the 50% test needs it
- Vertical: 2–4 words, inside the centre square
- Never repeat the title verbatim — the cover adds a reason to click that the
  title does not already give
- Type and colour from the brand file. The cover is brand surface too.

---

## Process

1. Write the brief: wonder, feel, format, and the 10–15 references with mechanisms.
2. `python scripts/make_thumbnail.py --extract` pulls candidate hero frames from
   the master and ranks them by sharpness and face size. **These are candidates,
   not a choice** — show them to the user and let them pick.
3. Build the cover as a Remotion still (`templates/remotion/Thumbnail.tsx`) so it
   is brand-locked and reproducible, or composite the chosen frame with
   generated elements from Freepik.
4. `python scripts/make_thumbnail.py --check` renders every crop the platform
   applies, plus a 50%-covered version for landscape.
5. Produce the text variants. Hand everything to the user.

## Honest limits

- Claude cannot look at the result and judge whether it is compelling. It can
  check the crops, the contrast ratio and the clutter count. Which cover earns
  a click is the user's call, and then the data's.
- Ranking frames by sharpness is a heuristic, not taste. A technically sharp
  frame with a bad expression is still a bad cover.
