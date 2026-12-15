#!/usr/bin/env bash
# ken_burns.sh — animate a still image with a slow zoom or pan.
#
# Usage:
#   ken_burns.sh INPUT OUTPUT [DURATION_SEC] [DIRECTION] [RESOLUTION] [FPS] [FIT] [ZOOM]
#
# DIRECTION:
#   zoom-in              centered zoom-in (default)
#   zoom-out             centered zoom-out
#   zoom-in:fx,fy        zoom-in toward focal point (fx,fy in 0..1, source coords)
#   zoom-out:fx,fy       zoom-out away from focal point
#   pan-left | pan-right horizontal pan at fixed zoom
#   pan-up   | pan-down  vertical pan at fixed zoom — pan-up reveals the
#                        sky / top of the image (window starts at bottom,
#                        ends at top); pan-down is the reverse.
#   hold                 no animation — a still frame held for DURATION
#                        seconds at FPS. Use for held beats inside a chain
#                        so crossfade sees a clip of the right length
#                        instead of a tpad-extended trailer.
#
# DURATION_SEC: default 5
# RESOLUTION:   default 1920x1080
# FPS:          default 30
# FIT:          crop (default, centered) | crop-top | crop-bottom | pad | pad-blur
#               (matches source AR to target before zoompan; without this,
#                zoompan silently stretches every frame to fill s=WxH)
#               pad-blur fills the bars with a blurred+darkened copy of the
#               source — the documentary "blurred background" treatment for
#               portrait images into landscape video.
# ZOOM:         end-zoom multiplier (default 1.15). 1.15 = subtle documentary
#               feel; 1.3 = clear "push-in"; 1.5+ = aggressive punch-in.
#               Higher zoom also widens the active band for focal-point
#               targeting: at zoom Z, focal fx is meaningful in
#               [1/(2Z), 1-1/(2Z)]. Outside that band the crop window
#               clamps to the nearest image edge.
#
# Examples:
#   ken_burns.sh photo.jpg out.mp4
#   ken_burns.sh portrait.jpg out.mp4 6 zoom-in:0.23,0.25 1920x1080 30 crop-top
#   ken_burns.sh group.jpg out.mp4 6 zoom-in:0.5,0.4 1920x1080 30 crop 1.4
#   ken_burns.sh wide.jpg out.mp4 8 pan-right 1920x1080 30 pad

set -euo pipefail

usage() {
  sed -n '2,32p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 2 ]] || usage

INPUT="$1"
OUTPUT="$2"
DURATION="${3:-5}"
DIRECTION="${4:-zoom-in}"
RESOLUTION="${5:-1920x1080}"
FPS="${6:-30}"
FIT="${7:-crop}"
ZOOM_MAX="${8:-1.15}"

[[ -f "$INPUT" ]] || { echo "ken_burns: input not found: $INPUT" >&2; exit 1; }

# pad-blur builds a heavy filter graph (split → cover-scale → blur → overlay
# motion). At long durations on landscape canvases it can exhaust memory
# mid-encode (observed at 30s/1080p with portrait sources). Warn so the
# caller can shorten the clip or switch FIT to crop.
if [[ "${FIT:-crop}" == "pad-blur" ]] && \
   (( $(awk -v d="$DURATION" 'BEGIN{print (d>20)?1:0}') )); then
  echo "ken_burns: warning — pad-blur with DURATION=${DURATION}s is OOM-prone." >&2
  echo "  If the encoder gets Killed mid-frame, shorten the sub-clip or switch FIT to crop." >&2
fi

WIDTH="${RESOLUTION%x*}"
HEIGHT="${RESOLUTION#*x}"
FRAMES=$(awk -v d="$DURATION" -v f="$FPS" 'BEGIN { printf "%d", d * f }')

ZOOM_DELTA=$(awk "BEGIN{printf \"%.6f\", ${ZOOM_MAX}-1}")

# Pre-scale width before zoompan. Default 8000 suppresses pixel jitter on
# integer-rounded crop windows but blows up RAM on very tall portrait
# sources (a 1210x3487 stele becomes 8000x23052 ≈ 737 MB RGBA per buffer).
# Override with KB_PRESCALE_W for huge sources — 3000–4000 keeps quality
# acceptable.
PRESCALE_W="${KB_PRESCALE_W:-8000}"

# Parse DIRECTION for an optional :fx,fy focal-point suffix.
BASE_DIR="${DIRECTION%%:*}"
FOCAL=""
[[ "$DIRECTION" == *:* ]] && FOCAL="${DIRECTION#*:}"

centered_xy() {
  X_EXPR="iw/2-(iw/zoom/2)"
  Y_EXPR="ih/2-(ih/zoom/2)"
}

focal_xy() {
  # Smoothly blend the window's effective focal from image center (frame 0)
  # to (fx, fy) at the last frame, then clamp to keep the window inside the
  # image. A pure clamp on `iw*fx - iw/zoom/2` produces a visible "direction
  # change" when the clamp releases mid-clip; the lerp form fixes that and
  # delivers a single coherent camera move (drift + zoom) throughout.
  local fx="${FOCAL%,*}"
  local fy="${FOCAL#*,}"
  X_EXPR="max(0,min(iw-iw/zoom,iw*(0.5+(on/${FRAMES})*(${fx}-0.5))-iw/zoom/2))"
  Y_EXPR="max(0,min(ih-ih/zoom,ih*(0.5+(on/${FRAMES})*(${fy}-0.5))-ih/zoom/2))"
}

case "$BASE_DIR" in
  zoom-in)
    Z_EXPR="1+${ZOOM_DELTA}*on/${FRAMES}"
    if [[ -n "$FOCAL" ]]; then focal_xy; else centered_xy; fi
    ;;
  zoom-out)
    Z_EXPR="${ZOOM_MAX}-${ZOOM_DELTA}*on/${FRAMES}"
    if [[ -n "$FOCAL" ]]; then focal_xy; else centered_xy; fi
    ;;
  pan-left)
    Z_EXPR="${ZOOM_MAX}"
    X_EXPR="(iw-iw/zoom)*(1-on/${FRAMES})"
    Y_EXPR="ih/2-(ih/zoom/2)"
    ;;
  pan-right)
    Z_EXPR="${ZOOM_MAX}"
    X_EXPR="(iw-iw/zoom)*(on/${FRAMES})"
    Y_EXPR="ih/2-(ih/zoom/2)"
    ;;
  pan-up)
    # Window starts at bottom (y=ih-ih/zoom) and travels to top (y=0).
    Z_EXPR="${ZOOM_MAX}"
    X_EXPR="iw/2-(iw/zoom/2)"
    Y_EXPR="(ih-ih/zoom)*(1-on/${FRAMES})"
    ;;
  pan-down)
    Z_EXPR="${ZOOM_MAX}"
    X_EXPR="iw/2-(iw/zoom/2)"
    Y_EXPR="(ih-ih/zoom)*(on/${FRAMES})"
    ;;
  hold)
    # Pin zoom to 1.0 and recenter — produces a true still at native AR.
    Z_EXPR="1.0"
    X_EXPR="iw/2-(iw/zoom/2)"
    Y_EXPR="ih/2-(ih/zoom/2)"
    ;;
  *)
    echo "ken_burns: unknown direction '$DIRECTION'" >&2
    echo "  use zoom-in | zoom-out | zoom-in:fx,fy | zoom-out:fx,fy | pan-left | pan-right | pan-up | pan-down | hold" >&2
    exit 2
    ;;
esac

# AR-fit step: zoompan stretches its window to fill s=WxH, so source AR must
# match target AR first. Insert a crop or pad between scale and zoompan.
TAR="${WIDTH}/${HEIGHT}"
CROP_W="if(gt(iw/ih,${TAR}),ih*${TAR},iw)"
CROP_H="if(gt(iw/ih,${TAR}),ih,iw*${HEIGHT}/${WIDTH})"
case "$FIT" in
  crop)         FIT_FILTER="crop='${CROP_W}':'${CROP_H}':(iw-ow)/2:(ih-oh)/2" ;;
  crop-top)     FIT_FILTER="crop='${CROP_W}':'${CROP_H}':0:0" ;;
  crop-bottom)  FIT_FILTER="crop='${CROP_W}':'${CROP_H}':0:ih-oh" ;;
  pad)
    PAD_W="if(gt(iw/ih,${TAR}),iw,ih*${TAR})"
    PAD_H="if(gt(iw/ih,${TAR}),iw*${HEIGHT}/${WIDTH},ih)"
    FIT_FILTER="pad='${PAD_W}':'${PAD_H}':(ow-iw)/2:(oh-ih)/2:black"
    ;;
  pad-blur)
    FIT_FILTER=""   # handled by the dedicated filter graph below
    ;;
  *)
    echo "ken_burns: unknown FIT '$FIT' (use crop|crop-top|crop-bottom|pad|pad-blur)" >&2
    exit 2
    ;;
esac

# Pre-scale to 8000px wide with lanczos to suppress zoompan's pixel-jitter
# artifacts on integer-rounded crop windows.
if [[ "$FIT" == "pad-blur" ]]; then
  # Split the source: one branch is scaled to cover the target frame, then
  # heavily blurred and darkened to form the background; the other branch
  # carries the Ken Burns motion at the source's native aspect ratio,
  # overlaid centered on the blur. The result preserves the original image's
  # composition while filling the frame to the target AR.
  IFS=',' read -r SRC_W SRC_H < <(ffprobe -v error -select_streams v:0 \
    -show_entries stream=width,height -of csv=p=0 "$INPUT")

  # Compute the main-stream output size that preserves source AR and fits
  # inside the target. Even-rounded so libx264 is happy.
  read -r MAIN_W MAIN_H < <(awk -v sw="$SRC_W" -v sh="$SRC_H" -v tw="$WIDTH" -v th="$HEIGHT" \
    'BEGIN {
      src_ar = sw / sh
      tar_ar = tw / th
      if (src_ar < tar_ar) { h = th; w = int(th * src_ar / 2) * 2 }
      else                 { w = tw; h = int(tw / src_ar / 2) * 2 }
      print w, h
    }')

  FILTER="[0:v]split=2[mainsrc][bgsrc];\
[bgsrc]scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=increase,crop=${WIDTH}:${HEIGHT},boxblur=20:3,eq=brightness=-0.15[bg];\
[mainsrc]scale=${PRESCALE_W}:-2:flags=lanczos,zoompan=z='${Z_EXPR}':x='${X_EXPR}':y='${Y_EXPR}':d=${FRAMES}:s=${MAIN_W}x${MAIN_H}:fps=${FPS}[main];\
[bg][main]overlay=(W-w)/2:(H-h)/2:shortest=1,format=yuv420p"
else
  FILTER="scale=${PRESCALE_W}:-2:flags=lanczos,\
${FIT_FILTER},\
zoompan=z='${Z_EXPR}':x='${X_EXPR}':y='${Y_EXPR}':d=${FRAMES}:s=${WIDTH}x${HEIGHT}:fps=${FPS},\
format=yuv420p"
fi

ffmpeg -y -loop 1 -framerate "$FPS" -i "$INPUT" \
  -filter_complex "$FILTER" \
  -c:v libx264 -preset medium -crf 18 \
  -t "$DURATION" -movflags +faststart \
  "$OUTPUT"
