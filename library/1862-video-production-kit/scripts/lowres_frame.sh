#!/usr/bin/env bash
# lowres_frame.sh — frame a low-resolution video as an inset on a solid
# canvas, with a thin cream/parchment border. The documentary "old footage
# in a photo frame" treatment.
#
# Use when the source resolution is below the target canvas (e.g. 320×240
# YouTube archival on a 1080p timeline). Full-bleed upscale looks soft and
# pixelated; pillarbox bars look ungainly; a heavy blurred background
# behind the inset can distract from the subject. This frames the source
# at its natural scale (with one lanczos upscale) inside a paper-mount
# border on solid black — a focused, period-appropriate composition.
#
# Audio is preserved (stream-copied from input).
#
# Usage:
#   lowres_frame.sh INPUT_VIDEO OUTPUT [INSET_W] [INSET_H] [BORDER_PX] [BORDER_COLOR]
#
# INSET_W, INSET_H:  size of the upscaled inset (default 1120x840 = 4:3 on 1920x1080)
# BORDER_PX:         thickness of the frame border (default 10)
# BORDER_COLOR:      hex color of the border (default 0xE8E1C9, cream/parchment)
#
# Customize via env vars:
#   CANVAS=1920x1080  output canvas size (default)
#   FPS=30            output frame rate
#
# Examples:
#   lowres_frame.sh archive.mp4 framed.mp4
#   lowres_frame.sh archive.mp4 framed.mp4 1280 720 8 0xFFFFFF
#   CANVAS=1920x1080 lowres_frame.sh src.mp4 out.mp4 1120 840 10 0xE8E1C9
#
# Tip: pair with caption_overlay.sh / subtitle_burn.sh AFTER framing — they
# overlay on the canvas, not the inset, so they sit cleanly on the black
# margin if positioned at top/bottom.

set -euo pipefail

usage() {
  sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 2 ]] || usage

INPUT="$1"
OUTPUT="$2"
INSET_W="${3:-1120}"
INSET_H="${4:-840}"
BORDER_PX="${5:-10}"
BORDER_COLOR="${6:-0xE8E1C9}"

CANVAS="${CANVAS:-1920x1080}"
FPS="${FPS:-30}"

[[ -f "$INPUT" ]] || { echo "lowres_frame: input not found: $INPUT" >&2; exit 1; }

CANVAS_W="${CANVAS%x*}"
CANVAS_H="${CANVAS#*x}"
PADDED_W=$(( INSET_W + 2 * BORDER_PX ))
PADDED_H=$(( INSET_H + 2 * BORDER_PX ))

if (( PADDED_W > CANVAS_W || PADDED_H > CANVAS_H )); then
  echo "lowres_frame: inset+border ($PADDED_W x $PADDED_H) does not fit canvas ($CANVAS)" >&2
  exit 1
fi

DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$INPUT")

ffmpeg -y -loglevel error -i "$INPUT" \
  -f lavfi -i "color=c=black:s=${CANVAS_W}x${CANVAS_H}:r=${FPS}" \
  -filter_complex "[0:v]scale=${INSET_W}:${INSET_H}:flags=lanczos,pad=${PADDED_W}:${PADDED_H}:${BORDER_PX}:${BORDER_PX}:color=${BORDER_COLOR}[fg];[1:v][fg]overlay=(W-w)/2:(H-h)/2:shortest=1[v]" \
  -map "[v]" -map "0:a?" -c:a aac -b:a 128k \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -t "$DUR" -movflags +faststart \
  "$OUTPUT"

echo "lowres_frame: $OUTPUT (${INSET_W}x${INSET_H} inset, ${BORDER_PX}px ${BORDER_COLOR} border, on ${CANVAS})" >&2
