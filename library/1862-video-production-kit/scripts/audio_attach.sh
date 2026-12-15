#!/usr/bin/env bash
# audio_attach.sh — attach an audio track (narration, sound, music) onto a
# video clip, with a configurable lead-in silence and graceful handling of
# the audio-longer-than-video edge case.
#
# Usage:
#   audio_attach.sh INPUT_VIDEO AUDIO OUTPUT [LEAD_IN] [FADE_OUT]
#
# LEAD_IN:  seconds of silence before audio starts. Default `auto`:
#             audio shorter than video → min(0.5, gap*0.3)
#             audio at-or-longer than video → 0.5
#           Pass an explicit number (e.g. 0.8) to override.
# FADE_OUT: seconds of fade-out at the end of the audio (default 0.2).
#           Prevents an audible click when narration ends abruptly.
#
# Output duration logic:
#   audio fits inside video (LEAD_IN + audio_dur ≤ video_dur)
#     → output = video_dur, audio starts at LEAD_IN, trail is the remainder.
#       Video stream-copied, audio re-encoded to AAC 192k. Fast.
#   audio doesn't fit
#     → video extended by tpad (last frame held) so audio plays in full plus
#       0.5s trailing breathing space. Video re-encoded at CRF 18.
#
# Examples:
#   audio_attach.sh tmp/scene.mp4 narration.mp3 tmp/scene_narrated.mp4
#   audio_attach.sh tmp/scene.mp4 voiceover.wav out.mp4 1.0 0.4

set -euo pipefail

usage() {
  sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage

INPUT_VIDEO="$1"
AUDIO="$2"
OUTPUT="$3"
LEAD_IN="${4:-auto}"
FADE_OUT="${5:-0.2}"

[[ -f "$INPUT_VIDEO" ]] || { echo "audio_attach: video not found: $INPUT_VIDEO" >&2; exit 1; }
[[ -f "$AUDIO" ]]       || { echo "audio_attach: audio not found: $AUDIO" >&2; exit 1; }

VIDEO_DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$INPUT_VIDEO")
AUDIO_DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$AUDIO")

# Resolve LEAD_IN = auto.
if [[ "$LEAD_IN" == "auto" ]]; then
  LEAD_IN=$(awk -v a="$AUDIO_DUR" -v v="$VIDEO_DUR" \
    'BEGIN {
      gap = v - a
      if (gap > 0) {
        lead = gap * 0.3
        if (lead > 0.5) lead = 0.5
      } else {
        lead = 0.5
      }
      printf "%.3f", lead
    }')
fi

# Decide whether video needs extension. TRAIL_PAD bounds the minimum trail
# silence when extending; in the audio-shorter case the trail is naturally
# whatever fills the video.
TRAIL_PAD="0.5"
read -r EXTEND_DUR EXTEND_FLAG < <(awk \
  -v a="$AUDIO_DUR" -v v="$VIDEO_DUR" -v l="$LEAD_IN" -v t="$TRAIL_PAD" \
  'BEGIN {
    audio_end = l + a
    required  = audio_end + t
    if (required > v) printf "%.6f yes\n", required - v
    else              printf "0 no\n"
  }')

# adelay needs milliseconds; afade needs the fade-start time on the output
# timeline = LEAD_IN + AUDIO_DUR - FADE_OUT.
LEAD_MS=$(awk -v l="$LEAD_IN" 'BEGIN { printf "%.0f", l*1000 }')
FADE_START=$(awk -v l="$LEAD_IN" -v a="$AUDIO_DUR" -v f="$FADE_OUT" \
  'BEGIN { v = l + a - f; if (v < 0) v = 0; printf "%.6f", v }')

# Target audio duration must equal the final video duration so that downstream
# chained operations (e.g. crossfade.sh) see an audio stream of the right
# length. Without apad, the audio stream ends at LEAD_IN + AUDIO_DUR and the
# visual "trail" plays with no audio packets — fine for standalone playback
# but causes acrossfade to drift by sum(per-clip trails) across a chain.
TARGET_DUR=$(awk -v v="$VIDEO_DUR" -v e="$EXTEND_DUR" 'BEGIN { printf "%.6f", v + e }')

AUDIO_FILTER="adelay=delays=${LEAD_MS}:all=1,afade=t=out:st=${FADE_START}:d=${FADE_OUT},apad=whole_dur=${TARGET_DUR}"

mkdir -p "$(dirname "$OUTPUT")"

if [[ "$EXTEND_FLAG" == "yes" ]]; then
  echo "audio_attach: audio (${AUDIO_DUR}s) + lead (${LEAD_IN}s) exceeds video (${VIDEO_DUR}s); extending video by ${EXTEND_DUR}s with held last frame" >&2
  ffmpeg -y -i "$INPUT_VIDEO" -i "$AUDIO" \
    -filter_complex "[0:v]tpad=stop_mode=clone:stop_duration=${EXTEND_DUR}[v];[1:a]${AUDIO_FILTER}[a]" \
    -map "[v]" -map "[a]" \
    -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$OUTPUT"
else
  ffmpeg -y -i "$INPUT_VIDEO" -i "$AUDIO" \
    -map 0:v -map 1:a \
    -c:v copy \
    -af "${AUDIO_FILTER}" \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$OUTPUT"
fi

echo "audio_attach: $(basename "$INPUT_VIDEO") + $(basename "$AUDIO") -> $(basename "$OUTPUT") (lead=${LEAD_IN}s)" >&2
