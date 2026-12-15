#!/usr/bin/env bash
# sheet.sh FRAMES_DIR EVERY [OUT.png] -> contact sheet of every Nth frame, 4 columns, frame numbers burned in
set -euo pipefail
dir=${1:?frames dir}; every=${2:-12}; out=${3:-$dir/sheet.png}
n=$(ls "$dir"/frame_*.png | wc -l | tr -d ' ')
rows=$(( (n / every + 3) / 4 )); [ "$rows" -ge 1 ] || rows=1
first=$(ls "$dir"/frame_*.png | head -1 | sed -E 's/.*frame_0*([0-9]+)\.png/\1/')
label=""
if ffmpeg -hide_banner -filters 2>/dev/null | grep -q drawtext; then
  label=",drawtext=text='%{eif\:n+$first\:d}':x=8:y=8:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.5"
fi
ffmpeg -y -loglevel error -framerate 24 -start_number "$first" -i "$dir/frame_%04d.png" \
  -vf "scale=480:-1${label},select='not(mod(n\,$every))',tile=4x$rows" -frames:v 1 -fps_mode vfr "$out"
echo "$out"
