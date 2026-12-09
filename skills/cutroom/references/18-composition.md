# Composition

Every scene should look deliberately designed. The failure this page exists to
prevent is the one reviewers notice first: **the same composition, scene after
scene** — one big panel on a flat ground, at the same scale, for a whole video.

## Vary the frame

A short-form edit should move through several of these. Two in a row from the
same row below is a flag.

| Composition | Good for |
|---|---|
| **Wide establishing** | showing where you are, once |
| **Component close-up** | the one card, button or row that matters |
| **Split screen** | before/after, or product above with presenter below |
| **Full-screen typography** | the thesis line |
| **Layered** | a screen with a floating element in front of it |
| **Presenter with graphics beside** | explaining while showing |
| **Detail shot** | a single element, very large, filling the frame |
| **Before / after** | two states of the same thing, side by side |

A camera push on the same layout is **not** a new composition. Changing scale
alone still reads as a webpage being enlarged.

## The fundamentals, per scene

- **One focal point.** Name it before building. If two things compete, the
  scene has two jobs — split it.
- **Alignment.** Elements share edges or centres. Nothing sits at an arbitrary
  offset.
- **Spacing.** Use a consistent scale. Uneven gaps read as unfinished more
  than any other single thing.
- **Hierarchy.** Size, weight and colour should rank the elements in the order
  you want them read. Everything the same size is a list, not a design.
- **Contrast.** Text at 4.5:1 against what is actually behind it at that
  moment, not against the ground colour in the abstract.
- **Negative space.** A crowded frame reads as cheap; an empty one reads as
  unfinished. Secondary text crowded against a panel edge is the usual fault —
  give it room or put it somewhere else.
- **Figure and ground.** The subject separates from its background by contrast,
  scale or blur. If you hunt for the subject, so will the viewer.
- **Phone readability.** Check every frame at 300px wide. If the type is not
  readable there, it is too small.

## Collisions

Check in the frames, not in the code:

- text over text — most often incoming text during a transition meeting
  outgoing text that has not left yet
- text over a busy part of the picture
- an element cropped by a camera move
- a caption colliding with a graphic that appears under it

`scripts/review.py` catches edge-clipping and unsafe-area violations. The rest
is caught by looking at `contact-cuts.png`, which samples four frames across
every cut for exactly this reason.

## Keeping it one piece

Varying the composition is not varying the style. Across every layout, the
brand tokens, the type pair, the accent colour and the texture set stay the
same (`15-design-fundamentals.md`). The consistency is what makes the variety
read as design rather than as inconsistency.
