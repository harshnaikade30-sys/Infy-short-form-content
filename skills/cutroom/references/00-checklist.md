# Checklist — what must be installed

Run `python scripts/setup_check.py` instead of reading this. It checks
everything below and prints the exact command for anything missing.

| Tool | Why | Windows | macOS | Linux |
|---|---|---|---|---|
| ffmpeg + ffprobe | cuts, concat, color match, encode | `winget install Gyan.FFmpeg` | `brew install ffmpeg` | `apt install ffmpeg` |
| Node.js 20.19+ / 22.13+ / 24+ | runs Remotion | `winget install OpenJS.NodeJS.LTS` | `brew install node` | nodesource |
| Remotion 4.0.x | the renderer | `npx create-video@latest` | same | same |
| Faster-Whisper | word-level transcript | `pip install faster-whisper` | `pip install faster-whisper` | `pip install faster-whisper` |
| yt-dlp | pulling reference reels | `winget install yt-dlp` | `brew install yt-dlp` | `pip install yt-dlp` |
| Python 3.10–3.12 | the helper scripts | `winget install Python.Python.3.12` | `brew install python@3.12` | preinstalled |

## Windows: no WSL needed

This skill deliberately avoids Whisper.cpp, which needs `make` and a C
compiler and is the usual reason these pipelines demand WSL. Use the
standalone Faster-Whisper build from `Purfview/whisper-standalone-win`
instead — a single executable, no Python, no compiler. Put
`faster-whisper-xxl.exe` on PATH or set `WHISPER_BIN` in `.env`.

Everything else in this skill — ffmpeg, Node, Remotion, Python — runs natively
on Windows. Do not tell the user to install WSL.

## Not required

- **Premiere Pro, After Effects, Final Cut.** The whole edit is rendered by
  Remotion. There is no NLE in this pipeline.
- **A GPU.** Helpful for transcription speed, irrelevant to correctness.
- **Rotoscoping.** Optional. Skipped unless the user supplies mattes.

## Credentials

`FREEPIK_API_KEY` in `.env` at the project root, only if the edit needs
generated assets. `.env` is gitignored and must stay that way.

## Disk

Allow 10–20× the size of the raw footage for intermediates and renders.
