#!/usr/bin/env bash
# Prints a rendered video's length, resolution, audio streams and loudness. Needs ffmpeg/ffprobe.
set -euo pipefail
FILE=${1:-out/video.mp4}
ffprobe -v error -show_entries format=duration -of csv=p=0 "$FILE" | awk '{ printf "length  %d:%02d\n", $1 / 60, $1 % 60 }'
ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=s=x:p=0 "$FILE" | sed 's/^/video   /'
ffprobe -v error -select_streams a -show_entries stream=codec_name -of csv=p=0 "$FILE" | sed 's/^/audio   /'
ffmpeg -hide_banner -nostats -i "$FILE" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^\s+(I|Peak):' | tail -2
