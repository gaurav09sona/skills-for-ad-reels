#!/usr/bin/env bash
# §9 tactile foley, synthesised — no library, no licensing, nothing to
# redistribute, deterministic like the rest of the visual path.
#
#   bash scripts/make-foley.sh [outdir]
#
# Default outdir is public/vox-assets/foley, which is where components/Foley.tsx
# expects them. Requires ffmpeg on PATH.
#
# These are a starting point, not a sound design. If you have a real foley
# library, drop those files in with the same names and delete this script —
# §9 is emphatic that the sound is what makes the work satisfying, and shaped
# noise is the floor, not the ceiling.
set -euo pipefail

OUT="${1:-public/vox-assets/foley}"
mkdir -p "$OUT"
command -v ffmpeg >/dev/null || { echo "ffmpeg not found on PATH"; exit 1; }

# paper rustle — band-limited pink noise, fast attack, soft tail
ffmpeg -y -loglevel error -f lavfi -i "anoisesrc=d=0.42:c=pink:a=0.7:r=48000" \
  -af "highpass=f=1400,lowpass=f=8500,afade=t=in:d=0.012,afade=t=out:st=0.10:d=0.30,volume=0.55" \
  -ac 1 "$OUT/paper-rustle.wav"

# felt marker — narrower band, shorter, with some bite
ffmpeg -y -loglevel error -f lavfi -i "anoisesrc=d=0.22:c=white:a=0.6:r=48000" \
  -af "bandpass=f=2600:w=1800,afade=t=in:d=0.008,afade=t=out:st=0.05:d=0.16,volume=0.5" \
  -ac 1 "$OUT/marker.wav"

# film camera snap — a hard, very short transient
ffmpeg -y -loglevel error -f lavfi -i "anoisesrc=d=0.09:c=white:a=0.9:r=48000" \
  -af "highpass=f=900,afade=t=out:st=0.004:d=0.085,volume=0.6" \
  -ac 1 "$OUT/film-snap.wav"

# set click — type landing on the page
ffmpeg -y -loglevel error -f lavfi -i "anoisesrc=d=0.06:c=white:a=0.8:r=48000" \
  -af "bandpass=f=3400:w=2400,afade=t=out:st=0.003:d=0.056,volume=0.45" \
  -ac 1 "$OUT/set-click.wav"

# slam — a low thud with the snap on top, for a sheet dropping
ffmpeg -y -loglevel error -f lavfi -i "sine=f=68:d=0.34:r=48000" \
  -af "afade=t=out:st=0.02:d=0.32,lowpass=f=260,volume=0.8" -ac 1 "$OUT/_thud.wav"
ffmpeg -y -loglevel error -i "$OUT/_thud.wav" -i "$OUT/film-snap.wav" \
  -filter_complex "[0][1]amix=inputs=2:duration=longest:weights=1 0.7,volume=1.4" \
  -ac 1 "$OUT/slam.wav"
rm -f "$OUT/_thud.wav"

echo "wrote 5 foley files to $OUT"
