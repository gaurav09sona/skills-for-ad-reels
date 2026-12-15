#!/usr/bin/env bash
# spotlight.sh — burn a feathered spotlight onto a clip during a time
# window: the surrounding area dims, a rounded-rect region stays at full
# brightness, soft gaussian edges between.
#
# Documentary use cases: highlight a person in a group photo, a paragraph
# on an A4 document, a region on a map, a corner of a newspaper page. Works
# on any video clip — held still, panning, or full-motion — as long as the
# target region's canvas coordinates don't change during the spotlight
# window. (For a region that needs to follow motion, mask via a custom
# filter graph or composite a per-frame mask.)
#
# Output keeps input audio (stream-copied).
#
# Usage:
#   spotlight.sh INPUT OUTPUT START END BOX_LEFT BOX_TOP BOX_RIGHT BOX_BOTTOM
#
# START / END:                seconds from clip start (decimal ok: 4.2, 12.75).
# BOX_LEFT/TOP/RIGHT/BOTTOM:  spotlight rectangle in canvas pixel coords.
#                             The rect is in canvas/output space — measure
#                             from a rendered frame, not from the source
#                             image dimensions.
#
# Tunables via env vars:
#   DIM_ALPHA=220   surround darkness (0–255). 160 is subtle; 220 lands cleanly.
#   FEATHER=22      gaussian blur radius on the spotlight's edge mask (px).
#   RADIUS=28       rounded-rect corner radius (px). Set to 0 for sharp corners.
#   FADE=0.5        seconds of fade-in at START and fade-out at END.
#
# Examples:
#   spotlight.sh held.mp4 out.mp4 3 8 615 375 1305 650
#   FEATHER=30 DIM_ALPHA=240 spotlight.sh in.mp4 out.mp4 2 7 200 100 800 500
#   RADIUS=0 spotlight.sh map.mp4 out.mp4 5 10 800 200 1500 700  # sharp rect
#
# Tip: for the "slow pan through a long text column, then spotlight a paragraph"
# pattern, see text_spotlight.sh — it builds the pan and the spotlight in one
# pass with the target paragraph specified in SOURCE coords.

set -euo pipefail

usage() {
  sed -n '2,36p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 8 ]] || usage

INPUT="$1"
OUTPUT="$2"
START="$3"
END="$4"
BOX_LEFT="$5"
BOX_TOP="$6"
BOX_RIGHT="$7"
BOX_BOTTOM="$8"

DIM_ALPHA="${DIM_ALPHA:-220}"
FEATHER="${FEATHER:-22}"
RADIUS="${RADIUS:-28}"
FADE="${FADE:-0.5}"

[[ -f "$INPUT" ]] || { echo "spotlight: input not found: $INPUT" >&2; exit 1; }

ok=$(awk -v s="$START" -v e="$END" 'BEGIN { print (e > s) ? 1 : 0 }')
[[ "$ok" == "1" ]] || { echo "spotlight: END ($END) must be > START ($START)" >&2; exit 1; }

# Box sanity
ok_box=$(awk -v l="$BOX_LEFT" -v r="$BOX_RIGHT" -v t="$BOX_TOP" -v b="$BOX_BOTTOM" \
  'BEGIN { print (r > l && b > t) ? 1 : 0 }')
[[ "$ok_box" == "1" ]] || { echo "spotlight: invalid box (need RIGHT>LEFT and BOTTOM>TOP)" >&2; exit 1; }

IFS=',' read -r W H FPS < <(ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$INPUT")

OUTPUT_DIR="$(dirname "$OUTPUT")"
STEM="$(basename "${OUTPUT%.*}")"
PLATE_PNG="${OUTPUT_DIR}/${STEM}.spotlight.png"
mkdir -p "$OUTPUT_DIR"

# Generate the spotlight mask: black RGBA everywhere except the target
# rectangle (transparent), with the edges feathered by a gaussian blur so
# the dim-to-bright transition reads as light, not a hard rectangle.
W="$W" H="$H" \
DIM_ALPHA="$DIM_ALPHA" RADIUS="$RADIUS" FEATHER="$FEATHER" \
BOX_LEFT="$BOX_LEFT" BOX_TOP="$BOX_TOP" \
BOX_RIGHT="$BOX_RIGHT" BOX_BOTTOM="$BOX_BOTTOM" \
OUTPUT_PNG="$PLATE_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    sys.exit("spotlight: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"]); H = int(os.environ["H"])
DIM = int(os.environ["DIM_ALPHA"])
R = int(os.environ["RADIUS"]); F = int(os.environ["FEATHER"])
box = (
  int(os.environ["BOX_LEFT"]),
  int(os.environ["BOX_TOP"]),
  int(os.environ["BOX_RIGHT"]),
  int(os.environ["BOX_BOTTOM"]),
)
out = os.environ["OUTPUT_PNG"]

# Start fully dim; cut out the rect (alpha=0 inside, alpha=255 outside).
alpha = Image.new("L", (W, H), 255)
if R > 0:
    ImageDraw.Draw(alpha).rounded_rectangle(box, radius=R, fill=0)
else:
    ImageDraw.Draw(alpha).rectangle(box, fill=0)
# Feather the edge.
if F > 0:
    alpha = alpha.filter(ImageFilter.GaussianBlur(radius=F))
# Scale alpha to DIM_ALPHA max (so dim is DIM_ALPHA, not 255).
alpha = alpha.point(lambda v: int(v * DIM / 255))
black = Image.new("RGB", (W, H), (0, 0, 0))
Image.merge("RGBA", (*black.split(), alpha)).save(out)
PYEOF

FADE_OUT_ST=$(awk -v e="$END" -v f="$FADE" 'BEGIN { printf "%.3f", e - f }')

ffmpeg -y -loglevel error \
  -i "$INPUT" \
  -loop 1 -framerate "${FPS%%/*}" -t "$END" -i "$PLATE_PNG" \
  -filter_complex "[1:v]format=rgba,fade=in:st=${START}:d=${FADE}:alpha=1,fade=out:st=${FADE_OUT_ST}:d=${FADE}:alpha=1[sp];[0:v][sp]overlay=0:0:format=auto:shortest=1[v]" \
  -map "[v]" -map "0:a?" -c:a copy \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -movflags +faststart \
  "$OUTPUT"

echo "spotlight: $OUTPUT (window ${START}-${END}s; rect ${BOX_LEFT},${BOX_TOP} → ${BOX_RIGHT},${BOX_BOTTOM}; plate at ${PLATE_PNG})" >&2
