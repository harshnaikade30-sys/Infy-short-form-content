# Remotion templates

Copy this folder into the Remotion project's `src/` and copy the chosen brand
file to `src/brand.json`:

```
cp -r skills/video-edit/templates/remotion/* my-reels/src/
cp style/brands/infylearn.json my-reels/src/brand.json
```

Then set `FORMAT` in `theme.ts` to the format agreed in Step 0, point
`aRollSrc` at the rough cut, and build one `<Sequence>` per beat of the filled
`edit-plan.md`.

## What is here

| File | Key | What it does |
|---|---|---|
| `theme.ts` | — | Brand tokens, format specs, shared easing. The only place values live. |
| `PopIn.tsx` | — | The single entrance animation. Everything uses it. |
| `Captions.tsx` | 1 | Lower-third captions over a gradient scrim |
| `Listicle.tsx` | 2 | Rhombus chapter intro and single-chapter recall |
| `UIPop.tsx` | 3 | Notification pop, before/after, list pop |
| `Counter.tsx` | 3 | Circular counter that animates to its value |
| `PatternBreak.tsx` | 3 | Subject tracking + desaturation for the line that undercuts |
| `FullScreen.tsx` | 5 | Full-screen text, single-element scene, out-of-frame zoom |
| `SafeArea.tsx` | — | Dev overlay for margins and caption baseline |
| `Root.tsx` | — | Composition registration and the scene scaffold |

Key 4 (the hook) is not a component — it is a composition of a reframed A-roll,
one large text element and one supporting graphic from the others.

`Captions` takes **rows**, not a flat word list. That is deliberate: captions
are assembled accent-words-first with body words fitted into the gaps around
them, and varying `align`, `scale` and `offset` per row is how you produce that
irregularity. Passing a flat `tokens` array still works and renders one centred
row — which is the exact look the style exists to avoid, so use it only as a
stopgap.

## Rules that live in code

- One entrance animation (`PopIn`), one easing curve. Do not write bespoke
  entrances per scene.
- No drop shadows, glows or bounce. See `references/03-lookbook.md`.
- Everything meaningful inside `safeBox()`.
- Colours only from `brand`. If you are typing a hex value, stop.

## Fonts

`brand.type.families` names the faces: `body` (Poppins) for everything ordinary,
`accent` (EB Garamond, italic) for highlighted caption words.

Load both with `@remotion/google-fonts` in `Root.tsx` before registering
compositions — otherwise the first frames render in a fallback face:

```ts
import { loadFont as loadPoppins } from "@remotion/google-fonts/Poppins";
import { loadFont as loadGaramond } from "@remotion/google-fonts/EBGaramond";
loadPoppins();
loadGaramond();
```

`families.accentPreferred` records the face the brand owner wants; `accent` is
what renders. See `references/04-brands.md` for why they can differ.
