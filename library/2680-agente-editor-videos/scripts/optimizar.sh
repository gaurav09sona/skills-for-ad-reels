#!/bin/bash
# Baja el PESO de un video sin perder calidad visible. Recomprime con CRF (calidad constante),
# conservando resolución y fps. Reporta tamaño antes/después.
#
# Uso:
#   optimizar.sh <entrada> [salida]                 # default: x264 CRF 23, preset slow
#   optimizar.sh <entrada> [salida] --crf 24        # más chico (sube CRF = más compresión)
#   optimizar.sh <entrada> [salida] --h265          # HEVC/x265 (≈30-50% más chico, tarda más)
#   optimizar.sh <entrada> [salida] --preset veryslow
# Notas:
#   - CRF: 18=casi lossless, 22-24=excelente para pantalla/talking-head, 26+=empieza a notarse.
#   - Conserva resolución y fps. El audio se recomprime a AAC 160k (o -c:a copy con --keep-audio).
set -e

IN=""; OUT=""; CRF=""; PRESET="slow"; CODEC="libx264"; KEEP_AUDIO=0
while [ "$#" -gt 0 ]; do
  case "$1" in
    --crf) CRF="$2"; shift 2;;
    --preset) PRESET="$2"; shift 2;;
    --h265|--hevc) CODEC="libx265"; shift;;
    --keep-audio) KEEP_AUDIO=1; shift;;
    *) if [ -z "$IN" ]; then IN="$1"; elif [ -z "$OUT" ]; then OUT="$1"; fi; shift;;
  esac
done

[ -f "$IN" ] || { echo "uso: optimizar.sh <entrada> [salida] [--crf N] [--h265] [--preset P]"; exit 1; }
if [ -z "$CRF" ]; then [ "$CODEC" = "libx265" ] && CRF=28 || CRF=23; fi
if [ -z "$OUT" ]; then
  DIR="$(cd "$(dirname "$IN")" && pwd)"; BASE="$(basename "${IN%.*}")"
  OUT="$DIR/${BASE}_opt.mp4"
fi

size_mb() { echo "scale=1; $(stat -f%z "$1" 2>/dev/null || stat -c%s "$1") / 1048576" | bc; }
IN_MB=$(size_mb "$IN")
echo "  [optimizar] $IN  ($IN_MB MB)"
echo "  [optimizar] codec=$CODEC crf=$CRF preset=$PRESET → $(basename "$OUT")"

AUDIO_ARGS=(-c:a aac -b:a 160k)
[ "$KEEP_AUDIO" = "1" ] && AUDIO_ARGS=(-c:a copy)
TAG=(); [ "$CODEC" = "libx265" ] && TAG=(-tag:v hvc1)   # compatibilidad Apple/QuickTime

ffmpeg -y -v error -stats -i "$IN" \
  -c:v "$CODEC" -crf "$CRF" -preset "$PRESET" -pix_fmt yuv420p "${TAG[@]}" \
  "${AUDIO_ARGS[@]}" -movflags +faststart "$OUT"

OUT_MB=$(size_mb "$OUT")
# porcentaje ahorrado: hacer la división CON escala (si no, bc trunca a 0)
SAVED=$(echo "scale=0; ($IN_MB - $OUT_MB) * 100 / $IN_MB" | bc 2>/dev/null || echo "?")
echo "  [optimizar] OK: $IN_MB MB → $OUT_MB MB  (−${SAVED}%)"