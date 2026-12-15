#!/usr/bin/env bash
# sidebyside.sh — composite two images side by side on a solid canvas: a subject
# on one half, its "evidence" on the other. The documentary "here's the thing,
# and here's the document about it" beat — e.g. an aircraft photo | a spotlit
# report paragraph, an artifact | its catalog entry, a portrait | a letter.
#
# Distinct from split_screen.sh, which makes two EQUAL panels and outputs a
# video. Here each image keeps its own size and aspect and sits centered in its
# own half, so a wide photo and a tall document column share a frame without
# distortion. Output is a still PNG — apply motion and captions downstream
# (ken_burns.sh for a gentle push, caption_overlay.sh for labels).
#
# Usage:
#   sidebyside.sh LEFT.(png|jpg) RIGHT.(png|jpg) OUTPUT.png [LEFT_W] [RIGHT_H]
#
# LEFT_W  : width the LEFT image is scaled to (default 860)
# RIGHT_H : height the RIGHT image is scaled to (default 1000)
# Each image is centered in its half of the canvas; the rest is BG.
#
# Env:
#   CANVAS=1920x1080   output canvas (default)
#   BG=black           background colour (default)
#
# Examples:
#   sidebyside.sh plane.jpg doc_spotlight.png tmp/beat.png
#   ken_burns.sh tmp/beat.png tmp/beat.mp4 10 zoom-in:0.5,0.5 1920x1080 30 crop 1.06
#   # tall document on the left instead:
#   sidebyside.sh letter_spot.png portrait.jpg tmp/beat.png 700 1000

set -euo pipefail

LEFT="${1:?usage: sidebyside.sh LEFT RIGHT OUTPUT.png [LEFT_W] [RIGHT_H]}"
RIGHT="${2:?missing RIGHT image}"
OUT="${3:?missing OUTPUT.png}"
LEFT_W="${4:-860}"
RIGHT_H="${5:-1000}"
CANVAS="${CANVAS:-1920x1080}"
BG="${BG:-black}"

for f in "$LEFT" "$RIGHT"; do
  [[ -f "$f" ]] || { echo "sidebyside: no such file: $f" >&2; exit 1; }
done
mkdir -p "$(dirname "$OUT")"

ffmpeg -y -loglevel error -f lavfi -i "color=c=$BG:s=$CANVAS" \
  -i "$LEFT" -i "$RIGHT" \
  -filter_complex "\
[1:v]scale=${LEFT_W}:-1:flags=lanczos[l];\
[2:v]scale=-1:${RIGHT_H}:flags=lanczos[r];\
[0:v][l]overlay=x=(W/4-w/2):y=(H-h)/2[a];\
[a][r]overlay=x=(3*W/4-w/2):y=(H-h)/2[v]" \
  -map "[v]" -frames:v 1 "$OUT"
echo "sidebyside: $OUT"
