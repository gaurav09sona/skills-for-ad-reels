#!/usr/bin/env bash
# music_bed.sh — mix a background music track under an existing video's
# narration at lower volume, with fade-in at the head and fade-out at the
# tail. Music is trimmed (or looped) to match the video's duration.
#
# Usage:
#   music_bed.sh INPUT_VIDEO MUSIC OUTPUT [VOLUME_DB] [FADE_IN] [FADE_OUT]
#
# VOLUME_DB:  music level relative to original (negative number). Default
#             -18 dB — classic documentary "bed" that's audible in the
#             gaps but recedes under narration. -12 dB = noticeably present;
#             -24 dB = barely audible.
# FADE_IN:    seconds of music fade-in from t=0. Default 2.0.
# FADE_OUT:   seconds of music fade-out before video end. Default 2.0.
#
# The video stream is stream-copied (fast, no re-encode). The audio output
# is `amix` of the input's existing audio (narration) + the level-shifted,
# faded music, mixed with normalize=0 to preserve the narration's loudness.
#
# Example:
#   music_bed.sh output/reel.mp4 assets_sample/background_sound/music.mp3 tmp/reel_with_music.mp4
#   music_bed.sh in.mp4 music.mp3 out.mp4 -22 3.0 4.0
#
set -euo pipefail

usage() {
  sed -n '2,24p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage

INPUT_VIDEO="$1"
MUSIC="$2"
OUTPUT="$3"
VOLUME_DB="${4:--18}"
FADE_IN="${5:-2.0}"
FADE_OUT="${6:-2.0}"

[[ -f "$INPUT_VIDEO" ]] || { echo "music_bed: video not found: $INPUT_VIDEO" >&2; exit 1; }
[[ -f "$MUSIC" ]]       || { echo "music_bed: music not found: $MUSIC" >&2; exit 1; }

VIDEO_DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$INPUT_VIDEO")
FADE_OUT_START=$(awk -v v="$VIDEO_DUR" -v f="$FADE_OUT" \
  'BEGIN { s = v - f; if (s < 0) s = 0; printf "%.6f", s }')

mkdir -p "$(dirname "$OUTPUT")"

# -stream_loop -1 -t $VIDEO_DUR on the music input: loops the music
# indefinitely and caps at VIDEO_DUR seconds. Music files long enough to
# cover the video (the common case) just get trimmed; shorter clips would
# loop seamlessly until video ends.
#
# normalize=0 on amix is critical: the default normalize=1 would halve
# both streams' volume, dropping narration to -6 dB. With normalize=0, the
# music is added at exactly the volume we set, narration stays at its
# original level.
ffmpeg -y \
  -i "$INPUT_VIDEO" \
  -stream_loop -1 -t "$VIDEO_DUR" -i "$MUSIC" \
  -filter_complex \
"[1:a]volume=${VOLUME_DB}dB,afade=t=in:st=0:d=${FADE_IN},afade=t=out:st=${FADE_OUT_START}:d=${FADE_OUT}[bed];\
[0:a][bed]amix=inputs=2:duration=first:normalize=0[mix]" \
  -map 0:v -map "[mix]" \
  -c:v copy -c:a aac -b:a 192k \
  -movflags +faststart \
  "$OUTPUT"

echo "music_bed: $(basename "$INPUT_VIDEO") + $(basename "$MUSIC") -> $(basename "$OUTPUT") (vol=${VOLUME_DB}dB, fade ${FADE_IN}s/${FADE_OUT}s)" >&2
