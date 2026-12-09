#!/usr/bin/env bash
# Install the video-edit skill. --check only verifies, --uninstall removes.
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEST="${HOME}/.claude/skills"
MODE="install"

for arg in "$@"; do
  case "$arg" in
    --check) MODE="check" ;;
    --uninstall) MODE="uninstall" ;;
    --project) MODE="project" ;;
    *) echo "unknown flag: $arg" >&2; exit 2 ;;
  esac
done

if [ "$MODE" = "project" ]; then DEST="$(pwd)/.claude/skills"; fi

case "$MODE" in
  check)
    python3 "${REPO}/skills/video-edit/scripts/setup_check.py"
    ;;
  uninstall)
    rm -rf "${DEST}/video-edit"
    echo "removed ${DEST}/video-edit"
    ;;
  *)
    mkdir -p "$DEST"
    rm -rf "${DEST}/video-edit"
    cp -r "${REPO}/skills/video-edit" "${DEST}/video-edit"
    echo "installed to ${DEST}/video-edit"
    echo
    python3 "${REPO}/skills/video-edit/scripts/setup_check.py" || true
    ;;
esac
