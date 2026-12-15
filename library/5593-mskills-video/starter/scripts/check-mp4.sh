#!/bin/sh
set -eu
f="$1"
echo "== stream"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,color_space -of compact "$f"
echo "== black / frozen (the end hold is expected)"
ffmpeg -nostats -i "$f" -vf "blackdetect=d=0.3,freezedetect=n=0.003:d=2" -an -f null - 2>&1 | grep -E "black_start|freeze_start|freeze_duration" || echo "none"
echo "== frozen picture over 1.5 s (the final hold excluded)"
dur_v=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
ffmpeg -nostats -i "$f" -vf "freezedetect=n=0.003:d=1.5" -an -f null - 2>&1 | awk -v d="$dur_v" '/freeze_start/{s=$NF} /freeze_duration/{if (s + $NF < d - 0.1) {n++; printf "  frozen %.2f s at %.2f s\n", $NF, s}} END{if (n) {printf "FAIL %d frozen stretches; each shot needs something that moves or changes\n", n} else print "ok"}'
echo "== end hold (>= 2 s completely still; skipped with --loop)"
[ "${2:-}" = "--loop" ] && echo "loop: no end hold" || ffmpeg -nostats -i "$f" -vf "freezedetect=n=0.001:d=0.5" -an -f null - 2>&1 | awk -v d="$dur_v" '/freeze_start/{s=$NF; e=d; held=1} /freeze_end/{e=$NF} END{h=(held && e >= d - 0.1) ? d - s : 0; printf "  final hold %.2f s\n", h; if (h < 2) print "FAIL the end hold is under 2 s"; else print "ok"}'
echo "== hook: something moves in every second of the first 2 s"
ffmpeg -nostats -t 2 -i "$f" -vf "freezedetect=n=0.003:d=1" -an -f null - 2>&1 | grep -E "freeze_start" && echo "FAIL a full second with nothing moving in the opening" || echo "ok"
echo "== dip to black at cuts (luma under 40 % of the frames 8 before and after)"
ffmpeg -nostats -i "$f" -vf "scale=160:-1,signalstats,metadata=print:key=lavfi.signalstats.YAVG" -an -f null - 2>&1 |
  awk -F= '/pts_time:/{sub(/.*pts_time:/, ""); at=$1+0} /lavfi.signalstats.YAVG=/{k++; y[k]=$2; ts[k]=at} END {if (!k) {print "FAIL could not read the luma of any frame"; exit} n=0; for (i=9;i<=k-8;i++) { if (y[i] < 0.4*y[i-8] && y[i] < 0.4*y[i+8] && y[i-8] > 20) { n++; if (n<6) printf "  dip at %.2f s\n", ts[i] } } if (n) printf "FAIL %d dipped frames\n", n; else print "ok" }'
echo "== loudness (target -14 LUFS integrated, true peak <= -1 dBTP)"
if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$f" | grep -q .; then
  ffmpeg -nostats -i "$f" -af ebur128=peak=true -f null - 2>&1 | awk '/^ +I:/{i=$2; print} /^ +Peak:/{p=$2; print}
    END { if (i == "" || p == "") { print "FAIL could not measure the loudness"; exit }
          if (p != "-inf" && p + 0 > -1) printf "FAIL true peak %s dBTP is over -1 dBTP: run scripts/master.sh\n", p
          if (i + 14 > 1 || i + 14 < -1) printf "FAIL integrated loudness %s LUFS is more than 1 LU from -14: run scripts/master.sh; if master already ran, lower the loudest effects in the mix first\n", i }'
else
  echo "no audio track"
fi
if ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$f" | grep -q .; then
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  echo "== digital silence (< -60 dBFS for 0.2 s, outside the last 1.5 s)"
  ffmpeg -nostats -i "$f" -af silencedetect=n=-60dB:d=0.2 -f null - 2>&1 | grep -o "silence_start: [0-9.]*" |
    awk -v d="$dur" '{ if ($2 < d-1.5) { print "FAIL silence at " $2 " s"; bad=1 } } END { if (!bad) print "ok" }'
  echo "== level per tenth (the arc: the turn should be the loudest outside the end card)"
  for i in 0 1 2 3 4 5 6 7 8 9; do
    s=$(awk -v d="$dur" -v i="$i" 'BEGIN { printf "%.3f", d * i / 10 }'); t=$(awk -v d="$dur" 'BEGIN { printf "%.3f", d / 10 }')
    level=$(ffmpeg -nostats -ss "$s" -t "$t" -i "$f" -vn -af volumedetect -f null - 2>&1 | grep -o "mean_volume: [-0-9.inf]* dB" || true)
    if [ -n "$level" ]; then printf "  %4.1f s  %s\n" "$s" "$level"; else echo "FAIL could not measure the level at $s s"; fi
  done
fi
