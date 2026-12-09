# Reference reels

Drop reels here — 8–15 is the useful range. `.mp4` and `.mov` are committed
from this folder specifically (they're ignored everywhere else in the repo).

Keep each under 50MB; GitHub warns above that and rejects above 100MB. A
30-second reel is normally 5–15MB, so this is rarely a problem — if one is
bigger, compress it rather than reaching for LFS.

Name them so you can tell them apart later: `creator-topic.mp4` beats
`video_final_2.mp4`.

What matters more than the reels themselves is what gets derived from them —
the breakdowns in `style/animations/` and the mechanisms in
`style/thumbnails/references/`. Those are what make the style portable. Run
`prompts/01-train-from-references.md` once the reels are in.
