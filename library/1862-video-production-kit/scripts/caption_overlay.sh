#!/usr/bin/env bash
# caption_overlay.sh — burn a static caption into a video clip using a
# Pillow-rendered transparent PNG composited via ffmpeg `overlay`.
#
# Usage:
#   caption_overlay.sh INPUT_VIDEO CAPTION OUTPUT [POSITION] [FADE_IN] [FONT_SIZE]
#
# CAPTION:    literal text, OR "@path/to/file.txt" to read from a file.
#             Use the file form for long or punctuation-heavy CJK to dodge
#             shell escaping.
# POSITION:   lower-third (default, full-width centered plate)
#             | top-third  (full-width centered plate, near top)
#             | center     (full-width centered plate, mid-screen)
#             | bottom-right (text-sized plate hugged to bottom-right corner)
#             | bottom-left  (text-sized plate hugged to bottom-left corner)
#             | credit       (reserved very-bottom-left strip for source
#                             credits — sits BELOW the lower-third / bottom-right
#                             band so it never collides with names or footnotes)
# FADE_IN:    fade duration in seconds (default 0.5). Begins 0.3s into the
#             visible window so the eye registers the scene before text
#             appears — documentary convention.
# FONT_SIZE:  pixels (default 56)
#
# Override the font with the CAPTION_FONT env var:
#   CAPTION_FONT=/path/to/font.ttc caption_overlay.sh ...
#
# Italic runs: set CAPTION_ITALIC_FONT to a companion italic face and wrap the
# italic spans in *asterisks* (e.g. a Chicago citation's *journal*/*book* titles).
# Unset = asterisks stripped, whole line roman (unchanged for plain captions).
#   CAPTION_FONT=Times.ttf CAPTION_ITALIC_FONT=Times-Italic.ttf caption_overlay.sh ...
#
# Time-window the caption with CAPTION_START / CAPTION_END env vars (both
# in seconds from clip start). Unset = visible for the whole clip. Setting
# both gates the overlay via ffmpeg `enable=between(t,START,END)` and adds
# a symmetric fade-out ending at END. Use this for kinetic captions
# (chain several invocations with non-overlapping windows) or for a single
# attribution that should appear only during the opening beat.
#
# Writes the intermediate caption plate as a sidecar next to OUTPUT
# (OUTPUT_STEM.caption.png) so you can inspect or reuse it.
#
# Examples:
#   caption_overlay.sh tmp/kb_demo.mp4 "1920 · 法国 · 勤工俭学留法学生" tmp/captioned.mp4
#   caption_overlay.sh in.mp4 @notes/caption.txt out.mp4 top-third 0.8 64
#   CAPTION_START=2 CAPTION_END=4 \
#     caption_overlay.sh in.mp4 "摄影：作者" out.mp4 bottom-right

set -euo pipefail

usage() {
  sed -n '2,22p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage

INPUT_VIDEO="$1"
CAPTION_ARG="$2"
OUTPUT="$3"
POSITION="${4:-lower-third}"
FADE_IN="${5:-0.5}"
FONT_SIZE="${6:-56}"

FONT_PATH="${CAPTION_FONT:-/System/Library/Fonts/Supplemental/Songti.ttc}"
# Optional italic companion font. When set, text wrapped in *asterisks* renders
# in this font (roman elsewhere) — e.g. a Chicago citation's journal/book titles.
# When unset, asterisks are stripped and everything renders in FONT_PATH.
ITALIC_FONT_PATH="${CAPTION_ITALIC_FONT:-}"

[[ -f "$INPUT_VIDEO" ]] || { echo "caption_overlay: input not found: $INPUT_VIDEO" >&2; exit 1; }
[[ -f "$FONT_PATH"   ]] || { echo "caption_overlay: font not found: $FONT_PATH" >&2; exit 1; }
if [[ -n "$ITALIC_FONT_PATH" && ! -f "$ITALIC_FONT_PATH" ]]; then
  echo "caption_overlay: italic font not found, falling back to roman: $ITALIC_FONT_PATH" >&2
  ITALIC_FONT_PATH=""
fi

# Resolve CAPTION text: literal or @file.
if [[ "$CAPTION_ARG" == @* ]]; then
  CAPTION_FILE="${CAPTION_ARG#@}"
  [[ -f "$CAPTION_FILE" ]] || { echo "caption_overlay: caption file not found: $CAPTION_FILE" >&2; exit 1; }
  CAPTION_TEXT="$(cat "$CAPTION_FILE")"
else
  CAPTION_TEXT="$CAPTION_ARG"
fi

# Probe input video for dimensions and fps. r_frame_rate is a fraction
# like "30/1" or "30000/1001" — ffmpeg -framerate accepts that directly.
# Use the csv format's default comma separator; ffprobe rejects a literal
# space separator in the option string.
IFS=',' read -r W H FPS < <(ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate \
  -of csv=p=0 "$INPUT_VIDEO")

# Sidecar caption PNG next to the output for inspection/reuse.
OUTPUT_DIR="$(dirname "$OUTPUT")"
OUTPUT_STEM="$(basename "${OUTPUT%.*}")"
CAPTION_PNG="${OUTPUT_DIR}/${OUTPUT_STEM}.caption.png"
mkdir -p "$OUTPUT_DIR"

# Render the caption plate via Pillow. Values are passed through env vars so
# the heredoc body needs no shell-escaping of user text.
CAPTION="$CAPTION_TEXT" \
W="$W" H="$H" \
POSITION="$POSITION" \
FONT_SIZE="$FONT_SIZE" \
FONT_PATH="$FONT_PATH" \
ITALIC_FONT_PATH="$ITALIC_FONT_PATH" \
OUTPUT_PNG="$CAPTION_PNG" \
python3 - <<'PYEOF'
import os, sys
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("caption_overlay: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"])
H = int(os.environ["H"])
CAPTION = os.environ["CAPTION"]
POSITION = os.environ["POSITION"]
FONT_SIZE = int(os.environ["FONT_SIZE"])
FONT_PATH = os.environ["FONT_PATH"]
ITALIC_FONT_PATH = os.environ.get("ITALIC_FONT_PATH", "").strip()
OUTPUT = os.environ["OUTPUT_PNG"]

canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
draw = ImageDraw.Draw(canvas)
font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
ifont = ImageFont.truetype(ITALIC_FONT_PATH, FONT_SIZE) if ITALIC_FONT_PATH else None

# Split the caption into (text, font) runs. Text wrapped in *asterisks* uses the
# italic font; everything else the roman font. With no italic font, asterisks are
# stripped and the whole line is roman (behaviour unchanged for plain captions).
def parse_runs(s):
    if ifont is None:
        return [(s.replace("*", ""), font)]
    runs = []
    for i, seg in enumerate(s.split("*")):
        if seg:
            runs.append((seg, ifont if i % 2 == 1 else font))
    return runs or [("", font)]

runs = parse_runs(CAPTION)
stripped = CAPTION.replace("*", "")
# Advance-width sum across runs; height/top-bearing from the roman metrics.
tw = int(sum(draw.textlength(t, font=f) for t, f in runs))
bbox = draw.textbbox((0, 0), stripped, font=font)
th = bbox[3] - bbox[1]

pad_x, pad_y = 28, 16
box_w, box_h = tw + pad_x * 2, th + pad_y * 2
box_x = (W - box_w) // 2

# Position the plate. lower-third lifts proportionally to frame height so
# the caption sits at a consistent visual depth at any resolution. Corner
# positions (bottom-right / bottom-left) anchor the (already text-sized)
# plate to the edge with a small margin instead of centering horizontally.
margin = max(40, H // 24)
if POSITION == "lower-third":
    box_y = H - box_h - max(60, H // 12)
elif POSITION == "top-third":
    box_y = max(60, H // 12)
elif POSITION == "center":
    box_y = (H - box_h) // 2
elif POSITION == "bottom-right":
    box_y = H - box_h - max(60, H // 12)
    box_x = W - box_w - margin
elif POSITION == "bottom-left":
    box_y = H - box_h - max(60, H // 12)
    box_x = margin
elif POSITION == "credit":
    # Very-bottom reserved strip for source/provenance credits. Anchors BELOW
    # the lower-third / bottom-right band (those use the H//12 bottom margin),
    # so a credit never collides with a name caption or a footnote — the two
    # sit on different rows even when the credit runs long. Hugged tighter to
    # the bottom-left corner than the regular corner positions.
    box_y = H - box_h - max(18, H // 60)
    box_x = max(24, H // 60)
else:
    sys.exit(f"caption_overlay: unknown POSITION '{POSITION}' "
             f"(use lower-third|top-third|center|bottom-right|bottom-left|credit)")

draw.rectangle(
    [box_x, box_y, box_x + box_w, box_y + box_h],
    fill=(0, 0, 0, 140),
)
# Draw the runs left-to-right, advancing x by each run's text width. Subtracting
# bbox[0]/bbox[1] cancels the roman font's left/top side bearing so the glyphs sit
# flush inside the padded rectangle.
x = box_x + pad_x - bbox[0]
y = box_y + pad_y - bbox[1]
for t, f in runs:
    draw.text((x, y), t, font=f, fill=(255, 255, 255, 255))
    x += draw.textlength(t, font=f)
canvas.save(OUTPUT)
PYEOF

# Composite caption onto the video with a fade-in.
#
# overlay's `shortest=1` is critical: the caption PNG is looped (-loop 1),
# so without it the filter graph runs indefinitely and ffmpeg's top-level
# -shortest can't intervene. With shortest=1, overlay terminates when the
# video input ends.
#
# Time-windowed mode (CAPTION_START / CAPTION_END set):
#   - fade-in starts at CAPTION_START (no 0.3s settle — user-chosen time)
#   - fade-out ends at CAPTION_END
#   - overlay gated via enable=between(t,START,END) so the plate is fully
#     invisible outside the window.
# Persistent-from-START mode (only CAPTION_START set):
#   - fade-in starts at CAPTION_START, plate stays until clip end.
# Default mode (neither set):
#   - existing behavior: fade-in starts at t=0.3s, plate persists.
#
# -map "0:a?" copies audio if present and silently no-ops if the input has
# no audio stream.
CAPTION_START="${CAPTION_START:-}"
CAPTION_END="${CAPTION_END:-}"

if [[ -n "$CAPTION_START" && -n "$CAPTION_END" ]]; then
  ok=$(awk -v s="$CAPTION_START" -v e="$CAPTION_END" 'BEGIN { print (e > s) ? 1 : 0 }')
  [[ "$ok" == "1" ]] || { echo "caption_overlay: CAPTION_END must be > CAPTION_START" >&2; exit 1; }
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
