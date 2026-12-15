#!/usr/bin/env bash
# bibliography_card.sh — closing end card with multi-line credits / citations.
#
# Different from closing_card.sh (one main title + one subtitle): this is
# the dense block at the end of a documentary — source citations,
# photography credits, footnote references. Left-aligned, smaller type,
# many lines. One line per entry; lines wrap automatically.
#
# Usage:
#   bibliography_card.sh ENTRIES OUTPUT [DURATION_SEC] [RESOLUTION] [FPS] [FONT_SIZE] [BACKGROUND]
#
# ENTRIES:      literal text with embedded newlines, OR "@path/to/file.txt".
#               One entry per line. Blank lines render as half-line gaps.
# DURATION_SEC: default 5
# RESOLUTION:   default 1920x1080
# FPS:          default 30
# FONT_SIZE:    pixels (default 32 — small enough for 6–10 entries to
#               breathe inside 1080p; bump for shorter card or larger output)
# BACKGROUND:   optional image path for textural backdrop (scaled to cover,
#               darkened). Omit or "black" for solid black.
#
# Override the font with BIB_FONT env var:
#   BIB_FONT=/path/to/font.ttc bibliography_card.sh ...
#
# Whole composition fades up from black over the first 1.5s, then holds —
# mirrors the closing_card "fade-up" style so the two cards feel like a
# matched pair when one follows the other.
#
# Examples:
#   bibliography_card.sh @S1_bib.txt tmp/cue11.mp4
#   bibliography_card.sh @bib.txt tmp/end.mp4 6 1920x1080 30 28 \
#     assets/textural_paper.jpg

set -euo pipefail

usage() {
  sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 2 ]] || usage

ENTRIES_ARG="$1"
OUTPUT="$2"
DURATION="${3:-5}"
RESOLUTION="${4:-1920x1080}"
FPS="${5:-30}"
FONT_SIZE="${6:-32}"
BACKGROUND="${7:-}"

WIDTH="${RESOLUTION%x*}"
HEIGHT="${RESOLUTION#*x}"

FONT_PATH="${BIB_FONT:-/System/Library/Fonts/Supplemental/Songti.ttc}"
[[ -f "$FONT_PATH" ]] || { echo "bibliography_card: font not found: $FONT_PATH" >&2; exit 1; }

if [[ "$ENTRIES_ARG" == @* ]]; then
  ENTRIES_FILE="${ENTRIES_ARG#@}"
  [[ -f "$ENTRIES_FILE" ]] || { echo "bibliography_card: entries file not found: $ENTRIES_FILE" >&2; exit 1; }
  ENTRIES_VAL="$(cat "$ENTRIES_FILE")"
else
  ENTRIES_VAL="$ENTRIES_ARG"
fi

RENDER_W=$((WIDTH * 2))
RENDER_H=$((HEIGHT * 2))
RENDER_FS=$((FONT_SIZE * 2))

OUTPUT_DIR="$(dirname "$OUTPUT")"
OUTPUT_STEM="$(basename "${OUTPUT%.*}")"
BIB_PNG="${OUTPUT_DIR}/${OUTPUT_STEM}.bib.png"
mkdir -p "$OUTPUT_DIR"

ENTRIES="$ENTRIES_VAL" \
W="$RENDER_W" H="$RENDER_H" FS="$RENDER_FS" \
FONT_PATH="$FONT_PATH" OUT="$BIB_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("bibliography_card: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"])
H = int(os.environ["H"])
ENTRIES = os.environ["ENTRIES"]
FS = int(os.environ["FS"])
FONT_PATH = os.environ["FONT_PATH"]
OUT = os.environ["OUT"]

margin_x = int(W * 0.12)
text_w = W - 2 * margin_x

font = ImageFont.truetype(FONT_PATH, FS)
canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(canvas)

def measure(s):
    bbox = draw.textbbox((0, 0), s, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]

def wrap(text, max_w):
    if not text:
        return [""]
    tokens = text.split(" ") if " " in text else list(text)
    joiner = " " if " " in text else ""
    out, line = [], ""
    for tok in tokens:
        cand = (line + joiner + tok) if line else tok
        if measure(cand)[0] <= max_w:
            line = cand
        else:
            if line:
                out.append(line)
            line = tok
    if line:
        out.append(line)
    return out

line_h = int(FS * 1.45)
gap_h  = int(line_h * 0.5)

rows = []
for raw in ENTRIES.split("\n"):
    if not raw.strip():
        rows.append(("", True))
        continue
    for wrapped in wrap(raw, text_w):
        rows.append((wrapped, False))

block_h = sum(gap_h if blank else line_h for _, blank in rows)
top_y = (H - block_h) // 2

# Semi-transparent dark plate behind the text block keeps it legible over
# textured / busy backgrounds (newspaper clippings, period photographs)
# without forcing the bg image to be heavily darkened.
plate_pad_x = max(40, W // 60)
plate_pad_y = max(24, H // 80)
plate_x0 = max(0, margin_x - plate_pad_x)
plate_x1 = min(W, W - margin_x + plate_pad_x)
plate_y0 = max(0, top_y - plate_pad_y)
plate_y1 = min(H, top_y + block_h + plate_pad_y)
draw.rectangle(
    [plate_x0, plate_y0, plate_x1, plate_y1],
    fill=(0, 0, 0, 200),
)

y = top_y
for text, is_blank in rows:
    if is_blank:
        y += gap_h
        continue
    bbox = draw.textbbox((0, 0), text, font=font)
    draw.text((margin_x - bbox[0], y - bbox[1]), text, font=font, fill=(255, 255, 255, 235))
    y += line_h

canvas.save(OUT)
PYEOF

FRAMES=$(awk -v d="$DURATION" -v f="$FPS" 'BEGIN { printf "%d", d * f }')
FADE_UP_DUR="1.5"

if [[ -z "$BACKGROUND" || "$BACKGROUND" == "black" ]]; then
  ffmpeg -y \
    -f lavfi -t "$DURATION" -i "color=c=black:s=${WIDTH}x${HEIGHT}:r=${FPS}" \
    -loop 1 -framerate "$FPS" -i "$BIB_PNG" \
    -f lavfi -t "$DURATION" -i "anullsrc=channel_layout=stereo:sample_rate=44100" \
    -filter_complex \
"[1]format=rgba,scale=${WIDTH}:${HEIGHT}:flags=lanczos[txt];\
[0:v][txt]overlay=0:0:format=auto:shortest=1,fade=in:st=0:d=${FADE_UP_DUR},format=yuv420p[out]" \
    -map "[out]" -map "2:a" \
    -c:v libx264 -preset medium -crf 18 \
    -c:a aac -b:a 192k \
    -t "$DURATION" -movflags +faststart \
    "$OUTPUT"
else
  [[ -f "$BACKGROUND" ]] || { echo "bibliography_card: background not found: $BACKGROUND" >&2; exit 1; }
  ffmpeg -y \
    -loop 1 -framerate "$FPS" -i "$BACKGROUND" \
    -loop 1 -framerate "$FPS" -i "$BIB_PNG" \
    -f lavfi -t "$DURATION" -i "anullsrc=channel_layout=stereo:sample_rate=44100" \
    -filter_complex \
"[0:v]scale=${WIDTH}:${HEIGHT}:force_original_aspect_ratio=increase:flags=lanczos,crop=${WIDTH}:${HEIGHT},\
eq=brightness=-0.55:saturation=0.5[bg];\
[1]format=rgba,scale=${WIDTH}:${HEIGHT}:flags=lanczos[txt];\
[bg][txt]overlay=0:0:format=auto:shortest=1,fade=in:st=0:d=${FADE_UP_DUR},format=yuv420p[out]" \
    -map "[out]" -map "2:a" \
    -c:v libx264 -preset medium -crf 18 \
    -c:a aac -b:a 192k \
    -t "$DURATION" -movflags +faststart \
    "$OUTPUT"
fi
