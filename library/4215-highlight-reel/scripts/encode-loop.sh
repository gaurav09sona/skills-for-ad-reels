#!/usr/bin/env bash
# encode-loop.sh (highlight-reel skill)
# Raw scroll recording -> portfolio-card loop set: BASE.mp4 + BASE.webm + BASE-poster.jpg
# Autoplay-safe by construction: no audio track, yuv420p, +faststart, 720w.
#
# Usage:
#   encode-loop.sh -i recording.webm -o assets/shots/mysite -T 10
#
# Options:
#   -i FILE   input recording (required)
#   -o BASE   output basename, no extension (required)
#   -T SEC    keep the LAST SEC seconds. Playwright recordings put the scroll
#             motion at the END (goto timeout + dwell come first), so tail-trim
#             is the default move. Mutually exclusive with -s.
#   -s SEC    explicit start offset instead (e.g. skip a black intro: -s 3.0)
#   -t SEC    loop duration when using -s (default 10; cards want 6-12)
#   -c CROP   ffmpeg crop W:H:X:Y applied BEFORE scaling
#             (e.g. -c 1280:912:0:48 to cut a hosting promo bar)
#   -w PX     output width (default 720; height auto, forced even)
#   -p SEC    poster frame offset after loop start (default 0.4)
#   -q N      mp4 CRF (default 28; raise to shrink the file)
set -euo pipefail

die() { echo "encode-loop: $*" >&2; exit 1; }
fsize() { stat -f%z "$1" 2>/dev/null || stat -c%s "$1"; }

command -v ffmpeg  >/dev/null 2>&1 || die "ffmpeg not found (brew install ffmpeg)"
command -v ffprobe >/dev/null 2>&1 || die "ffprobe not found (ships with ffmpeg)"

IN="" OUT="" START="" TAIL="" DUR=10 CROP="" WIDTH=720 POFF=0.4 CRF=28
while getopts "i:o:s:T:t:c:w:p:q:" f; do case $f in
  i) IN=$OPTARG ;; o) OUT=$OPTARG ;; s) START=$OPTARG ;; T) TAIL=$OPTARG ;;
  t) DUR=$OPTARG ;; c) CROP=$OPTARG ;; w) WIDTH=$OPTARG ;; p) POFF=$OPTARG ;;
  q) CRF=$OPTARG ;; *) die "unknown flag" ;;
esac; done

[ -n "$IN" ]  || die "-i input required"
[ -f "$IN" ]  || die "input not found: $IN"
[ -n "$OUT" ] || die "-o output basename required"
if [ -n "$START" ] && [ -n "$TAIL" ]; then die "-s and -T are mutually exclusive"; fi

TOTAL=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$IN")
if [ -n "$TAIL" ]; then
  START=$(awk -v d="$TOTAL" -v t="$TAIL" 'BEGIN{s=d-t; if(s<0)s=0; printf "%.2f", s}')
  DUR=$TAIL
fi
START=${START:-0}

VF="scale=${WIDTH}:-2"
if [ -n "$CROP" ]; then VF="crop=${CROP},${VF}"; fi

mkdir -p "$(dirname "$OUT")"
echo "encode-loop: input ${TOTAL}s, taking ${DUR}s from t=${START}s, vf=${VF}"

# mp4: the autoplay workhorse. -an strips audio (an audio track can block autoplay),
# yuv420p is what Safari/iOS decode, +faststart puts the moov atom up front so
# playback starts before the download finishes.
ffmpeg -y -v error -ss "$START" -i "$IN" -t "$DUR" -an \
  -vf "$VF" -c:v libx264 -crf "$CRF" -pix_fmt yuv420p -movflags +faststart \
  "${OUT}.mp4"

# webm: vp9, listed first in <source>; sometimes smaller than mp4, sometimes not.
ffmpeg -y -v error -ss "$START" -i "$IN" -t "$DUR" -an \
  -vf "$VF" -c:v libvpx-vp9 -crf 35 -b:v 0 \
  "${OUT}.webm"

# poster: a beat after loop start so it is a settled frame, not mid-cut
PT=$(awk -v s="$START" -v p="$POFF" 'BEGIN{printf "%.2f", s+p}')
ffmpeg -y -v error -ss "$PT" -i "$IN" -frames:v 1 -vf "$VF" -q:v 4 "${OUT}-poster.jpg"

# eyeball frames: 4 stills across the loop for the visual check (Phase 5 step 2)
CHK=$(mktemp -d)
for i in 0 1 2 3; do
  FT=$(awk -v s="$START" -v d="$DUR" -v i="$i" 'BEGIN{printf "%.2f", s + d*i/4 + 0.2}')
  ffmpeg -y -v error -ss "$FT" -i "$IN" -frames:v 1 -vf "$VF" -q:v 5 "$CHK/frame-$i.jpg"
done

echo "---"
for F in "${OUT}.mp4" "${OUT}.webm" "${OUT}-poster.jpg"; do
  printf "%s  %sKB\n" "$F" "$(( $(fsize "$F") / 1024 ))"
done

# budget check (shipped cards: mp4 0.6-0.8MB, webm 0.7-1.3MB, poster 30-40KB)
if [ "$(fsize "${OUT}.mp4")" -gt 1500000 ]; then
  echo "WARN: mp4 over 1.5MB; raise -q (CRF) or shorten the loop" >&2
fi
if [ "$(fsize "${OUT}.webm")" -gt 2000000 ]; then
  echo "WARN: webm over 2MB; consider dropping it and shipping mp4 only" >&2
fi

# autoplay-safety sanity: no audio stream, yuv420p
AUD=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "${OUT}.mp4")
if [ -n "$AUD" ]; then
  echo "WARN: mp4 still has an audio stream; autoplay may be blocked" >&2
fi
PIX=$(ffprobe -v error -select_streams v:0 -show_entries stream=pix_fmt -of csv=p=0 "${OUT}.mp4")
if [ "$PIX" != "yuv420p" ]; then
  echo "WARN: pix_fmt is ${PIX}; Safari/iOS want yuv420p" >&2
fi

BASE=$(basename "$OUT")
echo "---"
echo "Eyeball frames (Read these before shipping): $CHK"
echo "Embed (add data-cine + the IntersectionObserver for multi-video pages):"
cat <<EOF
<video muted loop playsinline preload="metadata" poster="${BASE}-poster.jpg">
  <source src="${BASE}.webm" type="video/webm">
  <source src="${BASE}.mp4" type="video/mp4">
</video>
EOF
