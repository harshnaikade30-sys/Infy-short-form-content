"""Shared helpers for the video-edit skill scripts."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

# A legacy Windows console defaults to a codepage that cannot encode much
# beyond ASCII, and print() raises UnicodeEncodeError rather than degrading.
# The scripts are kept pure ASCII (see tools/check_encoding.py), but a brand
# file or a filename can still carry anything, so never let output crash a run.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError, OSError):
        pass

FORMATS = {
    "vertical":  {"w": 1080, "h": 1920, "aspect": "9:16",
                  "safe": {"top": .14, "bottom": .22, "x": .06},
                  "caption_baseline": .76, "bitrate": "12M", "maxrate": "16M"},
    "landscape": {"w": 1920, "h": 1080, "aspect": "16:9",
                  "safe": {"top": .06, "bottom": .10, "x": .06},
                  "caption_baseline": .82, "bitrate": "16M", "maxrate": "24M"},
    "square":    {"w": 1080, "h": 1080, "aspect": "1:1",
                  "safe": {"top": .08, "bottom": .12, "x": .06},
                  "caption_baseline": .79, "bitrate": "12M", "maxrate": "16M"},
}

VIDEO_EXT = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".webm"}


def project_root(start: Path | None = None) -> Path:
    """Walk up from `start` looking for project.json; fall back to cwd."""
    cur = (start or Path.cwd()).resolve()
    for candidate in [cur, *cur.parents]:
        if (candidate / "project.json").exists():
            return candidate
    return cur


def load_project(root: Path | None = None) -> dict:
    root = root or project_root()
    path = root / "project.json"
    if not path.exists():
        die(f"No project.json found at {root}. Run the bootstrap prompt first.")
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def save_project(data: dict, root: Path | None = None) -> None:
    root = root or project_root()
    (root / "project.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def fmt_spec(project: dict) -> dict:
    name = project.get("format")
    if name not in FORMATS:
        die(f"project.json has format={name!r}; expected one of {sorted(FORMATS)}")
    return FORMATS[name]


def load_brand(project: dict, root: Path | None = None) -> dict:
    root = root or project_root()
    brand_id = project.get("brand", "infylearn")
    for base in (root, Path(__file__).resolve().parents[3]):
        path = base / "style" / "brands" / f"{brand_id}.json"
        if path.exists():
            brand = json.loads(path.read_text(encoding="utf-8"))
            todos = _find_todos(brand)
            if todos:
                die(
                    f"Brand '{brand_id}' is incomplete. Fill these before building:\n  "
                    + "\n  ".join(todos)
                )
            return brand
    die(f"No brand file found for '{brand_id}'.")


def _find_todos(node, path="brand") -> list[str]:
    out = []
    if isinstance(node, dict):
        for key, value in node.items():
            out += _find_todos(value, f"{path}.{key}")
    elif isinstance(node, list):
        for i, value in enumerate(node):
            out += _find_todos(value, f"{path}[{i}]")
    elif isinstance(node, str) and node.strip().upper() == "TODO":
        out.append(path)
    return out


def have(tool: str) -> bool:
    return shutil.which(tool) is not None


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    """Run a command, raising with the stderr tail on failure."""
    proc = subprocess.run(cmd, capture_output=True, text=True, **kwargs)
    if proc.returncode != 0:
        tail = "\n".join((proc.stderr or "").strip().splitlines()[-15:])
        die(f"Command failed: {' '.join(cmd[:4])} ...\n{tail}")
    return proc


def ffprobe(path: Path) -> dict:
    proc = run([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ])
    return json.loads(proc.stdout)


def probe_summary(path: Path) -> dict:
    data = ffprobe(path)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    fps = None
    if video and video.get("r_frame_rate", "0/0") != "0/0":
        num, _, den = video["r_frame_rate"].partition("/")
        den = float(den or 1)
        fps = round(float(num) / den, 3) if den else None
    return {
        "file": path.name,
        "duration": round(float(data["format"].get("duration", 0)), 3),
        "width": video.get("width") if video else None,
        "height": video.get("height") if video else None,
        "fps": fps,
        "has_audio": audio is not None,
        "audio_channels": audio.get("channels") if audio else 0,
    }


def input_clips(root: Path | None = None) -> list[Path]:
    root = root or project_root()
    folder = root / "01_input"
    if not folder.exists():
        die(f"No 01_input/ folder at {root}.")
    return sorted(p for p in folder.rglob("*") if p.suffix.lower() in VIDEO_EXT)


def ts(seconds: float) -> str:
    seconds = max(0.0, float(seconds))
    minutes, sec = divmod(seconds, 60)
    return f"{int(minutes):02d}:{sec:06.3f}"


def die(message: str) -> "NoReturn":  # type: ignore[valid-type]
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def env(name: str, default: str | None = None) -> str | None:
    """Read from the environment, falling back to a .env at the project root."""
    if name in os.environ:
        return os.environ[name]
    path = project_root() / ".env"
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            if key.strip() == name:
                return value.strip().strip("'\"")
    return default
