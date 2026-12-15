#!/usr/bin/env bash
# image_overlay.sh — float one or more images over a clip as rounded "cards",
# each in its own time window, sized either to a safe band or near-full-frame.
#
# The "brand the moment" pattern for vertical shorts: a phone clip from the
# stands, with the event logo / trophy laid over it. The clip's length and
# audio are untouched — images go ON the video, they don't extend it.
#
# Each image keeps its own background (and its own alpha, if it has one) and
# is drawn as a rounded card with a soft drop shadow — keying a background out
# makes logos vanish into a busy crowd. Aspect ratio is always preserved: a
# card is fitted (never stretched) into its box and centered there.
#
# Usage:
#   image_overlay.sh INPUT OUTPUT IMAGE_SPEC [IMAGE_SPEC ...]
#
#   IMAGE_SPEC = IMAGE[@START-END][:safe|:large]
#     @START-END  seconds the card is on screen; omit END ("@12-") to run to
#                 the clip end. Give a window on every spec or on none — with
#                 none, [START, END] below is split evenly in argument order.
#     :safe       (default) fit inside the safe band BAND_TOP..BAND_BOTTOM —
#                 the non-essential space (crowd, sky), leaving the story clear
#     :large      fit inside the whole frame minus LARGE_MARGIN on all four
#                 sides — big and bold, covers whatever is underneath
#   A card whose START equals the previous card's END crossfades into it
#   (XFADE); otherwise each card fades in and out on its own (FADE).
#
# Customize via env vars (pixel values are in the displayed — i.e.
# rotation-applied — frame; measure them from a rendered frame):
#   BAND_TOP=420      top of the safe band
#   BAND_BOTTOM=1040  bottom of the safe band
#   MARGIN_X=60       minimum left/right margin for a :safe card
#   LARGE_MARGIN=40   margin on all four sides for a :large card
#   RADIUS=28         card corner radius (0 = sharp corners)
#   SHADOW=1          soft drop shadow under each card (0 = none)
#   START=0, END=     window split evenly when no spec has @START-END
#                     (END defaults to the clip duration)
#   FADE=0.4          fade-in / fade-out of a standalone card edge
#   XFADE=0.5         crossfade between back-to-back cards
#
# Examples:
#   image_overlay.sh clip.mp4 tmp/short.mp4 logo.png trophy.webp
#   image_overlay.sh clip.mp4 tmp/short.mp4 logo.png:large trophy.webp:large
#   image_overlay.sh clip.mp4 tmp/short.mp4 logo.png@0-9.4 trophy.webp@9.4-:large
#   image_overlay.sh clip.mp4 tmp/short.mp4 logo.png@2-6:large trophy.webp@10-15

set -euo pipefail

usage() {
  sed -n '2,46p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

die() { echo "image_overlay: $*" >&2; exit 1; }

# calc EXPR [VAR=VALUE ...] — awk float arithmetic, printed to 3 decimals.
calc() {
  local expr="$1"; shift
  local vars=() kv
  for kv in "$@"; do vars+=(-v "$kv"); done
  awk "${vars[@]}" "BEGIN{printf \"%.3f\", (${expr})}"
}

# is_true COND [VAR=VALUE ...] — awk float comparison as a shell status.
is_true() {
  local cond="$1"; shift
  local vars=() kv
  for kv in "$@"; do vars+=(-v "$kv"); done
  awk "${vars[@]}" "BEGIN{exit !(${cond})}"
}

[[ $# -ge 3 ]] || usage

INPUT="$1"
OUTPUT="$2"
shift 2

BAND_TOP="${BAND_TOP:-420}"
BAND_BOTTOM="${BAND_BOTTOM:-1040}"
MARGIN_X="${MARGIN_X:-60}"
LARGE_MARGIN="${LARGE_MARGIN:-40}"
RADIUS="${RADIUS:-28}"
SHADOW="${SHADOW:-1}"
START="${START:-0}"
END="${END:-}"
FADE="${FADE:-0.4}"
XFADE="${XFADE:-0.5}"

TIME_RE='^[0-9]+([.][0-9]+)?$'

[[ -f "$INPUT" ]] || die "input not found: $INPUT"
for knob in BAND_TOP BAND_BOTTOM MARGIN_X LARGE_MARGIN RADIUS; do
  [[ "${!knob}" =~ ^[0-9]+$ ]] || die "$knob must be a non-negative integer (got '${!knob}')"
done
for knob in START FADE XFADE; do
  [[ "${!knob}" =~ $TIME_RE ]] || die "$knob must be a non-negative number (got '${!knob}')"
done
(( BAND_BOTTOM > BAND_TOP )) || die "BAND_BOTTOM ($BAND_BOTTOM) must exceed BAND_TOP ($BAND_TOP)"

# Displayed frame size: phone clips store landscape pixels plus a ±90°
# rotation flag, and ffmpeg auto-rotates on decode — so swap W/H for ±90.
read -r RAW_W RAW_H < <(ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height -of csv=p=0:s=x "$INPUT" | tr x ' ')
ROTATION=$(ffprobe -v error -select_streams v:0 \
  -show_entries stream_side_data=rotation -of csv=p=0 "$INPUT" | head -1)
case "${ROTATION:-0}" in
  90|-90|270|-270) FRAME_W="$RAW_H"; FRAME_H="$RAW_W" ;;
  *)               FRAME_W="$RAW_W"; FRAME_H="$RAW_H" ;;
esac
(( BAND_BOTTOM <= FRAME_H )) || die "BAND_BOTTOM ($BAND_BOTTOM) is below the ${FRAME_W}x${FRAME_H} frame"
(( 2 * LARGE_MARGIN < FRAME_W && 2 * LARGE_MARGIN < FRAME_H )) \
  || die "LARGE_MARGIN ($LARGE_MARGIN) leaves no room in the ${FRAME_W}x${FRAME_H} frame"

DURATION=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$INPUT")

# Parse IMAGE[@START-END][:safe|:large] specs into parallel arrays.
PATHS=(); MODES=(); WIN_S=(); WIN_E=()
TIMED=0
for spec in "$@"; do
  mode="safe"
  case "$spec" in
    *:large) mode="large"; spec="${spec%:large}" ;;
    *:safe)  spec="${spec%:safe}" ;;
  esac
  s=""; e=""
  if [[ "$spec" == *@* ]]; then
    window="${spec##*@}"; spec="${spec%@*}"
    [[ "$window" == *-* ]] || die "window '@$window' must be START-END (END may be empty)"
    s="${window%%-*}"; e="${window#*-}"
    [[ "$s" =~ $TIME_RE ]] || die "bad START in '@$window'"
    [[ -z "$e" || "$e" =~ $TIME_RE ]] || die "bad END in '@$window'"
    e="${e:-$DURATION}"
    is_true "s < d" "s=$s" "d=$DURATION" || die "window '@$window' starts after the clip ends (${DURATION}s)"
    is_true "e > s" "s=$s" "e=$e" || die "window '@$window' must end after it starts"
    is_true "e <= d" "e=$e" "d=$DURATION" || e="$DURATION"
    TIMED=$(( TIMED + 1 ))
  fi
  [[ -f "$spec" ]] || die "image not found: $spec"
  PATHS+=("$spec"); MODES+=("$mode"); WIN_S+=("$s"); WIN_E+=("$e")
done
N=${#PATHS[@]}

# No windows given: split [START, END] evenly, back to back (so they crossfade).
if (( TIMED == 0 )); then
  END="${END:-$DURATION}"
  is_true "e > s" "s=$START" "e=$END" || die "END ($END) must exceed START ($START)"
  for (( i = 0; i < N; i++ )); do
    WIN_S[i]=$(calc "s + i*(e-s)/n" "s=$START" "e=$END" "n=$N" "i=$i")
    WIN_E[i]=$(calc "s + (i+1)*(e-s)/n" "s=$START" "e=$END" "n=$N" "i=$i")
  done
elif (( TIMED != N )); then
  die "give @START-END on every image or on none (got $TIMED of $N)"
fi

# Render each image as a card PNG (rounded corners + shadow, transparent
# padding) and print "PATH X Y" per card — the overlay position on the frame.
OUT_STEM="${OUTPUT%.*}"
CARD_ARGS=()
for (( i = 0; i < N; i++ )); do CARD_ARGS+=("${PATHS[i]}" "${MODES[i]}"); done
CARD_LAYOUT=$(python3 - "$OUT_STEM" "$FRAME_W" "$FRAME_H" "$BAND_TOP" "$BAND_BOTTOM" \
  "$MARGIN_X" "$LARGE_MARGIN" "$RADIUS" "$SHADOW" "${CARD_ARGS[@]}" <<'PY'
import sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter

stem = sys.argv[1]
frame_w, frame_h, band_top, band_bottom, margin_x, large_margin, radius = map(int, sys.argv[2:9])
has_shadow = sys.argv[9] != "0"
specs = sys.argv[10:]
SHADOW_BLUR, SHADOW_DX, SHADOW_DY, SHADOW_ALPHA = 14, 8, 10, 150
PAD = SHADOW_BLUR * 3 if has_shadow else 0

BOXES = {  # (left, top, right, bottom) each card is fitted and centered in
    "safe": (margin_x, band_top, frame_w - margin_x, band_bottom),
    "large": (large_margin, large_margin, frame_w - large_margin, frame_h - large_margin),
}

def render_card(path, box):
    left, top, right, bottom = box
    src = Image.open(path).convert("RGBA")
    scale = min((right - left) / src.width, (bottom - top) / src.height)
    w, h = round(src.width * scale), round(src.height * scale)
    card = src.resize((w, h), Image.LANCZOS)
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    # Keep the source alpha (transparent logos stay shaped), clipped to the card.
    card.putalpha(ImageChops.multiply(card.getchannel("A"), mask))

    canvas = Image.new("RGBA", (w + 2 * PAD, h + 2 * PAD), (0, 0, 0, 0))
    if has_shadow:
        shade = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        shade.paste((0, 0, 0, SHADOW_ALPHA), (PAD + SHADOW_DX, PAD + SHADOW_DY), card.getchannel("A"))
        canvas = Image.alpha_composite(canvas, shade.filter(ImageFilter.GaussianBlur(SHADOW_BLUR)))
    canvas.alpha_composite(card, (PAD, PAD))
    x = left + (right - left - w) // 2 - PAD
    y = top + (bottom - top - h) // 2 - PAD
    return canvas, x, y

for i in range(0, len(specs), 2):
    canvas, x, y = render_card(specs[i], BOXES[specs[i + 1]])
    out = f"{stem}.card{i // 2 + 1}.png"
    canvas.save(out)
    print(out, x, y)
PY
)

# Build the filtergraph. A card that starts where the previous one ends
# shares an XFADE crossfade centered on that boundary; any other edge gets
# its own FADE.
INPUT_ARGS=()
FILTER=""
PREV="0:v"
i=0
while read -r CARD_PATH X Y; do
  T_IN="${WIN_S[i]}";  D_IN="$FADE"
  T_OUT="${WIN_E[i]}"; D_OUT="$FADE"
  if (( i > 0 )) && is_true "a == b" "a=${WIN_E[i-1]}" "b=${WIN_S[i]}"; then
    T_IN=$(calc "t - xf/2 < 0 ? 0 : t - xf/2" "t=$T_IN" "xf=$XFADE"); D_IN="$XFADE"
  fi
  if (( i + 1 < N )) && is_true "a == b" "a=${WIN_E[i]}" "b=${WIN_S[i+1]}"; then
    T_OUT=$(calc "t + xf/2" "t=$T_OUT" "xf=$XFADE"); D_OUT="$XFADE"
  fi
  FADE_OUT_ST=$(calc "t - d" "t=$T_OUT" "d=$D_OUT")
  IDX=$(( i + 1 ))
  INPUT_ARGS+=(-loop 1 -i "$CARD_PATH")
  FILTER+="[${IDX}:v]format=rgba,fade=in:st=${T_IN}:d=${D_IN}:alpha=1,"
  FILTER+="fade=out:st=${FADE_OUT_ST}:d=${D_OUT}:alpha=1[c${IDX}];"
  FILTER+="[${PREV}][c${IDX}]overlay=${X}:${Y}:enable='between(t,${T_IN},${T_OUT})'"
  FILTER+=":shortest=1[v${IDX}];"
  echo "image_overlay: card ${IDX} ${PATHS[i]} (${MODES[i]}) t=${WIN_S[i]}-${WIN_E[i]}s" >&2
  PREV="v${IDX}"
  i=$(( i + 1 ))
done <<< "$CARD_LAYOUT"
FILTER="${FILTER%;}"

# Audio is stream-copied, so audio/video durations stay exactly as the input.
ffmpeg -y -loglevel error \
  -i "$INPUT" "${INPUT_ARGS[@]}" \
  -filter_complex "$FILTER" \
  -map "[${PREV}]" -map '0:a?' \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a copy -movflags +faststart \
  "$OUTPUT"

echo "$OUTPUT"
