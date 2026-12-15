#!/usr/bin/env bash
# assemble_shorts.sh — ffmpeg pipeline to compose final 9:16 shorts MP4
#
# Usage: assemble_shorts.sh <work_dir> [final_name=final.mp4] [subs=subs.ass]
#
# Expects this layout under <work_dir>:
#   audio/01-*.mp3 02-*.mp3 ... (segments in alphabetical order)
#   video/01-*.mp4 02-*.mp4 ... (paired by alphabetical order with audio)
#   subs.ass (optional)
#
# Algorithm:
#   1. Match segments alphabetically (audio[i] ↔ video[i])
#   2. Per segment: normalize video to 720x1280 @ 24fps, fit audio to video
#      - if audio > video: speed audio with atempo (or extend video with tpad freeze)
#      - if audio < video: pad audio with silence
#   3. Concat all segments and mux with optional ASS subtitle burn-in

set -euo pipefail

WORK="${1:?work_dir required}"
FINAL="${2:-final.mp4}"
SUBS="${3:-subs.ass}"

cd "$WORK"
mkdir -p _tmp

# Collect paired segments
mapfile -t AUDIOS < <(ls audio/*.mp3 2>/dev/null | sort)
mapfile -t VIDEOS < <(ls video/*.mp4 2>/dev/null | sort)

if [[ ${#AUDIOS[@]} -ne ${#VIDEOS[@]} ]]; then
  echo "ERROR: audio segment count (${#AUDIOS[@]}) != video count (${#VIDEOS[@]})" >&2
  exit 1
fi

if [[ ${#AUDIOS[@]} -eq 0 ]]; then
  echo "ERROR: no audio/video segments found in $WORK" >&2
  exit 1
fi

echo "=== Processing ${#AUDIOS[@]} segments ==="

# Process each pair
PAD_AUDIOS=()
NORM_VIDEOS=()

for i in "${!AUDIOS[@]}"; do
  a="${AUDIOS[$i]}"
  v="${VIDEOS[$i]}"
  AD=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$a")
  VD=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$v")

  # Decide strategy
  RATIO=$(python3 -c "print(round($AD / $VD, 3))")
  echo "  Segment $i: audio=${AD}s video=${VD}s ratio=$RATIO ($(basename "$a"))"

  out_video="_tmp/v$(printf '%02d' "$i").mp4"
  out_audio="_tmp/a$(printf '%02d' "$i").wav"

  # Audio fit
  if python3 -c "import sys; sys.exit(0 if $AD > $VD + 0.05 else 1)"; then
    # Audio longer than video: speed up audio (atempo) to match video
    SPEED=$(python3 -c "print(round($AD / $VD, 3))")
    if python3 -c "import sys; sys.exit(0 if $SPEED > 1.4 else 1)"; then
      # Too aggressive: instead extend video with freeze-frame
      EXTEND=$(python3 -c "print(round($AD - $VD, 3))")
      ffmpeg -y -i "$v" -vf "tpad=stop_mode=clone:stop_duration=${EXTEND},scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1" -r 24 -c:v libx264 -pix_fmt yuv420p -preset fast -crf 22 -an "$out_video" 2>/dev/null
      cp "$a" "_tmp/a$(printf '%02d' "$i").mp3"
      ffmpeg -y -i "_tmp/a$(printf '%02d' "$i").mp3" -ar 44100 -ac 2 "$out_audio" 2>/dev/null
    else
      # Normal speed up
      ffmpeg -y -i "$v" -vf "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1" -r 24 -c:v libx264 -pix_fmt yuv420p -preset fast -crf 22 -an "$out_video" 2>/dev/null
      ffmpeg -y -i "$a" -af "atempo=${SPEED}" -ar 44100 -ac 2 "$out_audio" 2>/dev/null
    fi
  else
    # Audio shorter or equal: pad audio with silence
    PAD=$(python3 -c "print(round($VD, 3))")
    ffmpeg -y -i "$v" -vf "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1" -r 24 -c:v libx264 -pix_fmt yuv420p -preset fast -crf 22 -an "$out_video" 2>/dev/null
    ffmpeg -y -i "$a" -af "apad,atrim=0:${PAD}" -ar 44100 -ac 2 "$out_audio" 2>/dev/null
  fi

  NORM_VIDEOS+=("$out_video")
  PAD_AUDIOS+=("$out_audio")
done

# Concat videos
CONCAT_LIST="_tmp/concat-video.txt"
: > "$CONCAT_LIST"
for v in "${NORM_VIDEOS[@]}"; do
  echo "file '$(basename "$v")'" >> "$CONCAT_LIST"
done
# Adjust paths (since concat demuxer is relative to list file location)
ffmpeg -y -f concat -safe 0 -i "$CONCAT_LIST" -c copy _tmp/concat-video.mp4 2>/dev/null

# Concat audio
AUDIO_INPUTS=()
for a in "${PAD_AUDIOS[@]}"; do AUDIO_INPUTS+=(-i "$a"); done
N=${#PAD_AUDIOS[@]}
FILTER=""
for ((i=0; i<N; i++)); do FILTER+="[$i:a]"; done
FILTER+="concat=n=${N}:v=0:a=1[out]"
ffmpeg -y "${AUDIO_INPUTS[@]}" -filter_complex "$FILTER" -map "[out]" _tmp/concat-audio.wav 2>/dev/null

# Final mux with optional subtitle burn-in
if [[ -f "$SUBS" ]]; then
  FONTSDIR="${PRETENDARD_FONTS_DIR:-$HOME/Library/Fonts}"
  ffmpeg -y \
    -i _tmp/concat-video.mp4 \
    -i _tmp/concat-audio.wav \
    -vf "ass=${SUBS}:fontsdir=${FONTSDIR}" \
    -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
    -c:a aac -b:a 192k \
    -shortest -movflags +faststart \
    "$FINAL" 2>&1 | tail -3
else
  ffmpeg -y \
    -i _tmp/concat-video.mp4 \
    -i _tmp/concat-audio.wav \
    -c:v copy \
    -c:a aac -b:a 192k \
    -shortest -movflags +faststart \
    "$FINAL" 2>&1 | tail -3
fi

DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$FINAL")
SIZE=$(ls -lh "$FINAL" | awk '{print $5}')
echo "=== Done: $FINAL (${DUR}s, ${SIZE}) ==="
