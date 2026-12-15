#!/bin/sh
# Review aid: tile one frame every N seconds of a render into a single JPEG to eyeball pacing/brand.
# Usage: scripts/contact_sheet.sh renders/v1/My_v1.mp4 [every_seconds=2] [out=cache/contact/sheet.jpg]
set -e; IN=${1:?video}; N=${2:-2}; OUT=${3:-cache/contact/sheet.jpg}; mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -y -i "$IN" -vf "fps=1/$N,scale=480:-2,tile=4x4" -frames:v 1 "$OUT" && echo "$OUT"
