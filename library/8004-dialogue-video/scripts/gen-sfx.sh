#!/usr/bin/env bash
# Synthesize 3 minimal SFX into the given directory.
# Usage: bash gen-sfx.sh <output-dir>
set -e
OUT="${1:?missing output dir}"
mkdir -p "$OUT"

# whoosh: filtered white noise sweep (0.5s, low→high passband)
ffmpeg -y -hide_banner -loglevel error \
  -f lavfi -i "anoisesrc=color=brown:amplitude=0.5:duration=0.5" \
  -af "highpass=f=300, lowpass=f=3000, afade=t=in:d=0.05, afade=t=out:st=0.3:d=0.2, volume=0.7" \
  "$OUT/whoosh.wav"

# ding: 1200Hz sine + harmonic, exponential decay (0.6s)
ffmpeg -y -hide_banner -loglevel error \
  -f lavfi -i "sine=frequency=1200:duration=0.6" \
  -f lavfi -i "sine=frequency=2400:duration=0.6" \
  -filter_complex "[0:a]volume=0.6[s1];[1:a]volume=0.25[s2];[s1][s2]amix=inputs=2,afade=t=out:st=0.05:d=0.55" \
  "$OUT/ding.wav"

# pop: short noise burst (0.08s)
ffmpeg -y -hide_banner -loglevel error \
  -f lavfi -i "anoisesrc=color=pink:amplitude=0.8:duration=0.1" \
  -af "highpass=f=400, lowpass=f=2500, afade=t=in:d=0.005, afade=t=out:st=0.02:d=0.07, volume=0.5" \
  "$OUT/pop.wav"

echo "✓ SFX generated in $OUT"
ls -lh "$OUT"
