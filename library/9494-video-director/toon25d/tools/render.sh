#!/usr/bin/env bash
export TOON25D_ENGINE="${TOON25D_ENGINE:-$(cd "$(dirname "$0")/../engine" && pwd)}"
# Whole film: render.sh <film-id> <out.mp4> [scale]   (1 = 1080p, 2 = 2160p; the size must come out in whole pixels, so 1440p is not possible)
# Renders at the composition's rate (60 fps for films) and blends frame pairs down to 30 fps, which is the
# motion blur on fast camera moves. Sound is muxed later by the channel's mix step.
set -euo pipefail
here="${TOON25D_ENGINE:-$(cd "$(dirname "$0")/../engine" && pwd)}"
export REMOTION_TMP="${REMOTION_TMP:-$here/../.tmp}"; mkdir -p "$REMOTION_TMP"
mkdir -p "$(dirname "$2")"; final="$(cd "$(dirname "$2")" && pwd)/$(basename "$2")"  # the render runs inside the engine folder
raw="${final%.mp4}.raw60.mp4"
cd "$here" && npx remotion render src/index.ts "$1" "$raw" --gl=angle --codec h264 --crf 14 --concurrency="${RENDER_THREADS:-8}" --scale="${3:-1}" --log=error
ffmpeg -loglevel error -y -i "$raw" -vf "tmix=frames=2,fps=30" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -an "$final"
rm -f "$raw"
echo "$final"
