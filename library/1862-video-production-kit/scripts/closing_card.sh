#!/usr/bin/env bash
# closing_card.sh — documentary closing title ("锁版" / locked plate).
# Renders a primary title plus an optional secondary subtitle over either a
# solid-black or image backdrop; the entire frame slowly fades in from
# black and is then held with no internal motion.
#
# Different from title_card.sh: that one is an opener — title fades and
# grows, background pans. This one is a closer — whole frame fades up and
# holds. No zoom, no Ken Burns motion. Quieter, conclusive.
#
# Usage:
#   closing_card.sh MAIN_TEXT SUB_TEXT OUTPUT [DURATION_SEC] [RESOLUTION] [FPS] [BACKGROUND] [POSITION] [STYLE]
#
# MAIN_TEXT:    large primary title (literal text or @path/to/file.txt)
# SUB_TEXT:     small secondary subtitle (literal text, "" for none, or @file)
# OUTPUT:       mp4 path
# DURATION_SEC: default 5  (closing cards breathe; limit to ~5s)
# RESOLUTION:   default 1920x1080
# FPS:          default 30
# BACKGROUND:   optional path to an image used as the backdrop. Scaled and
#               padded to fit the canvas (composition preserved). Darkened
#               so the title stays dominant. Omit or pass "black" for a
#               solid-black backdrop.
# POSITION:     top | center (default) | lower | bottom — where the title
#               block sits vertically. `lower` is middle-lower (~65% from
#               top), useful when the image carries the upper composition.
# STYLE:        fade-up (default) | image-reveal
#                 fade-up:       the whole composited frame fades in from
#                                black over 1.5s and is then held. Quiet,
#                                conclusive — "锁版".
#                 image-reveal:  image plays at full brightness, then
#                                dims toward background; the title fades
#                                in and scales from 0.6x to 1.0x at the
#                                configured POSITION, then holds. Use this
#                                when the image is the centerpiece and
#                                you want the title to emerge from it.
#
# Override fonts via env vars:
#   TITLE_FONT  primary font path (default Songti)
#   SUB_FONT    subtitle font path (default = TITLE_FONT)
#
# Examples:
#   closing_card.sh "镜像" "MIRRORED IMAGES" tmp/end.mp4
#   closing_card.sh "镜像" "MIRRORED IMAGES" tmp/end.mp4 5 1920x1080 30 \
#     assets_sample/images/6_MirroredImage.png lower image-reveal

set -euo pipefail

usage() {
  sed -n '2,42p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage

MAIN_ARG="$1"
SUB_ARG="$2"
OUTPUT="$3"
DURATION="${4:-5}"
RESOLUTION="${5:-1920x1080}"
FPS="${6:-30}"
BACKGROUND="${7:-}"
POSITION="${8:-center}"
STYLE="${9:-fade-up}"

case "$STYLE" in
  fade-up|image-reveal) ;;
  *) echo "closing_card: unknown STYLE '$STYLE' (use fade-up|image-reveal)" >&2; exit 2 ;;
esac
case "$POSITION" in
  top|center|lower|bottom) ;;
  *) echo "closing_card: unknown POSITION '$POSITION' (use top|center|lower|bottom)" >&2; exit 2 ;;
esac

WIDTH="${RESOLUTION%x*}"
HEIGHT="${RESOLUTION#*x}"
FRAMES=$(awk -v d="$DURATION" -v f="$FPS" 'BEGIN { printf "%d", d * f }')

MAIN_FONT_PATH="${TITLE_FONT:-/System/Library/Fonts/Supplemental/Songti.ttc}"
SUB_FONT_PATH="${SUB_FONT:-$MAIN_FONT_PATH}"
[[ -f "$MAIN_FONT_PATH" ]] || { echo "closing_card: font not found: $MAIN_FONT_PATH" >&2; exit 1; }
[[ -f "$SUB_FONT_PATH"  ]] || { echo "closing_card: subtitle font not found: $SUB_FONT_PATH" >&2; exit 1; }

resolve_text() {
  local arg="$1"
  if [[ "$arg" == @* ]]; then
    local f="${arg#@}"
    [[ -f "$f" ]] || { echo "closing_card: text file not found: $f" >&2; exit 1; }
    cat "$f"
  else
    printf "%s" "$arg"
  fi
}
MAIN_TEXT="$(resolve_text "$MAIN_ARG")"
SUB_TEXT="$(resolve_text "$SUB_ARG")"

# Render the title plate at 2× output resolution.
RENDER_W=$((WIDTH * 2))
RENDER_H=$((HEIGHT * 2))
MAIN_FS=$((240 * 2))   # 240pt at 1×
SUB_FS=$(( 56 * 2))    # 56pt at 1×

OUTPUT_DIR="$(dirname "$OUTPUT")"
OUTPUT_STEM="$(basename "${OUTPUT%.*}")"
TITLE_PNG="${OUTPUT_DIR}/${OUTPUT_STEM}.closing.png"
mkdir -p "$OUTPUT_DIR"

MAIN_TEXT="$MAIN_TEXT" SUB_TEXT="$SUB_TEXT" \
W="$RENDER_W" H="$RENDER_H" \
MAIN_FS="$MAIN_FS" SUB_FS="$SUB_FS" \
MAIN_FONT="$MAIN_FONT_PATH" SUB_FONT="$SUB_FONT_PATH" \
POSITION="$POSITION" OUT="$TITLE_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
except ImportError:
    sys.exit("closing_card: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"])
H = int(os.environ["H"])
MAIN = os.environ["MAIN_TEXT"]
SUB  = os.environ["SUB_TEXT"]
MAIN_FS = int(os.environ["MAIN_FS"])
SUB_FS  = int(os.environ["SUB_FS"])
MAIN_FONT = os.environ["MAIN_FONT"]
SUB_FONT  = os.environ["SUB_FONT"]
POSITION  = os.environ["POSITION"]
OUT = os.environ["OUT"]

main_font = ImageFont.truetype(MAIN_FONT, MAIN_FS)
sub_font  = ImageFont.truetype(SUB_FONT,  SUB_FS) if SUB else None

measurer = ImageDraw.Draw(Image.new("RGBA", (W, H)))
main_bbox = measurer.textbbox((0, 0), MAIN, font=main_font)
mw, mh = main_bbox[2] - main_bbox[0], main_bbox[3] - main_bbox[1]

if SUB:
    sub_bbox = measurer.textbbox((0, 0), SUB, font=sub_font)
    sw, sh = sub_bbox[2] - sub_bbox[0], sub_bbox[3] - sub_bbox[1]
    gap = MAIN_FS // 6     # ~40px at 240pt rendered, ~20 at output 1x
    block_h = mh + gap + sh
else:
    sub_bbox = (0, 0, 0, 0)
    sw = sh = 0
    gap = 0
    block_h = mh

# Vertical anchor of the title block.
if POSITION == "top":
    block_top = int(H * 0.12)
elif POSITION == "lower":
    # Middle-lower: center of block sits at ~65% of canvas height.
    block_top = int(H * 0.65) - block_h // 2
elif POSITION == "bottom":
    block_top = H - block_h - int(H * 0.12)
elif POSITION == "center":
    block_top = (H - block_h) // 2
else:
    sys.exit(f"closing_card: unknown POSITION '{POSITION}' (use top|center|lower|bottom)")

# Glow layer: blurred white at partial alpha for both main and sub.
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gdraw = ImageDraw.Draw(glow)
main_x = (W - mw) // 2 - main_bbox[0]
main_y = block_top - main_bbox[1]
gdraw.text((main_x, main_y), MAIN, font=main_font, fill=(255, 255, 255, 110))
if SUB:
    sub_x = (W - sw) // 2 - sub_bbox[0]
    sub_y = block_top + mh + gap - sub_bbox[1]
    gdraw.text((sub_x, sub_y), SUB, font=sub_font, fill=(255, 255, 255, 90))
glow = glow.filter(ImageFilter.GaussianBlur(radius=max(10, MAIN_FS // 24)))

# Sharp layer: opaque white text.
sharp = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sdraw = ImageDraw.Draw(sharp)
sdraw.text((main_x, main_y), MAIN, font=main_font, fill=(255, 255, 255, 255))
if SUB:
    sdraw.text((sub_x, sub_y), SUB, font=sub_font, fill=(235, 235, 235, 255))

combined = Image.alpha_composite(glow, sharp)
combined.save(OUT)
PYEOF

# Compose the video. Two style branches:
#   - fade-up:      title PNG scaled to canvas size, overlaid on (optionally
#                   darkened) bg, then the whole frame fades up from black.
#   - image-reveal: bg dims via time-varying eq (brightness 0 -> -0.5,
#                   saturation 1 -> 0.6) over t=[0.2D, 0.5D]; title PNG
#                   scales 0.6× -> 1.0× and alpha-fades 0 -> 1 over
#                   t=[0.3D, 0.7D]; final state holds to D.
TITLE_OVERLAY="overlay=(W-w)/2:(H-h)/2:format=auto:shortest=1"

# closing_card produces no narration ("旁白：—"), but downstream tools like
# crossfade.sh expect every chained clip to carry an audio stream. We render
# video-only here and then mux a silent stereo AAC track in a final pass.
VIDEO_ONLY_TMP="${OUTPUT}.video-only.mp4"
trap 'rm -f "$VIDEO_ONLY_TMP"' EXIT
ORIGINAL_OUTPUT="$OUTPUT"
OUTPUT="$VIDEO_ONLY_TMP"

if [[ "$STYLE" == "fade-up" ]]; then
  WHOLE_FADE="fade=in:st=0:d=1.5"
  if [[ -z "$BACKGROUND" || "$BACKGROUND" == "black" ]]; then
    ffmpeg -y \
      -f lavfi -t "$DURATION" -i "color=c=black:s=${WIDTH}x${HEIGHT}:r=${FPS}" \
      -loop 1 -framerate "$FPS" -i "$TITLE_PNG" \
      -filter_complex \
"[1]format=rgba,scale=${WIDTH}:${HEIGHT}[txt];\
[0:v][txt]${TITLE_OVERLAY},${WHOLE_FADE},format=yuv420p[out]" \
      -map "[out]" \
      -c:v libx264 -preset medium -crf 18 \
      -t "$DURATION" -movflags +faststart \
      "$OUTPUT"
  else
    [[ -f "$BACKGROUND" ]] || { echo "closing_card: background not found: $BACKGROUND" >&2; exit 1; }
    ffmpeg -y \
      -loop 1 -framerate "$FPS" -i "$BACKGROUND" \
      -loop 1 -framerate "$FPS" -i "$TITLE_PNG" \
      -filter_complex \
"[0:v]scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=decrease,\
pad=${WIDTH}:${HEIGHT}:(ow-iw)/2:(oh-ih)/2:black,\
eq=brightness=-0.30:saturation=0.6[bg];\
[1]format=rgba,scale=${WIDTH}:${HEIGHT}[txt];\
[bg][txt]${TITLE_OVERLAY},${WHOLE_FADE},format=yuv420p[out]" \
      -map "[out]" \
      -c:v libx264 -preset medium -crf 18 \
      -t "$DURATION" -movflags +faststart \
      "$OUTPUT"
  fi
else
  # STYLE=image-reveal. Compute time anchors as fractions of duration.
  DIM_START=$(awk -v d="$DURATION" 'BEGIN{printf "%.3f", d*0.20}')
  DIM_END=$(awk   -v d="$DURATION" 'BEGIN{printf "%.3f", d*0.50}')
  DIM_DUR=$(awk   -v d="$DURATION" 'BEGIN{printf "%.3f", d*0.30}')
  TEXT_START=$(awk -v d="$DURATION" 'BEGIN{printf "%.3f", d*0.30}')
  TEXT_DUR=$(awk   -v d="$DURATION" 'BEGIN{printf "%.3f", d*0.40}')

  # Brightness ramp: 0 -> -0.5 over [DIM_START, DIM_END], then held.
  BR_EXPR="if(lt(t,${DIM_START}),0,if(lt(t,${DIM_END}),-0.5*(t-${DIM_START})/${DIM_DUR},-0.5))"
  # Saturation ramp: 1 -> 0.6 over the same window.
  SAT_EXPR="if(lt(t,${DIM_START}),1,if(lt(t,${DIM_END}),1-0.4*(t-${DIM_START})/${DIM_DUR},0.6))"
  # Title scale: 0.3 -> 0.5 of rendered canvas = 0.6× -> 1.0× of natural,
  # clamped to [0.3, 0.5] outside the animation window.
  TITLE_SCALE_EXPR="iw*(0.3+0.2*max(0,min(1,(t-${TEXT_START})/${TEXT_DUR})))"

  if [[ -z "$BACKGROUND" || "$BACKGROUND" == "black" ]]; then
    # No image to dim — just black bg with text reveal animation.
    ffmpeg -y \
      -f lavfi -t "$DURATION" -i "color=c=black:s=${WIDTH}x${HEIGHT}:r=${FPS}" \
      -loop 1 -framerate "$FPS" -i "$TITLE_PNG" \
      -filter_complex \
"[1]format=rgba,scale=w='${TITLE_SCALE_EXPR}':h=-1:eval=frame:flags=lanczos,\
fade=in:st=${TEXT_START}:d=${TEXT_DUR}:alpha=1[txt];\
[0:v][txt]${TITLE_OVERLAY},format=yuv420p[out]" \
      -map "[out]" \
      -c:v libx264 -preset medium -crf 18 \
      -t "$DURATION" -movflags +faststart \
      "$OUTPUT"
  else
    [[ -f "$BACKGROUND" ]] || { echo "closing_card: background not found: $BACKGROUND" >&2; exit 1; }
    ffmpeg -y \
      -loop 1 -framerate "$FPS" -i "$BACKGROUND" \
      -loop 1 -framerate "$FPS" -i "$TITLE_PNG" \
      -filter_complex \
"[0:v]scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=decrease,\
pad=${WIDTH}:${HEIGHT}:(ow-iw)/2:(oh-ih)/2:black,\
eq=brightness='${BR_EXPR}':saturation='${SAT_EXPR}':eval=frame[bg];\
[1]format=rgba,scale=w='${TITLE_SCALE_EXPR}':h=-1:eval=frame:flags=lanczos,\
fade=in:st=${TEXT_START}:d=${TEXT_DUR}:alpha=1[txt];\
[bg][txt]${TITLE_OVERLAY},format=yuv420p[out]" \
      -map "[out]" \
      -c:v libx264 -preset medium -crf 18 \
      -t "$DURATION" -movflags +faststart \
      "$OUTPUT"
  fi
fi

# Final pass: mux a silent stereo AAC track so downstream chaining
# (crossfade.sh, etc.) finds the audio stream it expects.
ffmpeg -y -i "$VIDEO_ONLY_TMP" \
  -f lavfi -t "$DURATION" -i "anullsrc=channel_layout=stereo:sample_rate=44100" \
  -map 0:v -map 1:a \
  -c:v copy -c:a aac -b:a 192k \
  -shortest -movflags +faststart \
  "$ORIGINAL_OUTPUT"
