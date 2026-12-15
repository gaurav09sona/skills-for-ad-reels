#!/usr/bin/env bash
# title_card.sh — animated title card: large centered text on black,
# fades in and slowly grows over the clip duration. White glow halo behind
# the sharp glyphs adds documentary polish without being motion-graphics
# flashy. Pair with audio_attach.sh to add a narration line.
#
# Usage:
#   title_card.sh TEXT OUTPUT [DURATION_SEC] [RESOLUTION] [FPS] [FONT_SIZE] [BACKGROUND]
#
# TEXT:         literal text, or @path/to/file.txt
# DURATION_SEC: default 4
# RESOLUTION:   default 1920x1080
# FPS:          default 30
# FONT_SIZE:    default 96  (title-sized; bigger for short titles, smaller
#                            for long ones)
# BACKGROUND:   optional path to an image used as the title's backdrop.
#               When provided, the image is scaled to fill the canvas, gets a
#               slow Ken Burns pull-back (1.08x -> 1.0x) and is darkened so
#               the title remains the dominant element. Omit (or pass "black")
#               for the default solid-black background.
#
# Override the font with TITLE_FONT env var:
#   TITLE_FONT=/path/to/font.ttc title_card.sh ...
#
# Writes the rendered title plate as a sidecar OUTPUT_STEM.title.png
# (transparent RGBA, 2× the output resolution) so you can inspect or reuse.
#
# Examples:
#   title_card.sh "西方人眼中的中国形象，是什么？" tmp/0_title.mp4
#   title_card.sh @intro.txt tmp/title.mp4 5 1920x1080 30 84
#   title_card.sh "西方人眼中的中国形象，是什么？" tmp/0.mp4 4 1920x1080 30 96 \
#     assets_sample/images/VintageChinaMap.jpeg

set -euo pipefail

usage() {
  sed -n '2,30p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 2 ]] || usage

TEXT_ARG="$1"
OUTPUT="$2"
DURATION="${3:-4}"
RESOLUTION="${4:-1920x1080}"
FPS="${5:-30}"
FONT_SIZE="${6:-96}"
BACKGROUND="${7:-}"

WIDTH="${RESOLUTION%x*}"
HEIGHT="${RESOLUTION#*x}"

FONT_PATH="${TITLE_FONT:-/System/Library/Fonts/Supplemental/Songti.ttc}"
[[ -f "$FONT_PATH" ]] || { echo "title_card: font not found: $FONT_PATH" >&2; exit 1; }

# Resolve TEXT
if [[ "$TEXT_ARG" == @* ]]; then
  TEXT_FILE="${TEXT_ARG#@}"
  [[ -f "$TEXT_FILE" ]] || { echo "title_card: text file not found: $TEXT_FILE" >&2; exit 1; }
  TEXT_VAL="$(cat "$TEXT_FILE")"
else
  TEXT_VAL="$TEXT_ARG"
fi

# Render the title PNG at 2× output resolution so the scale-up animation
# downsamples instead of upsamples — keeps glyphs crisp throughout.
RENDER_W=$((WIDTH * 2))
RENDER_H=$((HEIGHT * 2))
RENDER_FS=$((FONT_SIZE * 2))

OUTPUT_DIR="$(dirname "$OUTPUT")"
OUTPUT_STEM="$(basename "${OUTPUT%.*}")"
TITLE_PNG="${OUTPUT_DIR}/${OUTPUT_STEM}.title.png"
mkdir -p "$OUTPUT_DIR"

TEXT="$TEXT_VAL" W="$RENDER_W" H="$RENDER_H" FS="$RENDER_FS" \
FONT_PATH="$FONT_PATH" OUT="$TITLE_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    sys.exit("title_card: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"])
H = int(os.environ["H"])
TEXT = os.environ["TEXT"]
FS = int(os.environ["FS"])
FONT_PATH = os.environ["FONT_PATH"]
OUT = os.environ["OUT"]

font = ImageFont.truetype(FONT_PATH, FS)

# Measure once so both glow and sharp layers position identically.
measurer = ImageDraw.Draw(Image.new("RGBA", (W, H)))
bbox = measurer.textbbox((0, 0), TEXT, font=font)
tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
tx = (W - tw) // 2 - bbox[0]
ty = (H - th) // 2 - bbox[1]

# Glow layer: white text at partial alpha, Gaussian-blurred to make a
# soft halo. The blur radius scales with font size so it reads the same
# at different resolutions.
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).text((tx, ty), TEXT, font=font, fill=(255, 255, 255, 130))
glow = glow.filter(ImageFilter.GaussianBlur(radius=max(8, FS // 16)))

# Sharp layer: opaque white text, no blur.
sharp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sharp).text((tx, ty), TEXT, font=font, fill=(255, 255, 255, 255))

# Composite glow underneath sharp.
combined = Image.alpha_composite(glow, sharp)
combined.save(OUT)
PYEOF

# Compose the video.
#
# Title branch (shared):
#   - Scale the title canvas (rendered at 2× output) from 0.425 -> 0.55 of
#     its own width = 0.85× -> 1.10× of the natural title size.
#   - Alpha-fade in over [0.2s, 0.8s] so the title appears smoothly.
#
# Background branch:
#   - black (default): a lavfi color source bounded by -t DURATION.
#   - image: scale to fill canvas (force_original_aspect_ratio=increase
#     + crop), slow zoompan pull-back (1.08x -> 1.0x), darken via
#     eq=brightness=-0.45:saturation=0.5 so the title stays dominant.
#
# Both branches overlay the title centered.

FRAMES=$(awk -v d="$DURATION" -v f="$FPS" 'BEGIN { printf "%d", d * f }')
TITLE_SCALE_EXPR="iw*(0.425+0.125*t/${DURATION})"
TITLE_FADE="fade=in:st=0.2:d=0.6:alpha=1"

if [[ -z "$BACKGROUND" || "$BACKGROUND" == "black" ]]; then
  ffmpeg -y \
    -f lavfi -t "$DURATION" -i "color=c=black:s=${WIDTH}x${HEIGHT}:r=${FPS}" \
    -loop 1 -framerate "$FPS" -i "$TITLE_PNG" \
    -f lavfi -t "$DURATION" -i "anullsrc=channel_layout=stereo:sample_rate=44100" \
    -filter_complex \
"[1]format=rgba,scale=w='${TITLE_SCALE_EXPR}':h=-1:eval=frame:flags=lanczos,${TITLE_FADE}[txt];\
[0:v][txt]overlay=(W-w)/2:(H-h)/2:format=auto:shortest=1,format=yuv420p[out]" \
    -map "[out]" -map "2:a" \
    -c:v libx264 -preset medium -crf 18 \
    -c:a aac -b:a 192k \
    -t "$DURATION" -movflags +faststart \
    "$OUTPUT"
else
  [[ -f "$BACKGROUND" ]] || { echo "title_card: background not found: $BACKGROUND" >&2; exit 1; }
  ffmpeg -y \
    -loop 1 -framerate "$FPS" -i "$BACKGROUND" \
    -loop 1 -framerate "$FPS" -i "$TITLE_PNG" \
    -f lavfi -t "$DURATION" -i "anullsrc=channel_layout=stereo:sample_rate=44100" \
    -filter_complex \
"[0:v]scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=increase,crop=${WIDTH}:${HEIGHT},\
zoompan=z='1.08-0.08*on/${FRAMES}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=${FRAMES}:s=${WIDTH}x${HEIGHT}:fps=${FPS},\
eq=brightness=-0.45:saturation=0.5[bg];\
[1]format=rgba,scale=w='${TITLE_SCALE_EXPR}':h=-1:eval=frame:flags=lanczos,${TITLE_FADE}[txt];\
[bg][txt]overlay=(W-w)/2:(H-h)/2:format=auto:shortest=1,format=yuv420p[out]" \
    -map "[out]" -map "2:a" \
    -c:v libx264 -preset medium -crf 18 \
    -c:a aac -b:a 192k \
    -t "$DURATION" -movflags +faststart \
    "$OUTPUT"
fi
