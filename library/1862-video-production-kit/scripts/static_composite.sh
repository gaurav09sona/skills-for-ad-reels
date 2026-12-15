#!/usr/bin/env bash
# static_composite.sh — compose two stills as a single static frame: one at
# the top of the canvas, one in the middle. Holds for DURATION seconds.
#
# The "this is from X newspaper" pattern: a masthead/title pinned at top
# and the actual article (or photo, or quote) placed below it. Reads as
# "here's the source, here's the content from that source" — a documentary
# attribution pattern that's faster than a separate cue per image.
#
# Output is silent. Chain with audio_attach.sh and caption_overlay.sh.
#
# Usage:
#   static_composite.sh OUTPUT DURATION TOP_IMAGE MID_IMAGE [TOP_H] [MID_H]
#
# TOP_H:  height of the top image after lanczos scaling (default 280px,
#         a comfortable masthead size on a 1080p canvas)
# MID_H:  height of the mid image after lanczos scaling (default 720px).
#         Width is scaled proportionally — preserves aspect.
#
# Customize via env vars:
#   CANVAS=1920x1080  output canvas (default)
#   FPS=30            output frame rate
#   TOP_Y=30          y-offset of the top image from the canvas top (default 30px)
#   MID_FADE=0        if >0, mid image fades in over that many seconds
#                     (default 0 = both visible from t=0)
#   MID_DELAY=0       if >0, mid image starts visible at this t (seconds
#                     after t=0). Use with MID_FADE for a reveal.
#
# Examples:
#   static_composite.sh out.mp4 10 masthead.jpg article.jpg
#   static_composite.sh out.mp4 20 banner.jpg article.jpg 260 700
#   MID_DELAY=10 MID_FADE=1 static_composite.sh out.mp4 20 masthead.jpg article.jpg

set -euo pipefail

usage() {
  sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 4 ]] || usage

OUTPUT="$1"
DURATION="$2"
TOP_IMG="$3"
MID_IMG="$4"
TOP_H="${5:-280}"
MID_H="${6:-720}"

CANVAS="${CANVAS:-1920x1080}"
FPS="${FPS:-30}"
TOP_Y="${TOP_Y:-30}"
MID_FADE="${MID_FADE:-0}"
MID_DELAY="${MID_DELAY:-0}"

[[ -f "$TOP_IMG" ]] || { echo "static_composite: top image not found: $TOP_IMG" >&2; exit 1; }
[[ -f "$MID_IMG" ]] || { echo "static_composite: mid image not found: $MID_IMG" >&2; exit 1; }

CANVAS_W="${CANVAS%x*}"
CANVAS_H="${CANVAS#*x}"

# Compute MID y so the mid image is centered in the space below the top.
TOP_BOTTOM=$(( TOP_Y + TOP_H ))
REMAIN_H=$(( CANVAS_H - TOP_BOTTOM ))
MID_Y=$(( TOP_BOTTOM + (REMAIN_H - MID_H) / 2 ))

# Mid image scaling: -1 keeps aspect; width derives from MID_H.
# Build the mid filter chain: scale, then optional fade-in.
MID_FILTER="scale=-1:${MID_H}:flags=lanczos,format=yuva420p"
if (( $(awk -v f="$MID_FADE" 'BEGIN{print (f>0)?1:0}') )); then
  MID_FILTER="${MID_FILTER},fade=in:st=${MID_DELAY}:d=${MID_FADE}:alpha=1"
fi

# Mid overlay: enable from MID_DELAY onward.
ENABLE_EXPR=""
if (( $(awk -v d="$MID_DELAY" 'BEGIN{print (d>0)?1:0}') )); then
  ENABLE_EXPR=":enable='gte(t\,${MID_DELAY})'"
fi

ffmpeg -y -loglevel error \
  -f lavfi -t "$DURATION" -i "color=c=black:s=${CANVAS_W}x${CANVAS_H}:r=${FPS}" \
  -loop 1 -t "$DURATION" -i "$TOP_IMG" \
  -loop 1 -t "$DURATION" -i "$MID_IMG" \
  -filter_complex "\
[1:v]scale=-1:${TOP_H}:flags=lanczos[top];\
[2:v]${MID_FILTER}[mid];\
[0:v][top]overlay=(W-w)/2:${TOP_Y}[bg];\
[bg][mid]overlay=(W-w)/2:${MID_Y}${ENABLE_EXPR}:shortest=1[v]" \
  -map "[v]" -t "$DURATION" -r "$FPS" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart \
  "$OUTPUT"

echo "static_composite: $OUTPUT (${DURATION}s; top ${TOP_H}px @ y=${TOP_Y}, mid ${MID_H}px @ y=${MID_Y})" >&2
