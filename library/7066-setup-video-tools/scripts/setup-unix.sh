#!/usr/bin/env bash
# Setup alat video untuk plugin video-skills (macOS / Linux / sesi cloud Claude Code)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ENGINE_SRC="${1:-$HERE/../../../engine}"
DEST="${2:-$HOME/video-studio}"

have() { command -v "$1" >/dev/null 2>&1; }
install_pkg() {
  if have brew; then brew install "$@"
  elif have apt-get; then (sudo -n true 2>/dev/null && SUDO=sudo || SUDO=""); $SUDO apt-get update -qq && $SUDO apt-get install -y -qq "$@"
  else echo "Tiada brew/apt. Pasang $* secara manual."; exit 1; fi
}

have node   || install_pkg nodejs npm
have ffmpeg || install_pkg ffmpeg
have python3 || install_pkg python3 python3-venv

mkdir -p "$DEST"
cp -R "$ENGINE_SRC"/. "$DEST"/
cd "$DEST"
npm install --no-fund --no-audit
npx remotion browser ensure
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q faster-whisper moviepy numpy

echo
echo "SIAP. Engine di: $DEST"
echo "Cuba: $DEST/.venv/bin/python $DEST/edit.py video.mp4 --style bold-pop"
