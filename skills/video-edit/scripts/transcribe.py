#!/usr/bin/env python3
"""Word-level transcript of every clip in 01_input/ -> 02_script/transcript.json."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import die, env, have, input_clips, project_root, run, ts  # noqa: E402


def extract_wav(src: Path, dest: Path) -> None:
    run(["ffmpeg", "-y", "-v", "error", "-i", str(src),
         "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(dest)])


def via_python(wav: Path, model: str, language: str | None) -> list[dict]:
    from faster_whisper import WhisperModel  # type: ignore

    whisper = WhisperModel(model, device="auto", compute_type="auto")
    segments, _ = whisper.transcribe(str(wav), word_timestamps=True, language=language)
    words: list[dict] = []
    for segment in segments:
        for word in (segment.words or []):
            words.append({"w": word.word.strip(), "start": round(word.start, 3),
                          "end": round(word.end, 3)})
    return words


def via_binary(binary: str, wav: Path, model: str, language: str | None) -> list[dict]:
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [binary, str(wav), "--model", model, "--output_format", "json",
               "--word_timestamps", "True", "--output_dir", tmp]
        if language:
            cmd += ["--language", language]
        run(cmd)
        produced = list(Path(tmp).glob("*.json"))
        if not produced:
            die(f"{binary} produced no JSON output.")
        data = json.loads(produced[0].read_text(encoding="utf-8"))
    words: list[dict] = []
    for segment in data.get("segments", []):
        for word in segment.get("words", []):
            text = (word.get("word") or word.get("text") or "").strip()
            if not text:
                continue
            words.append({"w": text, "start": round(float(word["start"]), 3),
                          "end": round(float(word["end"]), 3)})
    return words


def resolve_binary() -> str | None:
    explicit = env("WHISPER_BIN")
    if explicit and Path(explicit).exists():
        return explicit
    for candidate in ("faster-whisper-xxl", "faster-whisper", "whisper-faster", "whisper"):
        if have(candidate):
            return candidate
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="medium")
    parser.add_argument("--language", default=None, help="e.g. en; omit to auto-detect")
    args = parser.parse_args()

    root = project_root()
    clips = input_clips(root)
    if not clips:
        die("01_input/ has no video files.")

    binary = resolve_binary()
    out: dict = {"model": args.model, "clips": []}
    offset = 0.0

    for clip in clips:
        print(f"transcribing {clip.name} ...", flush=True)
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "audio.wav"
            extract_wav(clip, wav)
            if binary:
                words = via_binary(binary, wav, args.model, args.language)
            else:
                try:
                    words = via_python(wav, args.model, args.language)
                except ImportError:
                    die("No whisper available. Run setup_check.py for install instructions.")
        duration = float(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(clip)], capture_output=True, text=True).stdout.strip() or 0)
        out["clips"].append({
            "file": clip.name,
            "offset": round(offset, 3),
            "duration": round(duration, 3),
            "words": words,
            "text": " ".join(w["w"] for w in words),
        })
        offset += duration

    out["total_duration"] = round(offset, 3)
    out["text"] = " ".join(c["text"] for c in out["clips"]).strip()

    dest = root / "02_script" / "transcript.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    total_words = sum(len(c["words"]) for c in out["clips"])
    print(f"\n{total_words} words across {len(clips)} clip(s), {ts(offset)} total")
    print(f"written: {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
