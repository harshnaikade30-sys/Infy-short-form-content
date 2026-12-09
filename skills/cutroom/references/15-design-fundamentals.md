# The three fundamentals

Underneath the scene types there are three decisions that repeat in every
frame. Get them right and the edit looks like one piece; get them wrong and no
amount of animation saves it.

## 1. Type: two faces, chosen for the audience

One **regular** face — a clean sans, used for ordinary words.
One **special** face — a serif, or a heavier/wider sans — used only for the
emphasised word in a line, and for full-screen typography.

Pick the pair for the market the speaker is in, not for the editor's taste. A
finance podcast and a campus LMS want different serifs. Two faces is the
budget; a third only for figures in columns.

With a brand in play, these come from the brand file and are not a decision.

## 2. Colour: one accent, four derivations

This is the part that makes a style feel designed rather than assembled, and
it is the most commonly skipped.

**Where the content is branded**, the accent is the brand's and the rest comes
from the brand file. Done.

**Where it is not** — a client's podcast, a reel cut from someone else's
footage — derive it from the footage itself:

1. Look at the A-roll and find the colour that genuinely stands out: a shirt,
   a lamp, a wall, a product in frame.
2. Take **one** such colour as the accent.
3. From it derive four working values:
   - a **bright vibrant** version, for emphasis on dark grounds
   - a **deep vibrant** version, for emphasis on light grounds
   - a **near-white** dull version, for light grounds and text on dark
   - a **near-black** dull version, for dark grounds and text on light
4. Use those five values, and nothing else, in every scene.

`scripts/extract_palette.py` does steps 1–3 against the footage and prints the
hex values plus their contrast ratios.

The consistency is the point. A second accent, borrowed from a different
scene's footage, breaks the spell faster than a bad animation does.

## 3. Texture: three, applied lightly

Flat colour reads as cheap at this size. Three textures, used consistently:

- a **rough cloth** grain, for large flat grounds
- a **halftone dot**, for shapes and fills that need weight
- a **light paper** fibre, for cards and panels

Keep them low-contrast — they should be felt, not seen. A texture strong enough
to notice competes with the type. All three come from CSS/SVG patterns, not
image assets, so they cost nothing to render and scale cleanly.

## Checking it

Before building, produce a **fundamentals sheet**: the two faces at the sizes
they will be used, the five colours as swatches with their contrast ratios, and
the three textures on a sample card. Look at it. It takes a minute and catches
the mistakes that would otherwise appear in thirty scenes.
