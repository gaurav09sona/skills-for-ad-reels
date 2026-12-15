#!/usr/bin/env bash
# Evens out and normalizes every voiceover clip in public/audio to -16 LUFS, in place.
# Needs a full ffmpeg (brew install ffmpeg): Remotion's bundled one lacks these filters.
# Commit the raw recordings first, so `git checkout public/audio` restores them.
set -euo pipefail
cd "$(dirname "$0")/../public/audio"
TMP=$(mktemp -d)
for f in *.wav *.m4a *.mp3 *.aac; do
  [ -e "$f" ] || continue
  ffmpeg -v error -y -i "$f" \
    -af "highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=10:release=150:makeup=4,loudnorm=I=-16:TP=-1.5:LRA=11" \
    -ar 48000 "$TMP/$f"
  mv "$TMP/$f" "$f"
  printf '%s ' "$f"
  ffmpeg -hide_banner -nostats -i "$f" -af ebur128 -f null - 2>&1 | grep -E '^\s+I:' | tail -1
done
