# Sound

Only after picture lock. Any timing change invalidates everything here.

## Cue sheet

`scripts/cue_sheet.py` walks the built compositions and writes
`02_script/cue-sheet.md`: every on-screen event, its frame and timestamp, and
the sound it wants.

| Event | Sound |
|---|---|
| Caption phrase appears | nothing — captions are silent |
| UI pop / notification in | short soft click, 40–80ms |
| Counter running | subtle tick bed, fading as it settles |
| Listicle item reveal | one light tick per item, matching the 140ms stagger |
| Full-screen scene entry | a whoosh, 200–400ms, pitched low |
| Out-of-frame zoom | longer whoosh, 500ms, with a soft landing thud |
| Hard cut on a beat | nothing — the cut is the accent |

Restraint: if every event has a sound, the edit sounds like a slot machine.
Roughly half the events in the cue sheet should end up silent. Mark them so.

## Levels

- Voice sits at the front. Everything else ducks under it.
- SFX peak 12–18 dB below the voice.
- Music sits 18–24 dB below the voice, and ducks a further 3 dB under
  full-screen narration.
- Master: −14 LUFS integrated, true peak −1 dBTP.

## Music

Choose one track for the whole piece. Cut it to the edit rather than fading
arbitrarily: land a section change on the first full-screen animation if one
falls near a musical boundary. Never let music start before the first word in
short-form — the hook needs the voice alone.

## The honest caveat

Claude cannot hear the result. Always ask the user to listen to the preview
before mastering, and say plainly that the levels are built to spec rather than
verified by ear.
