#!/usr/bin/env bash
# split_screen.sh — render two sources side-by-side, each filling its half.
#
# Each side may be an image or a video. Images are looped to DURATION;
# videos play through, trimmed to DURATION (or to the shorter side's
# length if DURATION is auto).
#
# Usage:
#   split_screen.sh LEFT RIGHT OUTPUT [DURATION] [RESOLUTION] [FPS] [GUTTER_PX] [FIT]
#
# DURATION:   seconds, or "auto" (default — uses shortest video input, or
#             5s if both inputs are images).
# RESOLUTION: default 1920x1080.
# FPS:        default 30.
# GUTTER_PX:  width of the black seam between panels. Default 8. Use 0 for
#             touching halves.
# FIT:        cover (default) — each panel center-cropped to fill its half.
#             contain         — each panel letterboxed to its half (preserves
#                               every pixel, adds bars within the half).
#
# A silent stereo audio track is laid down so the output keeps the kit's
# "audio length == video length" invariant. Add narration on top with
# audio_attach.sh.
#
# Examples:
#   split_screen.sh a.jpg b.jpg tmp/split.mp4 6
#   split_screen.sh left.mp4 right.jpg tmp/split.mp4 8 1920x1080 30 12 contain

set -euo pipefail

usage() {
  sed -n '2,24p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage

LEFT="$1"
RIGHT="$2"
OUTPUT="$3"
DURATION="${4:-auto}"
RESOLUTION="${5:-1920x1080}"
FPS="${6:-30}"
GUTTER_PX="${7:-8}"
FIT="${8:-cover}"

[[ -f "$LEFT" ]]  || { echo "split_screen: left not found: $LEFT"   >&2; exit 1; }
[[ -f "$RIGHT" ]] || { echo "split_screen: right not found: $RIGHT" >&2; exit 1; }

case "$FIT" in
  cover|contain) ;;
  *) echo "split_screen: unknown FIT '$FIT' (use cover|contain)" >&2; exit 2 ;;
esac

W="${RESOLUTION%x*}"
H="${RESOLUTION#*x}"
PANEL_W=$(( (W - GUTTER_PX) / 2 ))

is_image() {
  # bash 3.2 (macOS default) lacks ${var,,}; downcase via tr.
  local ext
  ext="$(printf '%s' "${1##*.}" | tr '[:upper:]' '[:lower:]')"
  case "$ext" in
    jpg|jpeg|png|webp|bmp|tif|tiff) return 0 ;;
    *) return 1 ;;
  esac
}

probe_duration() {
  ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"
}

if [[ "$DURATION" == "auto" ]]; then
  L_IMG=0; R_IMG=0
  is_image "$LEFT"  && L_IMG=1
  is_image "$RIGHT" && R_IMG=1
  if [[ "$L_IMG" == 1 && "$R_IMG" == 1 ]]; then
    DURATION=5
  else
    LD="1e9"; RD="1e9"
    [[ "$L_IMG" == 0 ]] && LD=$(probe_duration "$LEFT")
    [[ "$R_IMG" == 0 ]] && RD=$(probe_duration "$RIGHT")
    DURATION=$(awk -v l="$LD" -v r="$RD" 'BEGIN { d = (l < r) ? l : r; printf "%.3f", d }')
  fi
fi

mkdir -p "$(dirname "$OUTPUT")"

left_input_flags=()
if is_image "$LEFT"; then
  left_input_flags=(-loop 1 -framerate "$FPS" -t "$DURATION" -i "$LEFT")
else
  left_input_flags=(-t "$DURATION" -i "$LEFT")
fi

right_input_flags=()
if is_image "$RIGHT"; then
  right_input_flags=(-loop 1 -framerate "$FPS" -t "$DURATION" -i "$RIGHT")
else
  right_input_flags=(-t "$DURATION" -i "$RIGHT")
fi

case "$FIT" in
  cover)
    PANEL_FILTER="scale=${PANEL_W}:${H}:force_original_aspect_ratio=increase:flags=lanczos,crop=${PANEL_W}:${H}"
    ;;
  contain)
    PANEL_FILTER="scale=${PANEL_W}:${H}:force_original_aspect_ratio=decrease:flags=lanczos,pad=${PANEL_W}:${H}:(ow-iw)/2:(oh-ih)/2:black"
    ;;
esac

# Composition: a black W×H base, then left panel at x=0 and right panel
# at x=PANEL_W+GUTTER. The gap between them stays black = the gutter.
# Input 0 is the silent audio source; inputs 1/2 are the visual panels.
RIGHT_X=$(( PANEL_W + GUTTER_PX ))

ffmpeg -y \
  -f lavfi -i "anullsrc=channel_layout=stereo:sample_rate=48000" \
  "${left_input_flags[@]}" \
  "${right_input_flags[@]}" \
  -filter_complex \
"color=c=black:s=${W}x${H}:r=${FPS}:d=${DURATION}[bg];\
[1:v]${PANEL_FILTER},fps=${FPS}[lp];\
[2:v]${PANEL_FILTER},fps=${FPS}[rp];\
[bg][lp]overlay=0:0:shortest=1[bg1];\
[bg1][rp]overlay=${RIGHT_X}:0:shortest=1,format=yuv420p[vout];\
[0:a]atrim=duration=${DURATION},asetpts=PTS-STARTPTS[aout]" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -preset medium -crf 18 \
  -c:a aac -b:a 192k \
  -t "$DURATION" -movflags +faststart \
  "$OUTPUT"

echo "split_screen: ${W}x${H} (${PANEL_W}+${GUTTER_PX}+${PANEL_W}), ${DURATION}s, fit=${FIT}" >&2
