#!/usr/bin/env bash
# image_prep.sh — crop an image to a target aspect ratio around a focal point.
#
# Useful upstream of ken_burns.sh when the source is far from your output AR
# (e.g. a portrait/vertical photo into a 16:9 video) and you want more control
# over the crop region than ken_burns.sh's FIT anchors give you.
#
# Usage:
#   image_prep.sh INPUT OUTPUT [TARGET_AR] [FOCAL]
#
# TARGET_AR: W:H ratio, default "16:9". Examples: 16:9, 4:3, 1:1, 9:16, 21:9
# FOCAL:     fx,fy in [0..1] source coords, default "0.5,0.5". The crop window
#            is centered on (fx,fy) and clamped to stay inside the image.
#
# The output format is inferred from the OUTPUT file extension (.jpg, .png,
# .webp, ...). JPEGs are written near-lossless (-q:v 2); PNG/WebP are lossless
# by default.
#
# Examples:
#   image_prep.sh vertical.jpg tmp/prepped.jpg 16:9 0.42,0.35
#   image_prep.sh wide.png tmp/square.png 1:1 0.5,0.5
#   image_prep.sh photo.webp tmp/portrait.jpg 9:16 0.5,0.3

set -euo pipefail

usage() {
  sed -n '2,21p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 2 ]] || usage

INPUT="$1"
OUTPUT="$2"
TARGET_AR="${3:-16:9}"
FOCAL="${4:-0.5,0.5}"

[[ -f "$INPUT" ]] || { echo "image_prep: input not found: $INPUT" >&2; exit 1; }

TAR_W="${TARGET_AR%:*}"
TAR_H="${TARGET_AR#*:}"
[[ "$TAR_W" =~ ^[0-9]+$ && "$TAR_H" =~ ^[0-9]+$ ]] || {
  echo "image_prep: TARGET_AR must be W:H with integers, got '$TARGET_AR'" >&2
  exit 2
}
RATIO="${TAR_W}/${TAR_H}"

FX="${FOCAL%,*}"
FY="${FOCAL#*,}"

mkdir -p "$(dirname "$OUTPUT")"

# Compute the largest crop matching TARGET_AR, then anchor around (FX, FY),
# clamped inside the source. ow/oh refer to the computed crop dimensions
# (W and H in the filter expression) so the offsets stay legal at any AR.
ffmpeg -y -i "$INPUT" -vf \
  "crop='if(gt(iw/ih,${RATIO}),ih*${RATIO},iw)':'if(gt(iw/ih,${RATIO}),ih,iw*${TAR_H}/${TAR_W})':'max(0,min(iw-ow,iw*${FX}-ow/2))':'max(0,min(ih-oh,ih*${FY}-oh/2))'" \
  -q:v 2 \
  "$OUTPUT"

# Report what we did so it's easy to verify in logs.
SRC_DIM=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$INPUT")
OUT_DIM=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$OUTPUT")
echo "image_prep: ${SRC_DIM} -> ${OUT_DIM} (AR ${TARGET_AR}, focal ${FOCAL})" >&2
