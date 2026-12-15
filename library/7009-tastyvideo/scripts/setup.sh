#!/bin/sh
# tastyvideo setup. Run from anywhere:   sh <skill>/scripts/setup.sh [core] [voice] [music] [check]
#   core   npm packages + Playwright's headless Chromium + Python .venv (numpy, scipy, soundfile, soxr, pillow)   ~350 MB
#   voice  + kokoro-onnx, edge-tts, faster-whisper, and the Kokoro model files (~350 MB; Whisper fetches ~145 MB on first use)
#   music  + numba (for audio/pluck.py)
#   check  only report what is missing (default when no tier is given)
# System tools are not installed here: Node 20+, ffmpeg/ffprobe, and uv (or Python 3.11-3.13).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
cd "$HERE"
[ $# -eq 0 ] && set -- check
miss=""
command -v node >/dev/null || miss="$miss node20+"
command -v ffmpeg >/dev/null || miss="$miss ffmpeg"
command -v ffprobe >/dev/null || miss="$miss ffprobe"
command -v uv >/dev/null || command -v python3 >/dev/null || miss="$miss uv(or python3.11+)"
if command -v node >/dev/null; then v=$(node -p 'process.versions.node.split(".")[0]'); [ "$v" -ge 20 ] || miss="$miss node20+(have $v)"; fi
# venv python: .venv/bin/python on Linux/macOS/WSL, .venv/Scripts/python.exe with Windows Python (Git Bash)
vpy() { if [ -x "$HERE/.venv/bin/python" ]; then echo "$HERE/.venv/bin/python"; elif [ -f "$HERE/.venv/Scripts/python.exe" ]; then echo "$HERE/.venv/Scripts/python.exe"; fi; }
has_venv() { [ -n "$(vpy)" ]; }
py() { "$(vpy)" "$@"; }
pipi() { if command -v uv >/dev/null; then uv pip install --quiet --python "$(vpy)" -r "$1"; else py -m pip install --quiet --disable-pip-version-check -r "$1"; fi; }
for tier in "$@"; do
  case "$tier" in
    check)
      [ -d node_modules/playwright-core ] && echo "ok  npm packages" || echo "--  npm packages (sh scripts/setup.sh core)"
      has_venv && echo "ok  .venv" || echo "--  .venv (sh scripts/setup.sh core)"
      [ -f tts/kokoro-v1.0.onnx ] && echo "ok  Kokoro model" || echo "--  Kokoro model (sh scripts/setup.sh voice; only for offline TTS)"
      ;;
    core)
      [ -z "$miss" ] || { echo "missing system tools:$miss"; exit 1; }
      npm install --no-audit --no-fund --loglevel=error
      node node_modules/playwright-core/cli.js install chromium-headless-shell
      if ! has_venv; then
        if command -v uv >/dev/null; then uv venv --quiet --python 3.12 .venv; else python3 -m venv .venv; fi
      fi
      pipi requirements.txt
      echo "core ready";;
    voice)
      has_venv || { echo "run the core tier first"; exit 1; }
      pipi requirements-voice.txt
      if [ ! -f tts/kokoro-v1.0.onnx ] || [ ! -f tts/voices-v1.0.bin ]; then
        base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
        for f in kokoro-v1.0.onnx voices-v1.0.bin; do curl -fL --retry 3 -o "tts/$f.part" "$base/$f" && mv "tts/$f.part" "tts/$f"; done
      fi
      echo "voice ready";;
    music)
      has_venv || { echo "run the core tier first"; exit 1; }
      pipi requirements-music.txt; echo "music ready";;
    *) echo "unknown tier: $tier (core | voice | music | check)"; exit 2;;
  esac
done
[ -z "$miss" ] || echo "missing system tools:$miss"
