#!/usr/bin/env bash
# crawl.sh — Star Wars–style opening crawl: word-wrapped text scrolls upward
# and tilts back toward a vanishing point over a dim starfield. Gold text by
# default. Output is SILENT video — layer audio with music_bed.sh.
#
# Usage:
#   crawl.sh TEXT OUTPUT [DURATION] [RESOLUTION] [FPS] [FONT_SIZE] [COLOR_HEX]
#
# TEXT:       literal text, or @path/to/file.txt (use @file for long/CJK text).
# DURATION:   seconds of crawl (default 55).
# COLOR_HEX:  text fill (no 0x), e.g. FFD24A (default, gold).
#
# Tunables (env):
#   CRAWL_FONT=/System/Library/Fonts/STHeiti Medium.ttc
#   TEXT_WIDTH=1150   wrapped text image width (px) before perspective
#   TOP_NARROW=0.34   top edge width as fraction of canvas (smaller = more recede)
#
# Writes sidecars OUTPUT_STEM.crawl_text.png and .starfield.png for reuse.

set -euo pipefail
usage() { sed -n '2,20p' "$0" | sed 's/^# \{0,1\}//'; exit 2; }
[[ $# -ge 2 ]] || usage

TEXT_ARG="$1"; OUTPUT="$2"
DUR="${3:-55}"; RES="${4:-1920x1080}"; FPS="${5:-30}"; FS="${6:-46}"; COLOR="${7:-FFD24A}"
W="${RES%x*}"; H="${RES#*x}"
FONT="${CRAWL_FONT:-/System/Library/Fonts/STHeiti Medium.ttc}"
TEXT_WIDTH="${TEXT_WIDTH:-1150}"
TOP_NARROW="${TOP_NARROW:-0.34}"

[[ -f "$FONT" ]] || { echo "crawl: font not found: $FONT" >&2; exit 1; }
if [[ "$TEXT_ARG" == @* ]]; then
  [[ -f "${TEXT_ARG#@}" ]] || { echo "crawl: text file not found: ${TEXT_ARG#@}" >&2; exit 1; }
  TEXT="$(cat "${TEXT_ARG#@}")"
else
  TEXT="$TEXT_ARG"
fi

WORK="$(dirname "$OUTPUT")"; STEM="$(basename "${OUTPUT%.*}")"; mkdir -p "$WORK"
TEXTPNG="$WORK/${STEM}.crawl_text.png"; STARPNG="$WORK/${STEM}.starfield.png"
GRADPNG="$WORK/${STEM}.topfade.png"

# Render the wrapped gold text (transparent) + a dim starfield + a top
# vanishing-point fade; print text height.
TH=$(TEXT="$TEXT" TW="$TEXT_WIDTH" FS="$FS" FONT="$FONT" COLOR="$COLOR" \
     W="$W" H="$H" TEXTPNG="$TEXTPNG" STARPNG="$STARPNG" GRADPNG="$GRADPNG" python3 - <<'PY'
import os, random
from PIL import Image, ImageDraw, ImageFont
W=int(os.environ["W"]); H=int(os.environ["H"]); TW=int(os.environ["TW"]); FS=int(os.environ["FS"])
c=os.environ["COLOR"]; rgb=tuple(int(c[i:i+2],16) for i in (0,2,4))
font=ImageFont.truetype(os.environ["FONT"], FS)
probe=ImageDraw.Draw(Image.new("RGBA",(8,8)))
def mw(s): b=probe.textbbox((0,0),s,font=font); return b[2]-b[0]
lines=[]
for para in os.environ["TEXT"].split("\n"):
    line=""
    for ch in list(para):
        if mw(line+ch)<=TW: line+=ch
        else:
            if line: lines.append(line)
            line=ch
    if line: lines.append(line)
lh=int(FS*1.55); margin=40
img_h=lh*len(lines)+2*margin
img=Image.new("RGBA",(TW,img_h),(0,0,0,0)); d=ImageDraw.Draw(img)
y=margin
for l in lines:
    b=d.textbbox((0,0),l,font=font); x=(TW-mw(l))//2
    d.text((x-b[0], y-b[1]), l, font=font, fill=(*rgb,255)); y+=lh
img.save(os.environ["TEXTPNG"])
random.seed(11)
star=Image.new("RGB",(W,H),(3,4,10)); sd=ImageDraw.Draw(star)
for _ in range(300):
    x=random.randint(0,W-1); y=random.randint(0,H-1); v=random.randint(110,210); r=random.choice([0,0,0,1])
    sd.ellipse([x,y,x+r,y+r], fill=(v,v,v))
star.save(os.environ["STARPNG"])
# Top vanishing-point fade: opaque black at the very top -> transparent by ~45% height.
g=Image.new("L",(1,H))
for yy in range(H): g.putpixel((0,yy), int(max(0, 255*(1-yy/(H*0.45)))))
ga=g.resize((W,H)); z=Image.new("L",(W,H),0)
Image.merge("RGBA",(z,z,z,ga)).save(os.environ["GRADPNG"])
print(img_h)
PY
)

X0=$(awk -v w="$W" -v n="$TOP_NARROW" 'BEGIN{printf "%.0f", w*(0.5-n/2)}')
X1=$(awk -v w="$W" -v n="$TOP_NARROW" 'BEGIN{printf "%.0f", w*(0.5+n/2)}')

# Scroll the (transparent) text layer upward, keystone it via perspective so it
# recedes toward the top, then composite over the flat starfield.
ffmpeg -y -loglevel error \
  -loop 1 -t "$DUR" -i "$STARPNG" \
  -loop 1 -t "$DUR" -i "$TEXTPNG" \
  -f lavfi -t "$DUR" -i "color=c=black@0.0:s=${W}x${H}:r=${FPS}" \
  -loop 1 -t "$DUR" -i "$GRADPNG" \
  -filter_complex "\
[2:v]format=rgba[base];\
[1:v]format=rgba[txt];\
[base][txt]overlay=x=(W-w)/2:y='H-(t/${DUR})*(H+${TH})':format=auto[mov];\
[mov]perspective=x0=${X0}:y0=0:x1=${X1}:y1=0:x2=0:y2=${H}:x3=${W}:y3=${H}:sense=0:interpolation=linear[warp];\
[0:v][warp]overlay=0:0:format=auto[comp];\
[comp][3:v]overlay=0:0:format=auto[out]" \
  -map "[out]" -t "$DUR" -r "$FPS" \
  -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -movflags +faststart "$OUTPUT"

echo "crawl: $OUTPUT (${DUR}s; text ${TH}px tall; top width ${TOP_NARROW})" >&2
