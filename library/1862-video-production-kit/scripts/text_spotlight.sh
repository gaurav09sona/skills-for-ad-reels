#!/usr/bin/env bash
# text_spotlight.sh — slow vertical pan through a tall text image, then a
# feathered spotlight fades in over a target paragraph.
#
# Composite recipe combining a slow scroll with a region-reveal at the end.
# Designed for newspaper / long-document imagery where one paragraph is the
# payoff. The pan gives the viewer time to skim surrounding context; the
# spotlight makes the key fact unmistakable. Flat highlight boxes (blue/yellow
# fill) read as "graphic"; this spotlight reads as "the rest of the page
# dims out of focus" — quieter, more cinematic.
#
# If you just need the spotlight effect on an existing video (e.g. a held
# A4 page, a map, a group photo with one person to highlight) — without the
# slow pan — use scripts/spotlight.sh instead. It accepts any input video
# and target rectangle in canvas coordinates.
#
# Usage:
#   text_spotlight.sh INPUT OUTPUT TARGET_Y TARGET_H [PAN_DUR] [HOLD_DUR] [TARGET_WIDTH]
#
# INPUT:        source still image (typically a tall narrow newspaper column)
# OUTPUT:       output mp4 (video only — attach narration via audio_attach.sh)
# TARGET_Y:     source-pixel y of the TOP of the target paragraph
# TARGET_H:     source-pixel height of the target paragraph
# PAN_DUR:      seconds of vertical pan (default 22)
# HOLD_DUR:     seconds of held spotlight (default 4)
# TARGET_WIDTH: scaled width on canvas (default 650 ≈ ⅓ of 1920). Half-canvas
#               width keeps text close to native resolution. Larger = bigger
#               text but image extends further beyond the canvas height;
#               smaller = more black margin around the column.
#
# Tunables via env vars:
#   CANVAS=1920x1080   output canvas
#   FPS=30             output frame rate
#   DIM_ALPHA=220      spotlight surround darkness (0–255; 220 lands cleanly)
#   FEATHER=22         spotlight edge gaussian blur radius in px
#   RADIUS=28          spotlight rounded-rect corner radius in px
#   FADE=0.5           spotlight fade-in duration in seconds
#   PAD=10             extra px around the target box on all sides
#
# Output is silent. Chain with audio_attach.sh for narration and
# caption_overlay.sh for the footnote.
#
# Examples:
#   text_spotlight.sh la_times.jpg out.mp4 3010 250
#   text_spotlight.sh page.jpg out.mp4 3010 250 15 3 800
#   FEATHER=30 DIM_ALPHA=240 text_spotlight.sh page.jpg out.mp4 3010 250
#
# Tip — finding TARGET_Y / TARGET_H without guessing line heights:
#   1) Build a coarse pan-down preview at TARGET_WIDTH
#   2) Stop near the paragraph and ffmpeg-extract that frame
#   3) Measure the paragraph's canvas y-range from the frame, then back out
#      source coords:  target_y_src = (canvas_y - overlay_y_at_pan_end) * source_w / TARGET_WIDTH
#   Source-pixel estimates from low-res strip thumbnails are unreliable —
#   measure from rendered frames.

set -euo pipefail

usage() {
  sed -n '2,46p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 4 ]] || usage

INPUT="$1"
OUTPUT="$2"
TARGET_Y="$3"
TARGET_H="$4"
PAN_DUR="${5:-22}"
HOLD_DUR="${6:-4}"
TARGET_WIDTH="${7:-650}"

CANVAS="${CANVAS:-1920x1080}"
FPS="${FPS:-30}"
DIM_ALPHA="${DIM_ALPHA:-220}"
FEATHER="${FEATHER:-22}"
RADIUS="${RADIUS:-28}"
FADE="${FADE:-0.5}"
PAD="${PAD:-10}"

[[ -f "$INPUT" ]] || { echo "text_spotlight: input not found: $INPUT" >&2; exit 1; }

CANVAS_W="${CANVAS%x*}"
CANVAS_H="${CANVAS#*x}"

# Source dimensions
IFS=',' read -r SRC_W SRC_H < <(ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height -of csv=p=0 "$INPUT")

# Scale factor and scaled image dimensions
SCALE=$(awk -v t="$TARGET_WIDTH" -v s="$SRC_W" 'BEGIN { printf "%.6f", t / s }')
SCALED_W="$TARGET_WIDTH"
SCALED_H=$(awk -v s="$SRC_H" -v sc="$SCALE" 'BEGIN { printf "%d", s * sc + 0.5 }')

# Pan distance: bring target paragraph CENTER to canvas vertical center
TARGET_CY_SRC=$(awk -v y="$TARGET_Y" -v h="$TARGET_H" 'BEGIN { print y + h/2 }')
TARGET_CY_SCALED=$(awk -v y="$TARGET_CY_SRC" -v sc="$SCALE" 'BEGIN { printf "%.3f", y * sc }')
PAN_END_Y=$(awk -v c="$CANVAS_H" -v cy="$TARGET_CY_SCALED" 'BEGIN { printf "%.0f", cy - c/2 }')

# Spotlight box in canvas coords at the end-of-pan frame
BOX_TOP=$(awk -v y="$TARGET_Y" -v sc="$SCALE" -v p="$PAN_END_Y" -v pad="$PAD" \
  'BEGIN { printf "%d", y*sc - p - pad }')
BOX_HEIGHT=$(awk -v h="$TARGET_H" -v sc="$SCALE" -v pad="$PAD" \
  'BEGIN { printf "%d", h*sc + 2*pad }')
IMAGE_X=$(awk -v cw="$CANVAS_W" -v sw="$SCALED_W" 'BEGIN { printf "%d", (cw - sw) / 2 }')
BOX_LEFT=$(awk -v ix="$IMAGE_X" -v pad="$PAD" 'BEGIN { printf "%d", ix - pad }')
BOX_RIGHT=$(awk -v ix="$IMAGE_X" -v sw="$SCALED_W" -v pad="$PAD" \
  'BEGIN { printf "%d", ix + sw + pad }')

TOTAL_DUR=$(awk -v p="$PAN_DUR" -v h="$HOLD_DUR" 'BEGIN { printf "%.3f", p + h }')

WORK="$(dirname "$OUTPUT")"
STEM="$(basename "${OUTPUT%.*}")"
SPOTLIGHT_PNG="$WORK/${STEM}.spotlight.png"
SCALED_PNG="$WORK/${STEM}.article_scaled.png"
mkdir -p "$WORK"

# Pre-scale the source to PNG once. Inline scale of huge dimensions inside
# the final filter_complex risks OOM mid-encode.
ffmpeg -y -loglevel error -i "$INPUT" -vf "scale=${SCALED_W}:${SCALED_H}:flags=lanczos" "$SCALED_PNG"

# Spotlight mask: dark RGBA everywhere except a feathered rounded rect.
CANVAS_W="$CANVAS_W" CANVAS_H="$CANVAS_H" \
DIM_ALPHA="$DIM_ALPHA" RADIUS="$RADIUS" FEATHER="$FEATHER" \
BOX_LEFT="$BOX_LEFT" BOX_TOP="$BOX_TOP" \
BOX_RIGHT="$BOX_RIGHT" BOX_BOTTOM="$(awk -v t="$BOX_TOP" -v h="$BOX_HEIGHT" 'BEGIN { print t+h }')" \
OUTPUT_PNG="$SPOTLIGHT_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    sys.exit("text_spotlight: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["CANVAS_W"]); H = int(os.environ["CANVAS_H"])
DIM = int(os.environ["DIM_ALPHA"])
R = int(os.environ["RADIUS"]); F = int(os.environ["FEATHER"])
box = (
  int(os.environ["BOX_LEFT"]),
  int(os.environ["BOX_TOP"]),
  int(os.environ["BOX_RIGHT"]),
  int(os.environ["BOX_BOTTOM"]),
)
out = os.environ["OUTPUT_PNG"]

alpha = Image.new("L", (W, H), 255)
ImageDraw.Draw(alpha).rounded_rectangle(box, radius=R, fill=0)
alpha = alpha.filter(ImageFilter.GaussianBlur(radius=F)).point(lambda v: int(v * DIM / 255))
black = Image.new("RGB", (W, H), (0, 0, 0))
Image.merge("RGBA", (*black.split(), alpha)).save(out)
PYEOF

# Filter graph: black canvas + article overlay panning down + spotlight overlay on hold.
ffmpeg -y -loglevel error \
  -f lavfi -t "$TOTAL_DUR" -i "color=c=black:s=${CANVAS_W}x${CANVAS_H}:r=${FPS}" \
  -loop 1 -t "$TOTAL_DUR" -i "$SCALED_PNG" \
  -loop 1 -t "$TOTAL_DUR" -i "$SPOTLIGHT_PNG" \
  -filter_complex "\
[0:v][1:v]overlay=${IMAGE_X}:'if(lt(t\,${PAN_DUR}), -${PAN_END_Y}*t/${PAN_DUR}, -${PAN_END_Y})':shortest=1[scroll];\
[2:v]format=rgba,fade=in:st=${PAN_DUR}:d=${FADE}:alpha=1[sp];\
[scroll][sp]overlay=0:0:enable='gte(t\,${PAN_DUR})':shortest=1[v]" \
  -map "[v]" -t "$TOTAL_DUR" -r "$FPS" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart \
  "$OUTPUT"

echo "text_spotlight: ${OUTPUT} (${TOTAL_DUR}s; pan ${PAN_DUR}s + hold ${HOLD_DUR}s; target at canvas y=${BOX_TOP}+${BOX_HEIGHT}px)" >&2
