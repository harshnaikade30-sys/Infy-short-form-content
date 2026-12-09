#!/usr/bin/env python3
"""
Render a Remotion composition, using a browser that is already installed.

    python render.py Edit --out 04_output/preview/edit.mp4 --scale 0.5

Remotion normally downloads its own Chrome Headless Shell. Where that download
is blocked - a locked-down CI box, an egress allowlist - point it at an
existing browser instead with --browser, or set BROWSER_EXECUTABLE in .env.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, env, project_root  # noqa: E402

CANDIDATES = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "/usr/bin/google-chrome", "/usr/bin/chromium",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_browser(explicit: str | None) -> str | None:
    for cand in [explicit, env("BROWSER_EXECUTABLE"), *CANDIDATES]:
        if not cand:
            continue
        if Path(cand).exists():
            return cand
        found = shutil.which(cand)
        if found:
            return found
    return None


def find_project(root: Path, explicit: str | None) -> Path:
    for cand in ([Path(explicit)] if explicit else []) + [
        root / "reels", root, root.parent / "reels", Path.cwd(),
    ]:
        if (cand / "node_modules" / "remotion").exists():
            return cand
    die("No Remotion project found. Pass --project, or run setup.py.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("composition", nargs="?", default="Edit")
    parser.add_argument("--out", default=None)
    parser.add_argument("--project", default=None)
    parser.add_argument("--browser", default=None)
    parser.add_argument("--scale", type=float, default=1.0,
                        help="0.5 renders a 540p preview of a 1080 film")
    parser.add_argument("--props", default=None, help="path to a props JSON file")
    parser.add_argument("--frames", default=None, help="e.g. 0-120, for a spot check")
    parser.add_argument("--still", type=int, default=None, help="render one frame as PNG")
    parser.add_argument("--concurrency", type=int, default=None)
    args = parser.parse_args()

    root = project_root()
    project = find_project(root, args.project)
    browser = find_browser(args.browser)

    default = f"04_output/preview/{args.composition.lower()}.mp4"
    out = Path(args.out) if args.out else root / default
    if args.still is not None and out.suffix == ".mp4":
        out = out.with_suffix(".png")
    out = out if out.is_absolute() else root / out
    out.parent.mkdir(parents=True, exist_ok=True)

    entry = "src/index.ts"
    if not (project / entry).exists():
        entry = "src/index.tsx" if (project / "src/index.tsx").exists() else entry

    verb = "still" if args.still is not None else "render"
    cmd = ["npx", "remotion", verb, entry, args.composition, str(out)]
    if args.still is not None:
        cmd += ["--frame", str(args.still)]
    if browser:
        cmd += [f"--browser-executable={browser}"]
    if args.scale != 1.0:
        cmd += [f"--scale={args.scale}"]
    if args.props:
        cmd += [f"--props={args.props}"]
    if args.frames:
        cmd += [f"--frames={args.frames}"]
    if args.concurrency:
        cmd += [f"--concurrency={args.concurrency}"]
    cmd += ["--log=info"]

    print(f"project : {project}")
    print(f"browser : {browser or 'Remotion will download its own'}")
    print(f"output  : {out}\n")

    proc = subprocess.run(cmd, cwd=str(project), env={**os.environ, "CI": "1"})
    if proc.returncode != 0:
        if not browser:
            print("\nIf the failure was the browser download, install Chrome and pass "
                  "--browser, or set BROWSER_EXECUTABLE in .env.", file=sys.stderr)
        return proc.returncode

    size = out.stat().st_size / 1_048_576 if out.exists() else 0
    print(f"\nwrote {out}  ({size:.1f} MB)")
    print("Now run review.py against it. Do not send a render you have not looked at.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
