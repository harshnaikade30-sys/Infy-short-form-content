# Pitfalls

Read before the first build.

**Building before the plan is filled in.** The single most common failure. An
unplanned edit is a slideshow of stock animations. If the user says "just do
it", push back once: offer to fill in a draft plan yourself for them to edit,
which is still faster than rebuilding.

**Claiming the render looks good.** You cannot see it. Describe what you built,
not how it looks.

**Animating every line.** If every line has a graphic, nothing stands out. Aim
for roughly a third of lines carrying a graphic in short-form, less in
long-form.

**Per-word caption pops.** Reads as a template. Group by phrase.

**Drift from the brand file.** Resist "a slightly brighter blue would look
better here". The whole point of the brand layer is that it does not drift.

**Overlong assets.** A notification pop that outlives its line is dead screen
time. Tie every graphic's duration to the transcript timestamps.

**Generating assets speculatively.** Freepik calls cost money. Generate only
what a planned scene names, and check `03_assets/` for an existing file first.

**Re-rendering the whole timeline for a one-scene note.** Render the affected
composition only during review rounds; full render at master time.

**Audio before picture lock.** Every timing change invalidates the cue sheet.

**Long-form expectations.** A 7-minute edit is hours of work and a large chunk
of a usage window. Tell the user the realistic cost before starting, not at the
end.

**Committing `.env`.** Check `git status` before any commit the user asks for.

**Designing the cover around what the video shows.** Relevance does not earn a
click. Start from what the viewer should wonder and feel, or the cover will be
accurate and ignored.

**Forgetting the crop.** A vertical cover that looks right at 9:16 can lose its
headline entirely in the 1:1 profile grid. Always run `--check`.

**Calling a cover good.** You cannot see it. Verify the crops and the contrast;
leave the judgement to the user.
