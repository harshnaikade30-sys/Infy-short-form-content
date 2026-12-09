# The brand layer

Brand files live in `style/brands/<id>.json` and are the only place color,
type, radius and motion timing are defined. The rulebook references them as
`brand.x.y`; it never hardcodes a value.

## Choosing the brand

From the user's answer in Step 0. If they did not say and the content makes it
obvious (an InfyLearn product on screen, a Board Infinity script), propose the
obvious one and confirm. Never pick silently.

## Adding a brand

Copy an existing file, change `id` and `name`, fill every field. A brand file
with a `TODO` value is incomplete: refuse to build with it and name the missing
fields, rather than substituting a default. A wrong brand color is worse than
a stopped build.

## What the brand layer may and may not override

May: color, typeface, weights, radius, stroke width, motion durations and
easing, tone of on-screen copy, logo.

May not: the scene vocabulary, the safe areas, caption line limits, the
composition rules in the rulebook. Those are structural and shared.

## Type

`families.body` carries everything ordinary; `families.accent` is the italic
face for highlighted words. Never introduce a typeface that is not in the brand
file — this is the most common way a video drifts off-brand.

`families.accentPreferred` records the face the brand owner actually wants.
`families.accent` is what renders. They differ when the preferred face cannot be
installed everywhere — a proprietary system font, for instance, which would
render correctly on one machine and silently fall back on another. Reproducible
output beats an exact face: a render that looks different per machine defeats
the point of this repo. If you license the preferred face across all machines,
move it into `accent` and the templates pick it up.

Video type does not have to match product UI type. InfyLearn's interface uses
Lato and Inter; its video uses Poppins. That is deliberate, not drift — caption
type at 64px and UI type at 14px are different jobs.

## Keeping in sync

These files duplicate values that also live in the design system. When the
design system changes, update the brand file in the same pass. Note the date of
the last sync in the file's `note` field.
