#!/bin/bash
# Une (concatena) varios clips en uno, "bien pegado" (sin glitch ni desync en la unión).
# Auto-detecta: si TODOS los clips comparten codec/resolución/fps/pixfmt/audio → concat sin recomprimir
# (lossless, instantáneo). Si difieren → los normaliza a un mismo formato y recomprime (CRF 18, casi sin pérdida).
#
# Uso:
#   pegar.sh <salida.mp4> <clip1> <clip2> [clip3 ...]
#   pegar.sh --reencode <salida.mp4> <clip1> <clip2> ...   # fuerza recompresión (usar si la unión "copy" da glitch)
set -e

FORCE_REENCODE=0
if [ "$1" = "--reencode" ]; then FORCE_REENCODE=1; shift; fi

OUT="$1"; shift
if [ -z "$OUT" ] || [ "$#" -lt 2 ]; then
  echo "uso: pegar.sh [--reencode] <salida.mp4> <clip1> <clip2> [clip3 ...]"; exit 1
fi
CLIPS=("$@")

probe() { ffprobe -v error -select_streams "$1" -show_entries "$2" -of default=nw=1:nk=1 "$3" 2>/dev/null | head -1; }

# firma de cada clip (codec+WxH+fps+pixfmt | audio codec+sr+ch)
sig_of() {
  local f="$1"
  local vc; vc=$(probe v:0 stream=codec_name "$f")
  local w;  w=$(probe v:0 stream=width "$f")
  local h;  h=$(probe v:0 stream=height "$f")
  local fr; fr=$(probe v:0 stream=r_frame_rate "$f")
  local pf; pf=$(probe v:0 stream=pix_fmt "$f")
  local ac; ac=$(probe a:0 stream=codec_name "$f")
  local sr; sr=$(probe a:0 stream=sample_rate "$f")
  local ch; ch=$(probe a:0 stream=channels "$f")
  echo "${vc}|${w}x${h}|${fr}|${pf}|${ac}|${sr}|${ch}"
}

FIRST_SIG=$(sig_of "${CLIPS[0]}")
UNIFORM=1
HAS_AUDIO=1
for c in "${CLIPS[@]}"; do
  [ -f "$c" ] || { echo "ERROR: no existe $c"; exit 1; }
  s=$(sig_of "$c")
  [ "$s" = "$FIRST_SIG" ] || UNIFORM=0
  [ -n "$(probe a:0 stream=codec_name "$c")" ] || HAS_AUDIO=0
done

echo "  [pegar] ${#CLIPS[@]} clips → $OUT"
echo "  [pegar] firma clip1: $FIRST_SIG"

if [ "$UNIFORM" = "1" ] && [ "$FORCE_REENCODE" = "0" ]; then
  echo "  [pegar] clips uniformes → concat SIN recomprimir (lossless)"
  LIST=$(mktemp /tmp/pegar_XXXX.txt)
  for c in "${CLIPS[@]}"; do
    printf "file '%s'\n" "$(cd "$(dirname "$c")" && pwd)/$(basename "$c")" >> "$LIST"
  done
  # +genpts evita saltos de timestamp en la unión
  if ffmpeg -y -v error -f concat -safe 0 -fflags +genpts -i "$LIST" -c copy -movflags +faststart "$OUT"; then
    rm -f "$LIST"; echo "  [pegar] OK (copy)"; exit 0
  fi
  rm -f "$LIST"
  echo "  [pegar] copy falló → cae a recompresión normalizada"
fi

echo "  [pegar] clips distintos (o --reencode) → normalizando + recomprimiendo"
# target: mayor ancho/alto entre los clips, fps 30
TW=0; TH=0
for c in "${CLIPS[@]}"; do
  w=$(probe v:0 stream=width "$c"); h=$(probe v:0 stream=height "$c")
  [ "${w:-0}" -gt "$TW" ] && TW=$w
  [ "${h:-0}" -gt "$TH" ] && TH=$h
done
# asegurar par (libx264 lo exige)
TW=$(( (TW/2)*2 )); TH=$(( (TH/2)*2 ))
FPS=30
echo "  [pegar] target ${TW}x${TH} @ ${FPS}fps"

INPUTS=(); FILTER=""; MAPS=""
i=0
for c in "${CLIPS[@]}"; do
  INPUTS+=(-i "$c")
  FILTER+="[${i}:v]scale=${TW}:${TH}:force_original_aspect_ratio=decrease,pad=${TW}:${TH}:(ow-iw)/2:(oh-ih)/2,fps=${FPS},setsar=1,format=yuv420p[v${i}];"
  if [ "$HAS_AUDIO" = "1" ]; then
    FILTER+="[${i}:a]aresample=48000,aformat=channel_layouts=stereo[a${i}];"
    MAPS+="[v${i}][a${i}]"
  else
    MAPS+="[v${i}]"
  fi
  i=$((i+1))
done

if [ "$HAS_AUDIO" = "1" ]; then
  FILTER+="${MAPS}concat=n=${#CLIPS[@]}:v=1:a=1[v][a]"
  ffmpeg -y -v error "${INPUTS[@]}" -filter_complex "$FILTER" \
    -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p \
    -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$OUT"
else
  echo "  [pegar] AVISO: algún clip no tiene audio → salida sin audio"
  FILTER+="${MAPS}concat=n=${#CLIPS[@]}:v=1:a=0[v]"
  ffmpeg -y -v error "${INPUTS[@]}" -filter_complex "$FILTER" \
    -map "[v]" -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart "$OUT"
fi
echo "  [pegar] OK (recomprimido)"