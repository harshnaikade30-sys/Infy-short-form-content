# Covers

Step 11, after the master. A video without a cover is not finished.

## The idea this is built on

**A cover is the hook, frozen.** Key 4 already defines how the first three
seconds work — speaker, text, visual — and the cover is that same structure
with the motion removed. Build it from the hook rather than treating it as a
separate design job, and the cover and the opening frames reinforce each other
instead of promising two different videos.

So the three pieces carry over:

1. **Subject.** The speaker, eyes on the upper-third line. Same reframing as
   the hook. If the video has no speaker, the subject is whatever the video is
   actually about — one thing, not a collage.
2. **Text.** Read the opening line and ask what in it makes someone keep
   watching. That, and only that. Not the title repeated.
3. **Visual.** One supporting element — a counter, a notification, a
   before/after fragment. The same vocabulary as Key 3. One, not three.

## Four principles

Adapted for short-form. They come from long-form thumbnail practice, where the
constraints are different, so what is kept here is the reasoning, not the
recipe.

### 1. Brief the feeling before the frame

Don't start from "what should I show". Start from two questions, and write both
answers down before any visual work:

- **What should the viewer wonder?**
- **What should they feel?**

Relevance alone doesn't earn a tap. A cover that accurately depicts the video
and makes nobody curious is a failed cover. Design backwards from the wonder
and the feeling, so every element has a job; anything serving neither comes off.

For InfyLearn and Board Infinity the curiosity lives in the specifics of the
problem — three weeks to grade an assessment, a placement cell running on
spreadsheets. Not manufactured shock, no open mouths, no red arrows. The brand
voice rules apply to the cover as much as to the video.

### 2. Survive the crop

Long-form has the TV problem: the bottom half of a thumbnail is hidden until
the viewer presses down. Short-form has a different one, and it bites harder.

A 9:16 cover is shown **cropped three ways**: full frame in the Reels player,
4:5 in the feed, 1:1 in the profile grid — all centre-cropped. So everything
carrying meaning lives inside the **centre square**. The top and bottom 23% are
decoration; a headline placed there vanishes from the grid entirely.

Then check it small. In a profile grid a cover is about 150px wide. If the text
isn't readable at that size it is too long, too light, or too small.

`scripts/make_thumbnail.py --check` renders every crop at once, including the
150px grid view, and the 50% test when the format is landscape.

### 3. Collect mechanisms, not images

Gather 10–15 references before designing — your own best-performing posts,
outliers from others, adjacent creators, things that caught your eye, and
off-platform work (posters, album covers, ads). Don't match the topic. You are
collecting *approaches*.

Then for each one, three questions:

- What does it make me wonder?
- What does it make me feel?
- **How does it do that?**

The third is the only part that transfers. "Feels premium" is not reusable;
"feels premium because the type is small and the negative space is huge" is.

Store them in `style/thumbnails/references/`, one file per reference.

### 4. Three fixes, every time

- **Remove clutter.** It doesn't matter what the room actually looked like.
  Anything not working for the cover is working against it.
- **Make the subject obvious.** It should be the first thing taken in —
  separate it by contrast, colour, or blurring what sits behind. If you have to
  hunt for the subject, so will the viewer.
- **Write the text three more times.** Five extra minutes of variants is the
  cheapest improvement available. On landscape, A/B test them — YouTube
  supports it. Instagram doesn't, so pick the strongest and move on.

## Specs

| Format | Size | Text | Notes |
|---|---|---|---|
| vertical | 1080 × 1920 | 2–4 words, centre square | Survives 4:5 and 1:1 crops |
| square | 1080 × 1080 | 2–4 words | Little cropping |
| landscape | 1280 × 720 | 3–6 words, top third | 50% test applies |

Type and colour come from the brand file. The accent face highlights one word,
same as captions. The cover is brand surface.

## Process

1. Write the brief: wonder, feel, and the hook's three pieces.
2. `python scripts/make_thumbnail.py --extract` for candidate hero frames.
   Show them to the user — the ranking is a sharpness heuristic, not taste.
3. Build as a Remotion still (`templates/remotion/Thumbnail.tsx`) so it is
   brand-locked and reproducible.
4. `python scripts/make_thumbnail.py --check` and read the crops.
5. Write 3–4 headline variants. Hand everything over together.

## Honest limits

Claude cannot look at a cover and know whether it is compelling. It can check
the crops, the contrast and the clutter. Which cover earns a tap is the user's
call, and then the data's.
