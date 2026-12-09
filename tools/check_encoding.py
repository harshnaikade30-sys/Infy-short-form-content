#!/usr/bin/env python3
"""
Guard against the encoding bug that broke setup-windows.ps1 once already.

Windows PowerShell 5.1 reads a .ps1 file as the system ANSI codepage unless
the file starts with a UTF-8 BOM. A single em dash written as UTF-8 then
decodes as three cp1252 characters, the last of which is a right smart quote
-- which PowerShell treats as a string delimiter. The string closes early,
every brace after it unbalances, and the parser blames a line far from the
real problem.

Two independent defences, both checked here:
  1. .ps1 files contain no non-ASCII at all.
  2. .ps1 files carry a UTF-8 BOM anyway.

Python files are checked for non-ASCII too, because printing a smart quote to
a legacy Windows console raises UnicodeEncodeError.

Also runs pyflakes over every .py, because py_compile does NOT catch an
undefined name. A refactor once deleted a function that another function still
called, and it shipped: the file compiled fine and failed with NameError only
when a user ran it.

Run before committing:  python tools/check_encoding.py
"""
from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BOM = b"\xef\xbb\xbf"
SKIP = {".git", "node_modules", "__pycache__", "out"}


def walk(suffix: str):
    for path in sorted(REPO.rglob(f"*{suffix}")):
        if any(part in SKIP for part in path.parts):
            continue
        yield path


def offenders(text: str) -> list[tuple[int, str, str]]:
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for ch in line:
            if ord(ch) > 127:
                out.append((n, ch, f"U+{ord(ch):04X}"))
                break
    return out


def pyflakes() -> int:
    """Undefined names, unused imports. py_compile sees none of this."""
    import shutil
    import subprocess
    import sys
    if shutil.which("pyflakes") is None:
        try:
            import pyflakes  # noqa: F401
        except ImportError:
            print("note: pyflakes not installed (pip install pyflakes) - skipping lint")
            return 0
    targets = [str(p) for p in walk(".py") if p.name != "check_encoding.py"]
    result = subprocess.run([sys.executable, "-m", "pyflakes", *targets],
                            capture_output=True, text=True)
    output = (result.stdout + result.stderr).strip()
    if output:
        print(output)
        count = len(output.splitlines())
        print(f"\n{count} lint problem(s).")
        return count
    return 0


def main() -> int:
    failures = 0

    for path in walk(".ps1"):
        raw = path.read_bytes()
        rel = path.relative_to(REPO)
        if not raw.startswith(BOM):
            print(f"FAIL {rel}: no UTF-8 BOM. Windows PowerShell 5.1 will read it as ANSI.")
            failures += 1
        body = raw[len(BOM):] if raw.startswith(BOM) else raw
        try:
            text = body.decode("ascii")
        except UnicodeDecodeError:
            text = body.decode("utf-8", errors="replace")
            for n, ch, code in offenders(text):
                print(f"FAIL {rel}:{n}: non-ASCII {code} ({ch!r}). Use plain ASCII in .ps1.")
                failures += 1

    for path in walk(".py"):
        rel = path.relative_to(REPO)
        try:
            path.read_text(encoding="ascii")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8")
            for n, ch, code in offenders(text):
                print(f"FAIL {rel}:{n}: non-ASCII {code} ({ch!r}). "
                      "Legacy Windows consoles raise UnicodeEncodeError on this.")
                failures += 1

    if failures:
        print(f"\n{failures} encoding problem(s). Replace smart quotes and dashes with ASCII.")
        return 1

    failures += pyflakes()
    if failures:
        return 1

    counts = (len(list(walk(".ps1"))), len(list(walk(".py"))))
    print(f"encoding ok: {counts[0]} .ps1 (ASCII + BOM), {counts[1]} .py (ASCII)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
