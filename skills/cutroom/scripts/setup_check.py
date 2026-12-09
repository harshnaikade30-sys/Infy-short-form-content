#!/usr/bin/env python3
"""Verify every tool the pipeline needs. Exits non-zero if anything is missing."""
from __future__ import annotations

import importlib.util
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import env, have  # noqa: E402

OS = {"Windows": "win", "Darwin": "mac"}.get(platform.system(), "linux")

INSTALL = {
    "ffmpeg": {"win": "winget install Gyan.FFmpeg",
               "mac": "brew install ffmpeg",
               "linux": "sudo apt install -y ffmpeg"},
    "ffprobe": {"win": "winget install Gyan.FFmpeg",
                "mac": "brew install ffmpeg",
                "linux": "sudo apt install -y ffmpeg"},
    "node": {"win": "winget install OpenJS.NodeJS.LTS",
             "mac": "brew install node",
             "linux": "curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash - && sudo apt install -y nodejs"},
    "npx": {"win": "comes with Node.js", "mac": "comes with Node.js", "linux": "comes with Node.js"},
    "yt-dlp": {"win": "winget install yt-dlp.yt-dlp",
               "mac": "brew install yt-dlp",
               "linux": "pipx install yt-dlp"},
}

WHISPER_HINT = {
    "win": ("pip install faster-whisper\n"
            "    All dependencies ship as prebuilt wheels - no compiler, no WSL.\n"
            "    The model downloads automatically on first use (~1.5GB for medium).\n"
            "    If you would rather not use Python at all, grab the standalone build\n"
            "    from https://github.com/Purfview/whisper-standalone-win/releases\n"
            "    and set WHISPER_BIN in .env to the extracted .exe."),
    "mac": "pip install faster-whisper",
    "linux": "pip install faster-whisper",
}


def resolve(tool: str) -> str | None:
    """Full path to a command, accounting for .cmd/.exe shims on Windows."""
    found = shutil.which(tool)
    if found:
        return found
    if OS == "win":
        for suffix in (".cmd", ".exe", ".bat"):
            found = shutil.which(tool + suffix)
            if found:
                return found
    return None


def version_of(tool: str) -> str:
    exe = resolve(tool) or tool
    for flag in ("--version", "-version"):
        try:
            proc = subprocess.run([exe, flag], capture_output=True, text=True, timeout=20)
        except (OSError, subprocess.SubprocessError):
            continue
        text = (proc.stdout or proc.stderr or "").strip()
        if text:
            match = re.search(r"\d+\.\d+(\.\d+)?", text.splitlines()[0])
            return match.group(0) if match else text.splitlines()[0][:40]
    return "unknown"


def node_ok(ver: str) -> bool:
    try:
        major, minor = (int(p) for p in ver.split(".")[:2])
    except ValueError:
        return False
    return (major, minor) >= (20, 19) and major not in (21, 23)


def whisper_path() -> str | None:
    explicit = env("WHISPER_BIN")
    if explicit and Path(explicit).exists():
        return explicit
    for candidate in ("faster-whisper-xxl", "faster-whisper", "whisper-faster", "whisper"):
        if have(candidate):
            return candidate
    if importlib.util.find_spec("faster_whisper") is not None:
        return "python:faster_whisper"
    return None


def main() -> int:
    print(f"Checking the video-edit toolchain on {platform.system()} ({OS})\n")
    missing: list[str] = []

    for tool in ("ffmpeg", "ffprobe", "node", "npx", "yt-dlp"):
        if have(tool):
            ver = version_of(tool)
            note = ""
            if tool == "node" and not node_ok(ver):
                note = "  <-- needs ^20.19, ^22.13 or >=24"
                missing.append(tool)
            print(f"  [ok]      {tool:<10} {ver}{note}")
        else:
            print(f"  [MISSING] {tool}")
            missing.append(tool)

    binary = whisper_path()
    if binary:
        print(f"  [ok]      whisper    {binary}")
    else:
        print("  [MISSING] whisper")
        missing.append("whisper")

    repo = Path(__file__).resolve().parents[3]
    candidates = [Path(sys.argv[1])] if len(sys.argv) > 1 else []
    candidates += [Path.cwd(), Path.cwd() / "reels", repo / "reels", repo]
    found_at = next(
        (c for c in candidates if (c / "node_modules" / "remotion").exists()), None)
    if found_at:
        print(f"  [ok]      remotion   {found_at}")
    else:
        print("  [note]    remotion   not set up yet - run: python setup.py")

    if env("FREEPIK_API_KEY"):
        print("  [ok]      freepik    key present")
    else:
        print("  [note]    freepik    no FREEPIK_API_KEY (only needed for generated assets)")

    if not missing:
        print("\nAll required tools present. Ready to edit.")
        return 0

    print("\nInstall what's missing:\n")
    for tool in dict.fromkeys(missing):
        if tool == "whisper":
            print(f"  {tool}:\n    {WHISPER_HINT[OS]}")
        else:
            print(f"  {tool}:\n    {INSTALL.get(tool, {}).get(OS, 'see references/00-checklist.md')}")
    print("\nRe-run this check afterwards. Do not start an edit with a failing check.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
