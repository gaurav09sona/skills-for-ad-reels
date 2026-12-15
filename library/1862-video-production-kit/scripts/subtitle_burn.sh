#!/usr/bin/env bash
# subtitle_burn.sh — burn a single timed subtitle line onto a clip.
#
# Renders the text via Pillow into a transparent PNG (sized to the frame),
# then composites with ffmpeg `overlay`, gated by an enable expression so
# the line is only visible inside [START, END]. Chain calls to layer
# multiple lines — each invocation re-encodes once.
#
# Usage:
#   subtitle_burn.sh INPUT OUTPUT START END TEXT [POSITION] [FONT_SIZE]
#
# START / END:  seconds from clip start (decimal ok: 4.2, 15.75).
# TEXT:         literal, or "@path/to/file.txt".
# POSITION:     bottom (default, subtitle convention) | top | center
# FONT_SIZE:    pixels (default 48 — a touch smaller than caption_overlay's
#               static plates so dialogue subtitles don't dominate).
#
# Override the font with SUBTITLE_FONT env var:
#   SUBTITLE_FONT=/path/to/font.ttc subtitle_burn.sh ...
#
# Fades 0.2s on each edge of the [START, END] window — long enough to avoid
# the click of a hard cut, short enough that the line registers as
# "synced to dialogue" rather than "drifting in."
#
# Sidecar plate written to OUTPUT_STEM.subtitle.png for inspection/reuse.
#
# Examples:
#   subtitle_burn.sh in.mp4 out.mp4 2.0 6.5 "情报部门报告日军开始新的攻势"
#   subtitle_burn.sh in.mp4 out.mp4 0 4 @line1.txt top 56
#
# For burning many cues from an SRT file: prefer srt_burn.sh, which
# pre-renders one PNG plate per cue and composites them in a single
# ffmpeg pass (one re-encode total instead of N). Chain subtitle_burn.sh
# only for one-off lines or when the cue list is dynamically built.

set -euo pipefail

usage() {
  sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 5 ]] || usage

INPUT="$1"
OUTPUT="$2"
START="$3"
END="$4"
TEXT_ARG="$5"
POSITION="${6:-bottom}"
FONT_SIZE="${7:-48}"

FONT_PATH="${SUBTITLE_FONT:-/System/Library/Fonts/Supplemental/Songti.ttc}"

[[ -f "$INPUT" ]]     || { echo "subtitle_burn: input not found: $INPUT" >&2; exit 1; }
[[ -f "$FONT_PATH" ]] || { echo "subtitle_burn: font not found: $FONT_PATH" >&2; exit 1; }

ok=$(awk -v s="$START" -v e="$END" 'BEGIN { print (e > s) ? 1 : 0 }')
[[ "$ok" == "1" ]] || { echo "subtitle_burn: END ($END) must be > START ($START)" >&2; exit 1; }

if [[ "$TEXT_ARG" == @* ]]; then
  TEXT_FILE="${TEXT_ARG#@}"
  [[ -f "$TEXT_FILE" ]] || { echo "subtitle_burn: text file not found: $TEXT_FILE" >&2; exit 1; }
  TEXT_VAL="$(cat "$TEXT_FILE")"
else
  TEXT_VAL="$TEXT_ARG"
fi

IFS=',' read -r W H FPS < <(ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate \
  -of csv=p=0 "$INPUT")

OUTPUT_DIR="$(dirname "$OUTPUT")"
OUTPUT_STEM="$(basename "${OUTPUT%.*}")"
PLATE_PNG="${OUTPUT_DIR}/${OUTPUT_STEM}.subtitle.png"
mkdir -p "$OUTPUT_DIR"

TEXT="$TEXT_VAL" \
W="$W" H="$H" \
POSITION="$POSITION" \
FONT_SIZE="$FONT_SIZE" \
FONT_PATH="$FONT_PATH" \
OUTPUT_PNG="$PLATE_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("subtitle_burn: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"])
H = int(os.environ["H"])
TEXT = os.environ["TEXT"]
POSITION = os.environ["POSITION"]
FONT_SIZE = int(os.environ["FONT_SIZE"])
FONT_PATH = os.environ["FONT_PATH"]
OUTPUT = os.environ["OUTPUT_PNG"]

# Subtitle plates accept a much wider line than lower-third captions —
# film dialogue can be long. Wrap to ~85% of canvas width.
max_text_w = int(W * 0.85)

canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(canvas)
font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

def measure(s):
    bbox = draw.textbbox((0, 0), s, font=font)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]

# Greedy word-wrap. For CJK without spaces, fall back to per-character
# wrapping so a long Chinese line still breaks into multiple visual lines.
def wrap(text, max_w):
    out = []
    for paragraph in text.split("\n"):
        if not paragraph:
            out.append("")
            continue
        tokens = paragraph.split(" ") if " " in paragraph else list(paragraph)
        joiner = " " if " " in paragraph else ""
        line = ""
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

lines = wrap(TEXT, max_text_w)
line_h = int(FONT_SIZE * 1.35)
text_h = line_h * len(lines)

pad_x, pad_y = 28, 14
widest = max((measure(line)[0] for line in lines), default=0)
box_w = widest + pad_x * 2
box_h = text_h + pad_y * 2
box_x = (W - box_w) // 2

if POSITION == "bottom":
    box_y = H - box_h - max(60, H // 12)
elif POSITION == "top":
    box_y = max(60, H // 12)
elif POSITION == "center":
    box_y = (H - box_h) // 2
else:
    sys.exit(f"subtitle_burn: unknown POSITION '{POSITION}' (use bottom|top|center)")

draw.rectangle(
    [box_x, box_y, box_x + box_w, box_y + box_h],
    fill=(0, 0, 0, 170),
)

y = box_y + pad_y
for line in lines:
    lw, _ = measure(line)
    x = box_x + (box_w - lw) // 2
    bbox = draw.textbbox((0, 0), line, font=font)
    draw.text((x - bbox[0], y - bbox[1]), line, font=font, fill=(255, 255, 255, 255))
    y += line_h

canvas.save(OUTPUT)
PYEOF

FADE_EDGE="0.2"
FADE_OUT_ST=$(awk -v e="$END" -v f="$FADE_EDGE" 'BEGIN { printf "%.3f", e - f }')

ffmpeg -y -i "$INPUT" \
  -loop 1 -framerate "$FPS" -i "$PLATE_PNG" \
  -filter_complex "[1]format=rgba,fade=in:st=${START}:d=${FADE_EDGE}:alpha=1,fade=out:st=${FADE_OUT_ST}:d=${FADE_EDGE}:alpha=1[sub];[0:v][sub]overlay=0:0:enable='between(t,${START},${END})':format=auto:shortest=1[out]" \
  -map "[out]" -map "0:a?" -c:a copy \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -movflags +faststart \
  "$OUTPUT"
