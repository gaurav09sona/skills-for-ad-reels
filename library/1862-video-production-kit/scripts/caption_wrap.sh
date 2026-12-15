#!/usr/bin/env bash
# caption_wrap.sh — burn a MULTI-LINE, word-wrapped caption plate into a clip.
# The wrapping sibling of caption_overlay.sh (which renders one un-wrapped line):
# use this when the caption is long enough to need wrapping, carries explicit
# line breaks, or must sit at a free vertical position so two plates can stack.
#
# Usage:
#   caption_wrap.sh INPUT_VIDEO CAPTION OUTPUT [ANCHOR] [FONT_SIZE] [Y_FRAC] [FADE_IN]
#
# CAPTION:    literal text, OR "@path/to/file.txt" to read from a file. Embedded
#             newlines (a literal "\n" in the string, or real breaks in a @file)
#             force line breaks; any line still wider than the wrap width is
#             word-wrapped. Use the file form for long / punctuation-heavy CJK.
# ANCHOR:     horizontal placement of the (text-sized) plate:
#             center (default) | right | left. Vertical placement is Y_FRAC —
#             ANCHOR only picks the horizontal edge (this is the sole difference
#             between chapter01's centered `wrapcap` and chapter02's `wrapcap_br`).
# FONT_SIZE:  pixels (default 40 — multi-line footnote plates read smaller than a
#             single lower-third line).
# Y_FRAC:     the plate's VERTICAL CENTER as a fraction of frame height, 0..1
#             (default 0.85, a bottom band). Stack two plates by giving them
#             different Y_FRAC (e.g. 0.70 main + 0.88 footnote).
# FADE_IN:    fade duration in seconds (default 0.5). Begins 0.3s into the visible
#             window so the eye registers the scene first — documentary convention.
#
# Override the font with CAPTION_FONT. Tune wrapping / plate with env vars:
#   WRAP_FRAC   max text-column width as a fraction of frame width (default 0.85)
#   PLATE_ALPHA plate background opacity 0..255 (default 140)
#
# Time-window the caption with CAPTION_START / CAPTION_END env vars (seconds from
# clip start), exactly like caption_overlay.sh. Unset = visible for the whole clip
# (fade-in at 0.3s, persists). Setting both gates the overlay via
# enable=between(t,START,END) and adds a symmetric fade-out ending at END.
#
# Writes the intermediate plate as a sidecar (OUTPUT_STEM.caption.png) for reuse.
# -map "0:a?" copies source audio if present (e.g. split_screen's silent track),
# and no-ops silently if the input has none.
#
# Examples:
#   caption_wrap.sh in.mp4 $'华尔 1831-1862\n戈登 1833-1885' out.mp4 right 36 0.90
#   caption_wrap.sh in.mp4 @notes/footnote.txt out.mp4 center 40 0.82
#   CAPTION_START=0 CAPTION_END=5 caption_wrap.sh in.mp4 "长说明文字…" out.mp4

set -euo pipefail

usage() {
  sed -n '2,42p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage

INPUT_VIDEO="$1"
CAPTION_ARG="$2"
OUTPUT="$3"
ANCHOR="${4:-center}"
FONT_SIZE="${5:-40}"
Y_FRAC="${6:-0.85}"
FADE_IN="${7:-0.5}"

FONT_PATH="${CAPTION_FONT:-/System/Library/Fonts/Supplemental/Songti.ttc}"
WRAP_FRAC="${WRAP_FRAC:-0.85}"
PLATE_ALPHA="${PLATE_ALPHA:-140}"

[[ -f "$INPUT_VIDEO" ]] || { echo "caption_wrap: input not found: $INPUT_VIDEO" >&2; exit 1; }
[[ -f "$FONT_PATH"   ]] || { echo "caption_wrap: font not found: $FONT_PATH" >&2; exit 1; }
case "$ANCHOR" in center|right|left) ;; *)
  echo "caption_wrap: unknown ANCHOR '$ANCHOR' (use center|right|left)" >&2; exit 1 ;;
esac

# Resolve CAPTION text: literal or @file.
if [[ "$CAPTION_ARG" == @* ]]; then
  CAPTION_FILE="${CAPTION_ARG#@}"
  [[ -f "$CAPTION_FILE" ]] || { echo "caption_wrap: caption file not found: $CAPTION_FILE" >&2; exit 1; }
  CAPTION_TEXT="$(cat "$CAPTION_FILE")"
else
  CAPTION_TEXT="$CAPTION_ARG"
fi

# Probe input for dimensions and fps (r_frame_rate is a fraction like "30/1").
IFS=',' read -r W H FPS < <(ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate \
  -of csv=p=0 "$INPUT_VIDEO")

OUTPUT_DIR="$(dirname "$OUTPUT")"
OUTPUT_STEM="$(basename "${OUTPUT%.*}")"
CAPTION_PNG="${OUTPUT_DIR}/${OUTPUT_STEM}.caption.png"
mkdir -p "$OUTPUT_DIR"

# Render the wrapped plate via Pillow. User text is passed through env vars so
# the heredoc body needs no shell-escaping. A literal "\n" in CAPTION is treated
# as a line break (matching the $'...\n...' call style the origin scripts used).
CAPTION="$CAPTION_TEXT" \
W="$W" H="$H" \
ANCHOR="$ANCHOR" \
FONT_SIZE="$FONT_SIZE" Y_FRAC="$Y_FRAC" \
WRAP_FRAC="$WRAP_FRAC" PLATE_ALPHA="$PLATE_ALPHA" \
FONT_PATH="$FONT_PATH" \
OUTPUT_PNG="$CAPTION_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("caption_wrap: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"]); H = int(os.environ["H"])
caption = os.environ["CAPTION"].replace("\\n", "\n")
anchor = os.environ["ANCHOR"]
fs = int(os.environ["FONT_SIZE"])
yf = float(os.environ["Y_FRAC"])
wrap_frac = float(os.environ["WRAP_FRAC"])
alpha = int(os.environ["PLATE_ALPHA"])
font = ImageFont.truetype(os.environ["FONT_PATH"], fs)

canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(canvas)
max_w = int(W * wrap_frac)

def measure(s):
    b = draw.textbbox((0, 0), s, font=font)
    return b[2] - b[0]

# Greedy character-level wrap within each explicit paragraph. Character wrapping
# (not word) is deliberate: CJK has no spaces, and the origin captions are CJK.
lines = []
for para in caption.split("\n"):
    line = ""
    for ch in list(para):
        if measure(line + ch) <= max_w:
            line += ch
        else:
            if line:
                lines.append(line)
            line = ch
    lines.append(line)  # keep empty paragraphs as blank lines

pad_x, pad_y = 30, 16
line_h = int(fs * 1.35)
text_h = line_h * len(lines)
widest = max((measure(l) for l in lines), default=0)
box_w = widest + 2 * pad_x
box_h = text_h + 2 * pad_y

margin = max(40, H // 24)
if anchor == "center":
    box_x = (W - box_w) // 2
elif anchor == "right":
    box_x = W - box_w - margin
else:  # left
    box_x = margin
box_y = int(yf * H - box_h / 2)

draw.rectangle([box_x, box_y, box_x + box_w, box_y + box_h], fill=(0, 0, 0, alpha))

y = box_y + pad_y
for l in lines:
    b = draw.textbbox((0, 0), l, font=font)
    x = box_x + (box_w - measure(l)) // 2  # center each line within the plate
    draw.text((x - b[0], y - b[1]), l, font=font, fill=(255, 255, 255, 255))
    y += line_h

canvas.save(os.environ["OUTPUT_PNG"])
PYEOF

# Composite the plate onto the video. overlay's shortest=1 is critical: the PNG
# is looped (-loop 1), so without it the graph runs forever. Fade logic mirrors
# caption_overlay.sh so the two recipes behave identically in/out of a window.
CAPTION_START="${CAPTION_START:-}"
CAPTION_END="${CAPTION_END:-}"

if [[ -n "$CAPTION_START" && -n "$CAPTION_END" ]]; then
  ok=$(awk -v s="$CAPTION_START" -v e="$CAPTION_END" 'BEGIN { print (e > s) ? 1 : 0 }')
  [[ "$ok" == "1" ]] || { echo "caption_wrap: CAPTION_END must be > CAPTION_START" >&2; exit 1; }
  FADE_OUT_ST=$(awk -v e="$CAPTION_END" -v f="$FADE_IN" 'BEGIN { v=e-f; if (v<0) v=0; printf "%.3f", v }')
  SUB_FILTER="[1]format=rgba,fade=in:st=${CAPTION_START}:d=${FADE_IN}:alpha=1,fade=out:st=${FADE_OUT_ST}:d=${FADE_IN}:alpha=1[sub]"
  OVERLAY_FILTER="[0:v][sub]overlay=0:0:enable='between(t,${CAPTION_START},${CAPTION_END})':format=auto:shortest=1[out]"
elif [[ -n "$CAPTION_START" ]]; then
  SUB_FILTER="[1]format=rgba,fade=in:st=${CAPTION_START}:d=${FADE_IN}:alpha=1[sub]"
  OVERLAY_FILTER="[0:v][sub]overlay=0:0:enable='gte(t,${CAPTION_START})':format=auto:shortest=1[out]"
else
  SUB_FILTER="[1]format=rgba,fade=in:st=0.3:d=${FADE_IN}:alpha=1[sub]"
  OVERLAY_FILTER="[0:v][sub]overlay=0:0:format=auto:shortest=1[out]"
fi

ffmpeg -y -i "$INPUT_VIDEO" \
  -loop 1 -framerate "$FPS" -i "$CAPTION_PNG" \
  -filter_complex "${SUB_FILTER};${OVERLAY_FILTER}" \
  -map "[out]" -map "0:a?" -c:a copy \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -movflags +faststart \
  "$OUTPUT"
