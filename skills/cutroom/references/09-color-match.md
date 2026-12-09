# Color match — basic, not grading

The goal is that shots cut together without the viewer noticing a jump. It is
not a look.

## What to do

1. Pick the reference shot — usually the longest A-roll take, or the one with
   the best-lit face.
2. Measure each other shot against it: average luma, and the ratio of the blue
   to red channel means as a white-balance proxy. `scripts/color_match.py`
   does this.
3. Correct with ffmpeg `eq` (brightness, contrast, saturation) and
   `colorbalance`. Small moves only — if a shot needs more than ±0.15
   brightness or ±0.10 color balance to match, flag it to the user instead of
   forcing it.
4. Match phone footage to screen recordings by pulling the *screen recording*
   toward the footage, not the other way. Screen content is synthetic and
   tolerates adjustment; skin tone does not.

## What not to do

- No log or S-Log3 conversion. The user shoots on a phone. If someone does
  hand you log footage, ask for the exact profile rather than guessing a LUT.
- No creative grade, teal-and-orange, film emulation or bloom.
- No per-shot saturation boosts to "make it pop". Saturation changes skin.
- No auto-levels across a whole timeline — it pumps between scenes.

## Freepik-generated assets

Generated images and video arrive in wildly varying color. Treat them as
graphics, not footage: place them inside a card or full-screen scene where
they are visibly a graphic, and do not try to match them to skin tone.
