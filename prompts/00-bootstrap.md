# Bootstrap prompt

Paste this into Claude (Claude Code, or a desktop chat with a folder connected)
on any machine. It installs the skill, sets up the project folders and leaves
you ready to drop footage in.

---

```
Set up a video editing project using the video-edit skill.

1. Install the skill if it isn't already present:
   git clone https://github.com/USERNAME/video-edit-skill.git
   Copy skills/video-edit into ~/.claude/skills/ (Windows: %USERPROFILE%\.claude\skills\)

2. Run skills/video-edit/scripts/setup_check.py and install anything it reports
   as missing. On Windows use the standalone Faster-Whisper executable it names
   — do not install WSL.

3. Ask me three things, and wait for my answers:
   - Platform and aspect: vertical 9:16, landscape 16:9, or square 1:1?
   - Roughly how long should the finished video be?
   - Which brand: infylearn, board-infinity, or something else?

4. Create a project folder named after the video, with this tree:

   <project>/
     project.json          my answers from step 3
     .env                  FREEPIK_API_KEY=...   (never commit this)
     01_input/             raw footage, screen recordings, B-roll
     02_script/            script, transcript, cut list, edit plan, cue sheet
     03_assets/
       brand/              logo files
       generated/          Freepik output, cached
     04_output/
       preview/            540p review renders
       thumbnail/          cover, candidate frames, crop checks
                           masters land in 04_output/

5. Copy the Remotion templates and my brand file into a Remotion project:
   npx create-video@latest   (blank TypeScript template)
   npx remotion add @remotion/media @remotion/google-fonts @remotion/captions
   cp -r skills/video-edit/templates/remotion/* <remotion>/src/
   cp style/brands/<brand>.json <remotion>/src/brand.json
   Set FORMAT in src/theme.ts to the format I chose.

6. Create .env from .env.example and ask me to paste my Freepik API key into
   it. Do not print the key back to me and do not put it in any file that git
   tracks — .env is gitignored and must stay that way. Every new machine needs
   its own .env; the key is never committed.

7. Tell me the absolute path of the project folder and ask me to connect it,
   then stop and wait. Do not start editing.

Follow skills/video-edit/SKILL.md from Step 3 once I've put footage in 01_input/
and connected the folder. Two hard rules: generate the planning document and stop
for me to fill it in before you build anything, and don't call the video done
until Step 11 has produced the cover.
```

---

## What to change per machine

- `USERNAME` — your GitHub account.
- Nothing else. The folder tree, the format gate and the planning stop are
  identical everywhere, which is what makes the output reproducible.

## Why the folders are numbered

So they sort in the order the pipeline uses them, and so a glance at the folder
tells you how far along an edit is. An empty `02_script/edit-plan.md` means the
edit hasn't been planned yet, whoever is looking.
