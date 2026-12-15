#!/usr/bin/env bash
# Extract a 16kHz mono WAV from a video, suitable for Whisper.
set -euo pipefail
VIDEO="${1:?usage: extract_audio.sh <video> [out.wav]}"
OUT="${2:-audio_16k.wav}"
ffmpeg -y -i "$VIDEO" -vn -acodec pcm_s16le -ar 16000 -ac 1 "$OUT"
echo "wrote $OUT"
