#!/usr/bin/env python3
"""Generate or fetch an asset from Freepik, caching into 03_assets/generated/."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, env, load_brand, load_project, project_root  # noqa: E402

BASE = "https://api.freepik.com"
ENDPOINTS = {"image": "/v1/ai/mystic", "video": "/v1/ai/image-to-video/kling-v2"}


def slugify(text: str) -> str:
    keep = "".join(c if c.isalnum() else "-" for c in text.lower())
    short = "-".join(p for p in keep.split("-") if p)[:48].strip("-")
    return f"{short}-{hashlib.sha1(text.encode()).hexdigest()[:8]}"


def request(path: str, key: str, payload: dict | None = None, method: str = "POST") -> dict:
    body = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        BASE + path, data=body, method=method,
        headers={"x-freepik-api-key": key, "Content-Type": "application/json",
                 "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode(errors="replace")[:400]
        die(f"Freepik {exc.code} on {path}: {detail}")
    except urllib.error.URLError as exc:
        die(f"Could not reach Freepik: {exc.reason}")


def poll(task_id: str, kind: str, key: str, timeout: int = 420) -> dict:
    deadline = time.time() + timeout
    while time.time() < deadline:
        data = request(f"{ENDPOINTS[kind]}/{task_id}", key, method="GET").get("data", {})
        status = (data.get("status") or "").upper()
        if status in {"COMPLETED", "SUCCESS"}:
            return data
        if status in {"FAILED", "ERROR"}:
            die(f"Freepik task {task_id} failed: {data}")
        time.sleep(5)
    die(f"Freepik task {task_id} timed out after {timeout}s.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompt")
    parser.add_argument("--kind", choices=sorted(ENDPOINTS), default="image")
    parser.add_argument("--slug", default=None, help="stable filename; derived from the prompt otherwise")
    parser.add_argument("--aspect", default=None, help="overrides the project format")
    parser.add_argument("--force", action="store_true", help="regenerate even if cached")
    args = parser.parse_args()

    root = project_root()
    project = load_project(root)
    brand = load_brand(project, root)

    slug = args.slug or slugify(args.prompt)
    out_dir = root / "03_assets" / "generated"
    out_dir.mkdir(parents=True, exist_ok=True)
    sidecar = out_dir / f"{slug}.json"

    if sidecar.exists() and not args.force:
        meta = json.loads(sidecar.read_text(encoding="utf-8"))
        existing = root / meta["path"]
        if existing.exists():
            print(f"cached: {existing}  (pass --force to regenerate)")
            return 0

    key = env("FREEPIK_API_KEY")
    if not key:
        die("No FREEPIK_API_KEY in .env or the environment.\n"
            "  Tell the user which beats need assets and offer to take the files manually "
            "or swap those scenes for text-based ones.")

    aspect = args.aspect or {"vertical": "9:16", "landscape": "16:9",
                             "square": "1:1"}.get(project.get("format"), "9:16")
    styled = (f"{args.prompt}. Clean modern flat graphic, generous negative space, "
              f"accent color {brand['color']['primary']}, no text, no logos, no people's faces.")

    print(f"generating {args.kind}: {slug}")
    created = request(ENDPOINTS[args.kind], key,
                      {"prompt": styled, "aspect_ratio": aspect, "num_images": 1})
    task = created.get("data", {})
    result = poll(task["task_id"], args.kind, key) if task.get("task_id") else task

    urls = result.get("generated") or result.get("urls") or []
    if not urls:
        die(f"Freepik returned no asset: {result}")

    ext = ".mp4" if args.kind == "video" else ".png"
    dest = out_dir / f"{slug}{ext}"
    urllib.request.urlretrieve(urls[0], dest)

    sidecar.write_text(json.dumps({
        "slug": slug, "kind": args.kind, "prompt": args.prompt, "styled_prompt": styled,
        "aspect": aspect, "brand": project.get("brand"),
        "path": str(dest.relative_to(root)).replace("\\", "/"),
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"written: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
