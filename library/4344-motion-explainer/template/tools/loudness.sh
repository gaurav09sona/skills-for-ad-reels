#!/usr/bin/env bash
# loudness.sh <in.mp4> <out_master.mp4> <out_share.mp4> [target_LUFS, default -14]
#
# Master: two-pass loudnorm in LINEAR mode (one fixed gain, no pumping) to the target (-14 LUFS suits Reels,
#         TikTok, Shorts and YouTube), true peak at or under TP (-1.5 dBTP), video stream copied untouched,
#         AAC 256k at 48 kHz, faststart. Renders come out quieter than the mix you built, so every final goes
#         through this.
# Share:  the master re-encoded with libx264 (audio copied, so the loudness is identical) and kept under
#         SHARE_MAX_MIB (30). Starts at CRF 23 and raises the CRF until it fits. A master already under the limit
#         is copied as it is.
# A film with no audio stream is copied to the master unchanged, then the share copy is made the same way.
#
# Tunables (environment): TP (-1.5), SHARE_MAX_MIB (30), CRF (23 start), CRF_MAX (35), PRESET (medium)
# Why the fallback: loudnorm linear=true silently falls back to dynamic mode when the gain it needs would push the
# true peak over the ceiling. The script reads normalization_type from the second pass and, if it went dynamic,
# redoes the master as a fixed gain into a peak limiter and measures again.
# Needs: bash, ffmpeg, node (Windows: Git Bash or WSL).
set -euo pipefail
IN="${1:?usage: loudness.sh <in> <out_master> <out_share> [target_LUFS]}"
MASTER="${2:?out_master missing}"; SHARE="${3:?out_share missing}"
T="${4:--14}"; TPC="${TP:--1.5}"
MAXB=$(node -e "console.log(Math.round(parseFloat(process.argv[1]) * 1048576))" -- "${SHARE_MAX_MIB:-30}")
CRF="${CRF:-23}"; CRF_MAX="${CRF_MAX:-35}"; PRESET="${PRESET:-medium}"
[ -f "$IN" ] || { echo "no such file: $IN" >&2; exit 2; }
abspath() { node -e "console.log(require('path').resolve(process.argv[1]))" -- "$1"; }
for o in "$MASTER" "$SHARE"; do [ "$(abspath "$o")" != "$(abspath "$IN")" ] || { echo "output would overwrite the input: $o" >&2; exit 2; }; done
mkdir -p "$(dirname "$MASTER")" "$(dirname "$SHARE")"
LOG="$(mktemp "${TMPDIR:-/tmp}/loudness.XXXXXX")"; trap 'rm -f "$LOG"' EXIT
size() { wc -c < "$1" | tr -d ' '; }
mib() { node -e "console.log((parseInt(process.argv[1]) / 1048576).toFixed(1))" -- "$1"; }

HAS_A=$(ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$IN" | tr -d '\r')
# the master keeps the input's length exactly (loudnorm can pad the audio tail by a few frames)
IDUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN" | tr -d '\r')
if [ -z "$HAS_A" ]; then
  cp "$IN" "$MASTER"; echo "master: no audio stream, copied as is  ->  $MASTER"
else
  # the last {...} block loudnorm printed, one key
  jkey() { node -e 'const s=require("fs").readFileSync(process.argv[1],"utf8"); const m=s.match(/\{[^{}]*"input_i"[^{}]*\}/g); console.log(JSON.parse(m[m.length-1])[process.argv[2]])' -- "$LOG" "$1"; }
  measure() {
    ffmpeg -hide_banner -nostats -i "$1" -vn -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | awk '/Summary:/{f=1} f && /^ *I:/{i=$2} f && /^ *LRA:/{l=$2} f && /^ *Peak:/{p=$2} END{print i, l, p}'
  }
  ffmpeg -hide_banner -nostats -i "$IN" -vn -af "loudnorm=I=${T}:TP=${TPC}:LRA=11:print_format=json" -f null - 2> "$LOG"
  MI=$(jkey input_i); MTP=$(jkey input_tp); MLRA=$(jkey input_lra); MTH=$(jkey input_thresh); OFF=$(jkey target_offset)
  LRA_T=$(node -e "console.log(Math.min(50, Math.max(11, Math.ceil(parseFloat(process.argv[1])) + 1)))" -- "$MLRA")
  echo "in:     I ${MI} LUFS, TP ${MTP} dBTP, LRA ${MLRA} LU  ->  target ${T} LUFS, TP ${TPC}, LRA ${LRA_T}"
  LN="loudnorm=I=${T}:TP=${TPC}:LRA=${LRA_T}:measured_I=${MI}:measured_TP=${MTP}:measured_LRA=${MLRA}:measured_thresh=${MTH}:offset=${OFF}:linear=true:print_format=json"
  ffmpeg -hide_banner -nostats -y -i "$IN" -map 0:v:0 -map 0:a:0 -c:v copy -af "$LN" -ar 48000 -c:a aac -b:a 256k -t "$IDUR" -movflags +faststart "$MASTER" 2> "$LOG"
  MODE=$(jkey normalization_type)
  if [ "$MODE" != "linear" ]; then
    GAIN=$(node -e "console.log((parseFloat(process.argv[1]) - parseFloat(process.argv[2])).toFixed(2))" -- "$T" "$MI")
    LIM=$(node -e "console.log(Math.pow(10, (parseFloat(process.argv[1]) - 0.5) / 20).toFixed(4))" -- "$TPC")
    echo "pass 2 went ${MODE} (the gain needed breaks the ${TPC} ceiling): redoing it as a fixed ${GAIN} dB into a limiter at ${LIM}"
    ffmpeg -hide_banner -nostats -y -i "$IN" -map 0:v:0 -map 0:a:0 -c:v copy \
      -af "volume=${GAIN}dB,alimiter=limit=${LIM}:attack=5:release=50:level=disabled" -ar 48000 -c:a aac -b:a 256k -t "$IDUR" -movflags +faststart "$MASTER" 2> "$LOG"
    MODE="fixed gain + limiter"
  fi
  read -r OI OLRA OTP <<< "$(measure "$MASTER")"
  VERD=$(node -e "const [i,t,p,c]=process.argv.slice(1).map(parseFloat); console.log(Math.abs(i-t)<=0.5 && p<=c+0.3 ? 'OK' : 'CHECK')" -- "$OI" "$T" "$OTP" "$TPC")
  echo "master: I ${OI} LUFS, TP ${OTP} dBTP, LRA ${OLRA} LU, mode ${MODE}, ${VERD}  ->  ${MASTER} ($(mib "$(size "$MASTER")") MiB)"
fi

SZ=$(size "$MASTER")
if [ "$SZ" -le "$MAXB" ]; then
  cp "$MASTER" "$SHARE"
  echo "share:  the master is already under $((MAXB / 1048576)) MiB, copied  ->  ${SHARE}"
else
  while :; do
    ffmpeg -hide_banner -nostats -y -i "$MASTER" -map 0:v:0 -map "0:a:0?" -c:v libx264 -preset "$PRESET" -crf "$CRF" -pix_fmt yuv420p \
      -c:a copy -movflags +faststart "$SHARE" 2> "$LOG"
    SZ=$(size "$SHARE")
    echo "share:  CRF ${CRF} -> $(mib "$SZ") MiB"
    [ "$SZ" -le "$MAXB" ] && break
    [ "$CRF" -ge "$CRF_MAX" ] && { echo "share still over $((MAXB / 1048576)) MiB at CRF ${CRF_MAX}: shorten it, or raise SHARE_MAX_MIB" >&2; exit 1; }
    # each +1 CRF saves about 11 percent: jump straight to the step that should fit
    CRF=$(node -e "const [c,s,m,x]=process.argv.slice(1).map(Number); console.log(Math.min(x, c + Math.max(1, Math.ceil(Math.log(s*1.03/m)/Math.log(1.12)))))" -- "$CRF" "$SZ" "$MAXB" "$CRF_MAX")
  done
  echo "share:  ${SHARE} at CRF ${CRF}"
fi
