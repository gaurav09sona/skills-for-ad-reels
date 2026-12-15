#!/usr/bin/env bash
# burn_caps_clean.sh — burn CLEAN CAPS subtitles onto a finished video from an
# .srt using ffmpeg + libass: bold WHITE text, black OUTLINE + soft shadow,
# bottom-centre, NO plate. Text is uppercased Unicode-correctly via python3.
#
# ffmpeg renders SRT on a 384x288 subtitle grid, so values are fractions of 288:
# fontsize 13 ~= 4.5% of frame height, marginv 34 ~= bottom 12%. Do NOT pass
# marginv >= 90 (parks captions mid-frame).
set -euo pipefail

IN=""; SRT=""; OUT=""; FONT="DejaVu Sans"; FONTSDIR=""; FONTSIZE="13"
MARGINV="34"; OUTLINE="2"; SHADOW="1"

usage() { grep '^#' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
[[ $# -eq 0 ]] && usage 1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --in) IN="$2"; shift 2 ;;
    --srt) SRT="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --font) FONT="$2"; shift 2 ;;
    --fontsdir) FONTSDIR="$2"; shift 2 ;;
    --fontsize) FONTSIZE="$2"; shift 2 ;;
    --marginv) MARGINV="$2"; shift 2 ;;
    --outline) OUTLINE="$2"; shift 2 ;;
    --shadow) SHADOW="$2"; shift 2 ;;
    -h|--help) usage ;;
    *) echo "unknown arg: $1" >&2; usage 1 ;;
  esac
done

for b in ffmpeg python3; do command -v "$b" >/dev/null 2>&1 || { echo "ERROR: '$b' not found" >&2; exit 1; }; done
[[ -f "$IN" && -f "$SRT" && -n "$OUT" ]] || { echo "ERROR: need --in video --srt file --out file" >&2; exit 1; }
ffmpeg -hide_banner -filters 2>/dev/null | grep -q ' subtitles ' \
  || { echo "ERROR: this ffmpeg has no libass; cannot burn clean captions" >&2; exit 1; }

# Uppercase .srt text Unicode-correctly (timings untouched).
CAPS_SRT="${SRT%.srt}.caps.srt"
python3 - "$SRT" "$CAPS_SRT" <<'PY'
import sys
src, dst = sys.argv[1], sys.argv[2]
out = []
for line in open(src, encoding="utf-8"):
    s = line.rstrip("\n")
    if s and "-->" not in s and not s.strip().isdigit():
        s = s.upper()
    out.append(s)
open(dst, "w", encoding="utf-8").write("\n".join(out) + "\n")
PY

FONTSRC=""
[[ -n "$FONTSDIR" && -d "$FONTSDIR" ]] && FONTSRC=",Fontsdir=$FONTSDIR"

ffmpeg -hide_banner -loglevel error -y -i "$IN" -vf \
  "subtitles=${CAPS_SRT}:force_style='FontName=${FONT}${FONTSRC},FontSize=${FONTSIZE},MarginV=${MARGINV},Outline=${OUTLINE},Shadow=${SHADOW},PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000'" \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -c:a copy "$OUT"

echo "wrote $OUT (clean caps, fontsize=$FONTSIZE marginv=$MARGINV)"
