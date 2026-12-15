#!/bin/sh
set -eu
if [ $# -ne 3 ]; then
  echo "usage: sh scripts/arc-check.sh <music_stem.wav> <turn_start_s> <turn_end_s>"
  echo "stem: npx remotion render <Id> out/music.wav --codec=wav --props='{\"music\":\"music.wav\",\"stems\":\"music\"}'"
  exit 2
fi
f="$1"; t0="$2"; t1="$3"
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" || true)
if ! awk -v a="$t0" -v b="$t1" -v d="$dur" 'BEGIN { exit !(d + 0 > 0 && a + 0 >= 0 && b + 0 > a + 0 && a + 0 < d + 0) }'; then
  echo "FAIL turn window $t0-$t1 s does not fit the ${dur:-unreadable} s stem (need 0 <= start < end and start before the end of the stem)"; exit 1
fi
mean() { ffmpeg -nostats -ss "$1" -t "$2" -i "$f" -af volumedetect -f null - 2>&1 | sed -n 's/.*mean_volume: \([-0-9.inf]*\) dB/\1/p'; }
setup=$(mean 0 "$(awk -v d="$dur" 'BEGIN { printf "%.3f", d * 0.4 }')")
turn=$(mean "$t0" "$(awk -v a="$t0" -v b="$t1" 'BEGIN { printf "%.3f", b - a }')")
if [ -z "$setup" ] || [ -z "$turn" ]; then
  echo "FAIL could not measure the music stem (setup '${setup}', turn '${turn}')"; exit 1
fi
awk -v s="$setup" -v t="$turn" -v t0="$t0" -v t1="$t1" 'BEGIN {
  if (s == "-inf") s = -120; if (t == "-inf") t = -120
  printf "music stem: setup (first 40 pct) %.1f dB, turn %s-%s s %.1f dB, lift %.1f dB (need 4 or more)\n", s, t0, t1, t, t - s
  if (t - s >= 4) print "ok"; else { print "FAIL the turn is not 4 dB above the setup; raise music on the turn scene or lower it in the setup"; exit 1 }
}'
