#!/usr/bin/env python3
"""
Set up the video-edit skill: Remotion project, templates, brand tokens, skill
install, credentials. Cross-platform - Windows, macOS, Linux.

    python setup.py                    # everything, default brand
    python setup.py --brand board-infinity
    python setup.py --project ./reels
    python setup.py --skip-npm         # file setup only, no package install
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
SKILL_SRC = REPO / "skills" / "video-edit"
IS_WIN = platform.system() == "Windows"

NPM_DEPS = ["remotion", "@remotion/cli", "@remotion/media",
            "@remotion/google-fonts", "@remotion/captions", "react", "react-dom"]
NPM_DEV = ["typescript", "@types/react", "@types/react-dom"]

INDEX_TS = """import { registerRoot } from "remotion";
import { RemotionRoot } from "./Root";

registerRoot(RemotionRoot);
"""

REMOTION_CONFIG = """import { Config } from "@remotion/cli/config";

Config.setVideoImageFormat("jpeg");
Config.setOverwriteOutput(true);
"""

TSCONFIG = {
    "compilerOptions": {
        "target": "ES2020", "module": "ESNext", "moduleResolution": "bundler",
        "jsx": "react-jsx", "strict": True, "esModuleInterop": True,
        "skipLibCheck": True, "resolveJsonModule": True, "noEmit": True,
    },
    "include": ["src"],
}


def step(message: str) -> None:
    print(f"\n=== {message} ===")


def tool(name: str) -> str | None:
    """Resolve a command, accounting for .cmd shims on Windows."""
    found = shutil.which(name)
    if found:
        return found
    if IS_WIN:
        for suffix in (".cmd", ".exe", ".bat"):
            found = shutil.which(name + suffix)
            if found:
                return found
    return None


def run(cmd: list[str], cwd: Path | None = None) -> None:
    print("  $ " + " ".join(Path(cmd[0]).name if i == 0 else c
                            for i, c in enumerate(cmd)))
    result = subprocess.run(cmd, cwd=str(cwd) if cwd else None)
    if result.returncode != 0:
        sys.exit(f"\nerror: command failed with exit code {result.returncode}")


def setup_remotion(project: Path, brand: str, skip_npm: bool) -> None:
    step("Remotion project")
    project.mkdir(parents=True, exist_ok=True)
    src = project / "src"
    src.mkdir(exist_ok=True)

    npm = tool("npm")
    if skip_npm:
        print("  skipping package install (--skip-npm)")
    elif not npm:
        print("  npm not found - install Node.js, then re-run. Skipping packages.")
    else:
        if not (project / "package.json").exists():
            run([npm, "init", "-y"], cwd=project)
        print("  installing Remotion (this takes a few minutes) ...")
        run([npm, "install", "--save-exact", *NPM_DEPS], cwd=project)
        run([npm, "install", "--save-dev", *NPM_DEV], cwd=project)

    for item in (SKILL_SRC / "templates" / "remotion").iterdir():
        target = src / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copy2(item, target)
    print(f"  templates -> {src}")

    brand_file = REPO / "style" / "brands" / f"{brand}.json"
    if not brand_file.exists():
        available = ", ".join(p.stem for p in (REPO / "style" / "brands").glob("*.json"))
        sys.exit(f"error: no brand '{brand}'. Available: {available}")
    shutil.copy2(brand_file, src / "brand.json")
    print(f"  {brand} tokens -> {src / 'brand.json'}")

    for name, content in (("index.ts", INDEX_TS),):
        path = src / name
        if not path.exists():
            path.write_text(content, encoding="utf-8")
            print(f"  wrote {path.name}")
    if not (project / "remotion.config.ts").exists():
        (project / "remotion.config.ts").write_text(REMOTION_CONFIG, encoding="utf-8")
        print("  wrote remotion.config.ts")
    if not (project / "tsconfig.json").exists():
        (project / "tsconfig.json").write_text(
            json.dumps(TSCONFIG, indent=2) + "\n", encoding="utf-8")
        print("  wrote tsconfig.json")


def install_skill() -> None:
    step("Skill")
    dest = Path.home() / ".claude" / "skills" / "video-edit"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(SKILL_SRC, dest,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print(f"  installed -> {dest}")


def whisper_note(project: Path) -> str | None:
    step("Faster-Whisper")
    existing = tool("faster-whisper-xxl") or tool("faster-whisper") or tool("whisper")
    if existing:
        print(f"  found: {existing}")
        return existing
    if IS_WIN:
        target = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "video-edit" / "whisper"
        target.mkdir(parents=True, exist_ok=True)
        print("  Not installed. Download the standalone Windows build from:")
        print("    https://github.com/Purfview/whisper-standalone-win/releases")
        print(f"  and extract faster-whisper-xxl.exe to:\n    {target}")
        print("\n  Not scripted on purpose: release asset names change, and silently")
        print("  fetching the wrong one is worse than one manual step.")
        print("  No Python, no compiler, no WSL needed.")
        return str(target / "faster-whisper-xxl.exe")
    print("  Not installed. Run: pip install faster-whisper")
    return None


def write_env(project: Path, whisper: str | None) -> None:
    step("Credentials")
    env_file = project / ".env"
    if env_file.exists():
        print(f"  {env_file} already exists - leaving it alone")
        return
    print("  Freepik API key (input hidden; stored only in this project's .env,")
    print("  which is gitignored and never committed). Press Enter to skip.")
    try:
        key = getpass.getpass("  key: ").strip()
    except (EOFError, KeyboardInterrupt):
        key = ""
    lines = [f"FREEPIK_API_KEY={key}"]
    if whisper:
        lines.append(f"WHISPER_BIN={whisper}")
    env_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"  wrote {env_file}" + ("" if key else "  (key left blank - add it later)"))


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--brand", default="infylearn")
    parser.add_argument("--project", default="./reels")
    parser.add_argument("--skip-npm", action="store_true")
    parser.add_argument("--skip-skill", action="store_true")
    args = parser.parse_args()

    project = Path(args.project).expanduser().resolve()
    print(f"video-edit setup on {platform.system()}")
    print(f"  repo:    {REPO}")
    print(f"  project: {project}")

    step("Toolchain")
    missing = [name for name in ("ffmpeg", "ffprobe", "node", "npm")
               if not tool(name)]
    for name in ("ffmpeg", "ffprobe", "node", "npm", "yt-dlp", "git"):
        print(f"  {'[ok]     ' if tool(name) else '[MISSING]'} {name}")
    if missing:
        print(f"\n  Missing: {', '.join(missing)}")
        print("  Install them, open a NEW terminal so PATH refreshes, then re-run.")

    whisper = whisper_note(project)
    setup_remotion(project, args.brand, args.skip_npm)
    if not args.skip_skill:
        install_skill()
    write_env(project, whisper)

    step("Verifying")
    subprocess.run([sys.executable, str(SKILL_SRC / "scripts" / "setup_check.py")])

    print("\nNext: create a project folder with 01_input/, put footage in it,")
    print("connect that folder to Claude, and ask it to edit with the video-edit skill.")
    print("The bootstrap prompt in prompts/00-bootstrap.md does the folder setup.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
