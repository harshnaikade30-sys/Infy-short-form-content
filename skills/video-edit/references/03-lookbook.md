# Lookbook — what the style looks like

The rulebook says what to build. This says what it should feel like, and is
what you consult when a judgement call is not covered by a rule.

## In one line

Clean, premium, simple. A product-design sensibility applied to video: strong
hierarchy, generous space, one idea per scene, restrained color.

## The feel

- **Calm, not frantic.** The pace comes from cuts and meaning, not from things
  flying around. If a scene feels busy, remove an element rather than speed it up.
- **Designed, not decorated.** Every graphic answers a question the viewer has
  at that moment. Nothing exists because the screen looked empty.
- **Flat with depth.** Surfaces are flat and solid; depth comes from blur,
  subtle gradients and layering — not from drop shadows, bevels or glows.
- **Confident type.** Large, few words, high contrast. If text needs to be
  small to fit, there are too many words.

## What the style definition covers

Three things, and the third is the one people skip:

- **Rulebook** — the measurable details: font sizes, spacing, layout, animation
  curves, movement speed.
- **Lookbook** — this file: shapes, colours, gradients, icon styles, and the
  assets actually used.
- **Animation reference** — one entry per animation, each with a still of the
  design, a keyframe sheet, and a written breakdown of how the motion works.
  See `style/animations/`.

## Materials

- Translucent cards with backdrop blur over footage
- Thin 1.5px strokes rather than heavy borders
- Soft vertical gradients within a single hue, never rainbow gradients
- Rounded corners at `brand.shape.radius`, consistently, everywhere
- Monochrome line icons, single weight, tinted to the accent or to tertiary text

## Not this

Drop shadows. Outer glows. Neon. Glassmorphism with visible highlights. Stock
3D renders. Confetti. Zoom-punch on every cut. Shake. Chromatic aberration.
Film grain. Letterboxing as decoration. More than one accent color in a scene.

## Using reference reels

When the user supplies reference reels in `style/inspiration/`, derive from
them only what the rulebook leaves open: pacing, how often graphics appear,
how literal the visuals are. Do not let a reference override a brand token —
if a reference reel uses a different blue, the brand file still wins.
