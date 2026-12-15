#!/usr/bin/env bash
# scale_canvas.sh — normalize a clip to a target resolution and frame rate.
#
# crossfade.sh assumes every input clip shares dimensions / fps / pixel
# format. When a source clip (e.g. an extracted film section at a non-target
# AR or fps) joins a chain of native-rendered Ken Burns clips, the chain
# either fails or produces stretched / interpolated output. Run this first
# to bring outliers onto the canvas.
#
# Usage:
#   scale_canvas.sh INPUT OUTPUT [RESOLUTION] [FPS] [FIT]
#
# RESOLUTION: default 1920x1080.
# FPS:        default 30. Uses the fps= filter to honestly resample
#             (duplicate / drop frames), not just relabel the timebase.
# FIT:        letterbox (default) — preserve source AR, add black bars.
#             cover                — fill canvas by cropping overflow.
#             pad-blur             — fill bars with a blurred + darkened
#                                    copy of the source. The documentary
#                                    treatment, same trick as ken_burns.sh.
#
# Env:
#   WINDOW_H=756   Window the source to this pixel HEIGHT (centered) instead of
#                  filling the canvas — for a very-low-res clip you don't want
#                  magnified full-frame (a 320x240 newsreel to full 1080 is a
#                  4.5x blow-up; windowing to ~70% keeps it small and less soft).
#                  The video equivalent of lowres_frame.sh's inset for stills.
#                  Applies to letterbox (black surround) and pad-blur (blurred
#                  surround); ignored for cover. See references/low-res-sources.md.
#
# Audio passes through and is re-encoded to AAC 192k for consistency with
# the rest of the kit.
#
# Examples:
#   scale_canvas.sh raw.mp4 tmp/normalized.mp4
#   scale_canvas.sh film.mp4 tmp/film_1080p.mp4 1920x1080 30 pad-blur
#   scale_canvas.sh vertical.mp4 tmp/landscape.mp4 1920x1080 30 cover
#   WINDOW_H=756 scale_canvas.sh news.ogv tmp/windowed.mp4 1920x1080 30 pad-blur

set -euo pipefail

usage() {
  sed -n '2,31p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 2 ]] || usage

INPUT="$1"
OUTPUT="$2"
RESOLUTION="${3:-1920x1080}"
FPS="${4:-30}"
FIT="${5:-letterbox}"
WINDOW_H="${WINDOW_H:-}"

[[ -f "$INPUT" ]] || { echo "scale_canvas: input not found: $INPUT" >&2; exit 1; }

W="${RESOLUTION%x*}"
H="${RESOLUTION#*x}"

# Foreground scale: full-fit by default, or windowed to WINDOW_H (centered) when set.
if [[ -n "$WINDOW_H" ]]; then
  MAIN_SCALE="scale=-2:${WINDOW_H}:flags=lanczos"
  [[ "$FIT" == "cover" ]] && echo "scale_canvas: WINDOW_H ignored with fit=cover" >&2
else
  MAIN_SCALE="scale=${W}:${H}:force_original_aspect_ratio=decrease:flags=lanczos"
fi

case "$FIT" in
  letterbox)
    VFILTER="${MAIN_SCALE},\
pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2:black,\
fps=${FPS},format=yuv420p"
    ;;
  cover)
    VFILTER="scale=${W}:${H}:force_original_aspect_ratio=increase:flags=lanczos,\
crop=${W}:${H},fps=${FPS},format=yuv420p"
    ;;
  pad-blur)
    VFILTER=""
    ;;
  *)
    echo "scale_canvas: unknown FIT '$FIT' (use letterbox|cover|pad-blur)" >&2
    exit 2
    ;;
esac

mkdir -p "$(dirname "$OUTPUT")"

if [[ "$FIT" == "pad-blur" ]]; then
  # Split: one branch scales up + center-crops to fill the canvas, then
  # boxblurs + darkens to form the background. The other branch
  # letterbox-scales the source into the canvas at native AR. Overlay
  # main on background, centered.
  ffmpeg -y -i "$INPUT" \
    -filter_complex \
"[0:v]split=2[mainsrc][bgsrc];\
[bgsrc]scale=${W}:${H}:force_original_aspect_ratio=increase:flags=lanczos,crop=${W}:${H},boxblur=20:3,eq=brightness=-0.15[bg];\
[mainsrc]${MAIN_SCALE}[main];\
[bg][main]overlay=(W-w)/2:(H-h)/2,fps=${FPS},format=yuv420p[out]" \
    -map "[out]" -map "0:a?" \
    -c:v libx264 -preset medium -crf 18 \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$OUTPUT"
else
  ffmpeg -y -i "$INPUT" \
    -vf "$VFILTER" \
    -map 0:v -map "0:a?" \
    -c:v libx264 -preset medium -crf 18 \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$OUTPUT"
fi

echo "scale_canvas: $(basename "$INPUT") -> ${W}x${H}@${FPS}, fit=${FIT}" >&2
