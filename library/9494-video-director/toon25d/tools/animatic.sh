#!/usr/bin/env bash
export TOON25D_ENGINE="${TOON25D_ENGINE:-$(cd "$(dirname "$0")/../engine" && pwd)}"
# Fast pace check before the real render: animatic.sh <film-id> <out.mp4> [mix.wav]
# Renders the film at 15 fps and half size (minutes, not an hour) and lays the rough mix under it.
set -euo pipefail
here="${TOON25D_ENGINE:-$(cd "$(dirname "$0")/../engine" && pwd)}"
export REMOTION_TMP="${REMOTION_TMP:-$here/../.tmp}"; mkdir -p "$REMOTION_TMP"
mkdir -p "$(dirname "$2")"; out="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"
silent="${out%.mp4}.silent.mp4"
mix="${3:-}"; [ -n "$mix" ] && mix="$(cd "$(dirname "$mix")" && pwd)/$(basename "$mix")"  # resolve before leaving this folder
cd "$here" && npx remotion render src/index.ts "$1" "$silent" --gl=angle --codec h264 --crf 26 --scale 0.5 --every-nth-frame=4 --concurrency=4 --log=error
if [ -n "$mix" ]; then ffmpeg -loglevel error -y -i "$silent" -i "$mix" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 128k -shortest "$out"; rm -f "$silent"; else mv "$silent" "$out"; fi
echo "$out"
