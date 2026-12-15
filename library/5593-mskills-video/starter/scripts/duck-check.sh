#!/bin/sh
# usage: sh scripts/duck-check.sh out/vo.wav out/music.wav [min dB]  — speech level vs the music under it, from the stems, in 0.1 s windows where the voice speaks
vo=$1; mu=$2; min=${3:-10}
rms() { ffmpeg -nostats -i "$1" -af "aresample=48000,asetnsamples=4800,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level" -f null - 2>&1 |
  awk '/pts_time/{sub(/.*pts_time:/, ""); t=$1} /RMS_level/{sub(/.*=/, ""); printf "%.1f %s\n", t, $1}'; }
rms "$vo" > /tmp/duck-vo.$$; rms "$mu" > /tmp/duck-mu.$$
awk -v min="$min" '
  NR == FNR { if ($2 != "-inf" && $2 > -45) speech[$1] = $2; next }
  ($1 in speech) { v += 10 ^ (speech[$1] / 10); if ($2 != "-inf") m += 10 ^ ($2 / 10); n++ }
  END { if (!n) { print "FAIL no speech windows: the vo stem has no 0.1 s window over -45 dB RMS"; exit 1 }
        if (!m) { printf "while speaking (%d windows of 0.1 s): music silent\nok\n", n; exit 0 }
        V = 10 * log(v / n) / log(10); M = 10 * log(m / n) / log(10); d = V - M
        printf "while speaking (%d windows of 0.1 s): speech %.1f dB RMS, music %.1f dB RMS, gap %.1f dB (need >= %s)\n", n, V, M, d, min
        if (d < min) { print "FAIL music too close to the voice"; exit 1 } print "ok" }
' /tmp/duck-vo.$$ /tmp/duck-mu.$$; s=$?; rm -f /tmp/duck-vo.$$ /tmp/duck-mu.$$; exit $s
