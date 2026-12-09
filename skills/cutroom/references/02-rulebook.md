# Rulebook — the five keys

These are the scene types available for the **graphics** medium. Decide the
medium first (`13-mediums.md`); come here once a beat has earned a graphic.

They are a vocabulary, not a checklist. There is no required ratio between
them, and a beat that reads fine as A-roll does not get a graphic because the
edit has not had one lately. Pick a key because the line needs that specific
thing.

Values written as `brand.x.y` resolve from `style/brands/<brand>.json`. Never
hardcode a color or a typeface here.

---

## Key 1 — Captions

The spoken word, always on screen.

**Placement.** Split the frame into horizontal thirds. Captions sit in the
lower third, never crossing into the middle third where the speaker's face is.
In 9:16 the caption block's baseline sits at 76% of frame height. In 16:9, 82%.
In 1:1, 79%.

**Backing.** Darken and blur the lower third behind the caption so text stays
legible over any footage: a gradient from transparent at the top of the lower
third to 55% black at the bottom, plus a 12px backdrop blur. The gradient must
be a gradient — a hard-edged box reads as cheap.

**Type.** Two faces working together:
- *Body* — `brand.type.families.body` (Poppins), weight 600, for ordinary words.
- *Accent* — `brand.type.families.accent`, italic, for the one or two
  emphasised words in each line, tinted `brand.color.primary`.

The pairing is a geometric sans against a humanist italic serif. The contrast
between the two is what makes the line read as designed rather than captioned —
so never set an accent word in the body face at a heavier weight and call it
emphasis. Use the accent face or don't emphasise.

Do not introduce a third face. If a word needs more weight than the accent face
gives it, the problem is the line, not the typography.

**Two caption modes.** `standard` is the default: cleanly composed lines,
phrase-grouped, with the emphasised word in the accent face and colour. It
suits educational and product content, and most captions in most edits should
be this.

`assembled` is the irregular mode below. It is striking and it is slower to
read, so it is for selected scenes — a hook, a thesis line — not for every
caption in a video. The profile sets the default; the plan can override it per
scene.

**Assembled mode — this is an algorithm, not a preference.** Captions are
not set as a centred block of text. They are *assembled*, in this order:

1. Pick the one or two words in the line that carry its meaning.
2. Place those first, in the accent face, wherever they sit best in the
   caption box — they are the anchor.
3. Look at the gaps left around them.
4. Fit the rest of the sentence into those gaps, in the body face.

The result is deliberately irregular: body words sit above, below and beside
the accent words rather than flowing in neat centred lines. In this mode, a
centred two-line block with one word coloured in is the wrong thing, even
though it contains the same words.

In `standard` mode a centred, well-set block is exactly right. The failure
there is different: type too small, lines too long, or no emphasis at all.

Never more than two accent words per line; one is usually right.

**Line length.** Maximum 5 words per line, maximum 2 lines on screen. If a
sentence exceeds that, split it across caption cards rather than shrinking the
type.

**Animation.** Pop-up blur fade. The text scales from `brand.motion.popIn.scaleFrom`
to 1, opacity 0 to 1, and blur from 8px to 0, over `brand.motion.popIn.durationMs`.
Words appear grouped by phrase, not one word at a time — per-word popping
reads as a template.

---

## Key 2 — On-screen UI listicles

For chapter-based videos. Shows the viewer the shape of what is coming.

**When.** Introduce all chapters once, early — immediately after the hook, on
the line that names how many parts there are. Three is the usual count and the
one the layout is designed around; more than four stops reading as a set.
Then recall a single chapter each time the video reaches it.

**Design.** A rhombus (square rotated 45°) with a subtle vertical gradient from
`brand.color.blueRamp[5]` to `brand.color.primary`, a 1.5px stroke in
`brand.color.blueRamp[3]`, and the chapter number centred inside, upright — the
number does not rotate with the rhombus. Chapter rhombi are 120px on the
diagonal in 9:16.

**Introduction.** Each rhombus pops in on its own, staggered 120ms apart, using
`brand.motion.popIn`.

**Recall.** When the video arrives at a chapter, the single rhombus returns at
the same size with the chapter title set beside it in `brand.type.families.display`
weight 700, sliding in from the left by `brand.motion.slide.distancePx`.

---

## Key 3 — UI pops and counters

Small supporting graphics that illustrate a specific claim. Pick the variant
that matches what is being *said* — never decorate a line that makes no claim.

| Variant | Use when the script | Design |
|---|---|---|
| Before / after | compares two things | Two cards, left and right, linked by a single thin arrow in `brand.color.text.tertiary`. Equal card widths. No third element. |
| Notification pop | names a product, tool or event | A card with a blurred translucent background, the product's logo at the left, title and one line of body text. Slides down from the top edge, rests, slides back. |
| Circular counter | mentions a number, a duration or a proportion | A ring: track in `brand.color.neutralRamp[4]`, fill in `brand.color.primary`, number counting up in the middle. The number must animate to its value, not cut to it. |
| List pop | enumerates several things | A blurred rounded square (`brand.shape.radius`) with items revealed in sequence, 140ms apart, each with a small leading icon. Maximum 5 items. |

All four use `brand.motion.popIn` in and `brand.motion.popOut` out. None of them
should stay on screen longer than the line that motivated them, plus 400ms.

### The pattern break

A fifth device, different in kind from the four above: instead of adding a
graphic, it changes the treatment of the A-roll itself. Use it on the line that
undercuts or complicates what came before — "the problem is…", "but here's what
nobody tells you", a sudden admission.

Three things happen together:

- **Track the subject**, holding the tip of the nose at frame centre, so the
  speaker is locked still while the background moves.
- **Desaturate** the image.
- **Add reverb** to the voice.

No graphic at all. The absence is the point — after a run of animated scenes,
the picture going quiet and grey lands harder than anything you could add.

Use it once, twice at most, in a short-form piece. It stops working the moment
it becomes a pattern of its own.

---

## Key 4 — The hook

The first three to five seconds. Three pieces, always all three.

1. **Speaker.** Reframe so the speaker's eyes sit on the upper-third line. This
   usually means scaling up and pushing the subject down slightly. A speaker
   centred in frame reads as amateur.
2. **Text.** Read the opening line and ask what in it makes someone keep
   watching. Set that, and only that, large on screen. It is not a caption — it
   is bigger, higher, and may break the lower-third rule.
3. **Visual.** Add one thing that supports the text. A counter if the hook
   promises a timeframe, a notification if it promises money or a result, a
   before/after if it promises a transformation. One visual, not three.

If a hook cannot be built from all three pieces, the script's opening is weak —
say so to the user rather than papering over it with motion.

---

## Key 5 — Full-screen animations

Half the edit by screen time, and the part that carries the most meaning. The
A-roll goes away entirely. Four families:

- **Listicle walk** — a timeline with chapter cards and labels sliding past, to
  move the viewer from one point to the next.
- **Single-element scene** — one screen recording, product shot or image filling
  the frame, with a short label. Use for anything the viewer needs to actually
  look at.
- **Full-screen text** — background and type in high contrast (either
  `brand.color.primary` on white or white on `brand.color.neutralRamp[11]`),
  one idea only. Use for the line you most want remembered.
- **Out-of-frame zoom** — pull back from the A-roll to reveal the speaker
  sitting inside a larger canvas holding other elements, then push into one.
  Use to introduce examples. Expensive; at most twice per video.
- **Pan across the canvas** — the continuation of the zoom-out rather than a
  separate move. Once pulled back, the camera travels sideways across a row of
  material: slide through weak examples, keep panning to arrive at the strong
  one. The journey is the argument, so the order of what you pass matters as
  much as the destination.

**Rule of restraint.** No two full-screen animations back to back without at
least two seconds of A-roll between them. The A-roll is what makes the
full-screen moments land.

---

## Global rules

- **Rhythm.** Something meaningful changes every 2-5 seconds - a cut, a
  graphic, a text reveal, an interaction, a camera move. A product interaction
  or a line that needs thinking about earns a longer hold. Motion marks
  meaning; nothing moves for its own sake.
- **Vary the frame.** Two scenes in a row with the same composition is the most
  common failure in a finished edit. Change the scale, the layout or the
  medium. See `18-composition.md`.
- **Safe area.** Nothing meaningful inside the platform's unsafe margins. See
  `05-formats.md`.
- **Color discipline.** One accent color per scene. `brand.color.primary`
  carries emphasis; success/warning/error appear only when the content is
  genuinely about a good or bad outcome.
- **Easing.** Everything that enters uses the same ease-out curve. Nothing
  linear, nothing bouncy. Bounce reads as a toy.
- **Text on footage.** Always backed — gradient, blur, or a card. Never raw
  white text on raw footage.
