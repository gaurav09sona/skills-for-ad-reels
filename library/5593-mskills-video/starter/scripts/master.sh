#!/bin/sh
# usage: sh scripts/master.sh out/raw.mp4 out/final.mp4  — two-pass loudnorm to -14 LUFS, a limiter on the 4x upsampled signal, then the AAC file's true peak is measured and re-encoded with a lower limit until it is at or under -1 dBTP (exit 1 if it never is; exit 3, file kept, if the integrated loudness ends more than 1 LU from -14), video copied
set -e
in="$1"; out="$2"
m=$(ffmpeg -nostats -i "$in" -af loudnorm=I=-14:TP=-2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
v() { echo "$m" | grep "\"$1\"" | sed 's/.*: "\(.*\)".*/\1/'; }
if [ "$(v input_i)" = "-inf" ] || [ -z "$(v input_i)" ]; then
  echo "no audio level to normalise (silent or no track): video copied, audio as is"
  ffmpeg -loglevel error -y -i "$in" -c copy -movflags +faststart "$out"; exit 0
fi
encode() {
  ffmpeg -loglevel error -y -i "$in" -c:v copy \
    -af "loudnorm=I=-14:TP=-2:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=192000,alimiter=limit=$1:attack=1:release=50:level=false,aresample=48000" \
    -c:a aac -b:a 192k -movflags +faststart "$out"
}
levels() { ffmpeg -nostats -i "$out" -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):'; }
under() { awk -v p="$1" 'BEGIN { exit !(p != "" && p + 0 <= -1) }'; }
for limit in 0.79 0.71 0.63 0.56 0.5; do
  encode "$limit"
  measured=$(levels || true)
  peak=$(printf '%s\n' "$measured" | awk '/Peak:/{print $2}')
  loud=$(printf '%s\n' "$measured" | awk '/I:/{print $2}')
  under "$peak" && break
done
printf '%s\n' "$measured"
under "$peak" || { echo "FAIL true peak $peak dBTP after mastering, over -1 dBTP even with the limiter at -6 dB; lower the loudest effect in the mix"; exit 1; }
awk -v i="$loud" 'BEGIN { exit !(i != "" && i + 14 <= 1 && i + 14 >= -1) }' || { echo "FAIL integrated loudness $loud LUFS after mastering, more than 1 LU from -14: the loudest hits leave no room under the true peak, so lower the loudest effects in the mix (or raise the bed under them) and run scripts/master.sh again"; exit 3; }
