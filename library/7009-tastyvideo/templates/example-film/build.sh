#!/bin/sh
# One-command build of the film. TV = the tastyvideo scripts/ folder (default: two levels up, as in the skill package).
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
TV=${TV:-$(cd "$HERE/../../scripts" && pwd)}
export TV
NAME=${NAME:-film}
cd "$TV"
node render/events.mjs "$HERE"
node render/video.mjs "$HERE" --fps 24 --out "$HERE/out/video.mp4"
PY=${PY:-$TV/.venv/bin/python}
[ -x "$PY" ] || PY="$TV/.venv/Scripts/python.exe"    # Windows Python under Git Bash
"$PY" "$HERE/mix.py"
sh render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/$NAME.mp4" 24 0
