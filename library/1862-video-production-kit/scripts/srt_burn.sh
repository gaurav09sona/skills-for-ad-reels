#!/usr/bin/env bash
# srt_burn.sh — burn an entire SRT into a video in a single ffmpeg pass.
#
# subtitle_burn.sh handles one cue per invocation and re-encodes each time;
# chaining N calls for a multi-cue SRT is reliable but slow (each re-encode
# pays the full input cost). This script pre-renders one PNG plate per cue
# via Pillow, then composites all N overlays in a single ffmpeg call with
# per-cue `enable=between(t, start, end)` — one re-encode total.
#
# For very long SRTs (50+ cues) ffmpeg's overlay chain can get heavy; chain
# subtitle_burn.sh instead in that regime.
#
# Bilingual cues: SRT format already supports multi-line text. Put EN on the
# first line and ZH (or any second language) on the second. The plate renders
# both lines stacked.
#
# Usage:
#   srt_burn.sh INPUT_VIDEO INPUT_SRT OUTPUT [POSITION] [FONT_SIZE]
#
# POSITION:  bottom (default) | top | center
# FONT_SIZE: pixels (default 40 for bilingual; 48 for single-line subtitle)
#
# Override the font via SUBTITLE_FONT env var (default Songti.ttc):
#   SUBTITLE_FONT=/path/to/font.ttc srt_burn.sh in.mp4 cues.srt out.mp4
#
# Output preserves input audio (stream-copied).
#
# Examples:
#   srt_burn.sh clip.mp4 master.srt clip_subbed.mp4
#   srt_burn.sh clip.mp4 master.srt out.mp4 bottom 44
#   srt_burn.sh clip.mp4 master.srt out.mp4 top 36

set -euo pipefail

usage() {
  sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage

INPUT="$1"
SRT="$2"
OUTPUT="$3"
POSITION="${4:-bottom}"
FONT_SIZE="${5:-40}"

FONT_PATH="${SUBTITLE_FONT:-/System/Library/Fonts/Supplemental/Songti.ttc}"

[[ -f "$INPUT" ]]     || { echo "srt_burn: input not found: $INPUT" >&2; exit 1; }
[[ -f "$SRT" ]]       || { echo "srt_burn: srt not found: $SRT" >&2; exit 1; }
[[ -f "$FONT_PATH" ]] || { echo "srt_burn: font not found: $FONT_PATH" >&2; exit 1; }

IFS=',' read -r W H FPS < <(ffprobe -v error -select_streams v:0 \
  -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$INPUT")
VID_DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$INPUT")

WORK="$(dirname "$OUTPUT")"
STEM="$(basename "${OUTPUT%.*}")"
PLATE_DIR="$WORK/${STEM}.srt_plates"
mkdir -p "$PLATE_DIR"

# Pre-render one PNG plate per SRT cue + a JSON manifest of timings.
SRT="$SRT" W="$W" H="$H" POSITION="$POSITION" FONT_SIZE="$FONT_SIZE" \
FONT_PATH="$FONT_PATH" PLATE_DIR="$PLATE_DIR" \
python3 - <<'PYEOF' > "$PLATE_DIR/cues.tsv"
import os, sys, re, json
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("srt_burn: Pillow is not installed. Run: pip3 install --user Pillow")

W = int(os.environ["W"]); H = int(os.environ["H"])
POSITION = os.environ["POSITION"]
FONT_SIZE = int(os.environ["FONT_SIZE"])
FONT_PATH = os.environ["FONT_PATH"]
PLATE_DIR = os.environ["PLATE_DIR"]

def parse_srt(path):
    out = []
    blocks = open(path, encoding="utf-8").read().strip().split("\n\n")
    for b in blocks:
        lines = b.strip().split("\n")
        if len(lines) < 3:
            continue
        m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)\s+-->\s+(\d+):(\d+):(\d+)[,.](\d+)", lines[1])
        if not m:
            continue
        a = [int(x) for x in m.groups()]
        s = a[0]*3600 + a[1]*60 + a[2] + a[3]/1000
        e = a[4]*3600 + a[5]*60 + a[6] + a[7]/1000
        out.append((s, e, lines[2:]))
    return out

font = ImageFont.truetype(FONT_PATH, FONT_SIZE)

def measure_line(draw, s):
    b = draw.textbbox((0, 0), s, font=font); return b[2]-b[0], b[3]-b[1]

def wrap(draw, text, max_w):
    lines = []
    for para in text.split("\n"):
        if not para:
            lines.append(""); continue
        tokens = para.split(" ") if " " in para else list(para)
        joiner = " " if " " in para else ""
        line = ""
        for tok in tokens:
            cand = (line + joiner + tok) if line else tok
            if measure_line(draw, cand)[0] <= max_w:
                line = cand
            else:
                if line: lines.append(line)
                line = tok
        if line: lines.append(line)
    return lines

cues = parse_srt(os.environ["SRT"])
for i, (s, e, text_lines) in enumerate(cues, 1):
    text = "\n".join(text_lines)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    max_text_w = int(W * 0.85)
    lines = wrap(draw, text, max_text_w)
    line_h = int(FONT_SIZE * 1.35)
    text_h = line_h * len(lines)
    pad_x, pad_y = 28, 14
    widest = max((measure_line(draw, ln)[0] for ln in lines), default=0)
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
        sys.exit(f"srt_burn: unknown POSITION '{POSITION}' (use bottom|top|center)")
    draw.rectangle([box_x, box_y, box_x+box_w, box_y+box_h], fill=(0, 0, 0, 170))
    y = box_y + pad_y
    for ln in lines:
        lw, _ = measure_line(draw, ln)
        x = box_x + (box_w - lw) // 2
        b = draw.textbbox((0, 0), ln, font=font)
        draw.text((x - b[0], y - b[1]), ln, font=font, fill=(255, 255, 255, 255))
        y += line_h
    plate = f"{PLATE_DIR}/cue_{i:04d}.png"
    canvas.save(plate)
    print(f"{i}\t{s:.3f}\t{e:.3f}\t{plate}")
PYEOF

CUE_COUNT=$(wc -l < "$PLATE_DIR/cues.tsv" | tr -d ' ')
[[ "$CUE_COUNT" -gt 0 ]] || { echo "srt_burn: no cues parsed from $SRT" >&2; exit 1; }

# Build the ffmpeg filter chain: video → overlay plate_1 with enable → overlay plate_2 → ...
INPUTS=( -i "$INPUT" )
FADE_EDGE="0.2"
FILTER_PARTS=()
LAST="[0:v]"
i=0
while IFS=$'\t' read -r idx start end plate; do
  i=$((i+1))
  # Each plate spans the FULL video; the fade in/out (below) gates visibility
  # to [start,end]. Using -t "$end" + overlay shortest=1 truncated the output
  # to the first cue's end time.
  INPUTS+=( -loop 1 -framerate "${FPS%%/*}" -t "$VID_DUR" -i "$plate" )
  fade_out_st=$(awk -v e="$end" -v f="$FADE_EDGE" 'BEGIN { printf "%.3f", e - f }')
  # The fade keeps plate alpha at 0 outside [start,end], so we can omit the
  # enable= flag on the overlay (it would conflict with the alpha fade).
  FILTER_PARTS+=("[$i:v]format=rgba,fade=in:st=${start}:d=${FADE_EDGE}:alpha=1,fade=out:st=${fade_out_st}:d=${FADE_EDGE}:alpha=1[p${i}]")
  NEW_LAST="[v${i}]"
  if (( i < CUE_COUNT )); then
    FILTER_PARTS+=("${LAST}[p${i}]overlay=0:0:format=auto:shortest=1${NEW_LAST}")
  else
    FILTER_PARTS+=("${LAST}[p${i}]overlay=0:0:format=auto:shortest=1[vout]")
  fi
  LAST="${NEW_LAST}"
done < "$PLATE_DIR/cues.tsv"

# Join parts with semicolons
FILTER=""
for p in "${FILTER_PARTS[@]}"; do
  FILTER="${FILTER}${p};"
done
FILTER="${FILTER%;}"

ffmpeg -y -loglevel error "${INPUTS[@]}" \
  -filter_complex "$FILTER" \
  -map "[vout]" -map "0:a?" -c:a copy \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -movflags +faststart \
  "$OUTPUT"

echo "srt_burn: ${OUTPUT} (${CUE_COUNT} cues, one re-encode, plates in ${PLATE_DIR})" >&2
