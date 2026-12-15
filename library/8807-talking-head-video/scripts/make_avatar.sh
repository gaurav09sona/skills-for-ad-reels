#!/bin/bash
# Build a circular picture-in-picture avatar clip (ProRes 4444 w/ alpha) from the
# talking-head source. The whole face+chin must fit inside the circle, so the crop
# is deliberately wider than the face.
#
# Usage:
#   make_avatar.sh SRC OUT [CROP] [RING_HEX] [SIZE]
#     SIZE      on-screen avatar diameter px. 竖屏默认 300;横屏 16:9 建议 380
#     SRC       source mp4 (vertical talking head)
#     OUT       output .mov (ProRes 4444, alpha)
#     CROP      ffmpeg crop "W:H:X:Y" square, centred on the head. Default 1040:1040:0:250
#               -> Tune so forehead AND chin are inside the circle. Wider = face smaller.
#     RING_HEX  ring colour, default 0x22D3A8 (teal). Use your brand accent.
#
# Find the crop quickly: extract a frame (ffmpeg -ss 2 -i SRC -frames:v 1 f.jpg),
# look at where the face sits, pick a square that contains the whole head with margin.
set -e
SRC="$1"; OUT="$2"; CROP="${3:-1040:1040:0:250}"; RING="${4:-0x22D3A8}"; SIZE="${5:-300}"
INNER=$(( SIZE - 12 ))   # photo diameter inside the ring
RPHOTO=$(( INNER/2 - 2 )) # photo circle radius
RDISK=$(( SIZE/2 ))       # ring disk radius

ffmpeg -hide_banner -loglevel error -i "$SRC" -filter_complex "
[0:v]crop=${CROP},scale=${INNER}:${INNER},setsar=1,format=rgba,split=2[s1][s2];
[s2]format=gray,geq=lum='255*lte(hypot(X-${INNER}/2,Y-${INNER}/2),${RPHOTO})'[m];
[s1][m]alphamerge[circ];
color=c=${RING}:s=${SIZE}x${SIZE}:d=8,format=rgba,split=2[c1][c2];
[c2]format=gray,geq=lum='255*lte(hypot(X-${SIZE}/2,Y-${SIZE}/2),${RDISK})'[cm];
[c1][cm]alphamerge[disk];
[disk][circ]overlay=6:6[av]
" -map "[av]" -an -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le "$OUT" -y
echo "wrote $OUT"
