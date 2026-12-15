#!/usr/bin/env bash
# crossfade.sh — chain N video clips together with crossfade transitions.
#
# Uses ffmpeg's xfade filter for video and acrossfade for audio. Transitions
# are inserted between every adjacent pair of clips; the overlap of each
# crossfade is the same duration across the chain (XFADE_DUR).
#
# Usage:
#   crossfade.sh CLIP1 CLIP2 [CLIP3 ...] OUTPUT
#
# The LAST positional argument is the output mp4 path; all preceding ones
# are input clips, in play order (like `cp file1 file2 ... dest`).
#
# Tuning via environment variables (less commonly varied, so not positional):
#   XFADE_DUR    crossfade overlap in seconds. Default 0.8 (documentary feel).
#                Bump to 1.2 for slower, drop to 0.5 for tighter cuts.
#                Must be strictly less than the shortest clip duration.
#   XFADE_TYPE   transition style. Default "fade" (cross-dissolve). ffmpeg
#                also ships fadeblack, fadewhite, dissolve, wipeleft,
#                wiperight, slideleft, slideright, circleopen, circleclose,
#                pixelize, and ~20 more — see ffmpeg-filters docs for xfade.
#   PAD_BETWEEN  seconds of held-last-frame + silence appended to each
#                non-final clip before the crossfade. Default 1.0. Use this
#                to space out consecutive narrations: a clip with narration
#                ending near its own boundary will otherwise butt right up
#                against the next clip's lead-in during the audio
#                crossfade. Set to 0 for back-to-back chaining with no
#                inserted breathing space.
#
# Output duration = sum(input durations) + (N−1) × PAD_BETWEEN
#                                        − (N−1) × XFADE_DUR.
#
# Examples:
#   crossfade.sh in1.mp4 in2.mp4 out.mp4
#   crossfade.sh a.mp4 b.mp4 c.mp4 d.mp4 reel.mp4
#   XFADE_DUR=1.2 XFADE_TYPE=fadeblack crossfade.sh a.mp4 b.mp4 out.mp4
#
# Assumes all clips have matching dimensions/fps/pixel format and an audio
# stream. Adding silence padding for silent clips and normalizing dims/fps
# is a v2 nice-to-have.

set -euo pipefail

usage() {
  sed -n '2,32p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 3 ]] || usage  # need >= 2 clips + 1 output

# Last positional = OUTPUT; everything before = clip paths.
OUTPUT="${!#}"
CLIPS=("${@:1:$#-1}")
N=${#CLIPS[@]}
[[ $N -ge 2 ]] || { echo "crossfade: need at least 2 input clips" >&2; usage; }

XFADE_DUR="${XFADE_DUR:-0.8}"
XFADE_TYPE="${XFADE_TYPE:-fade}"
PAD_BETWEEN="${PAD_BETWEEN:-1.0}"

# Whether to insert padding at all. tpad/apad with stop_duration=0 misbehave
# on some builds, so just skip the filters when PAD_BETWEEN is 0.
PAD_NEEDED=$(awk -v p="$PAD_BETWEEN" 'BEGIN { print (p > 0) ? 1 : 0 }')

# Probe each clip for duration. Track shortest for the XFADE_DUR sanity check.
DURATIONS=()
SHORTEST="1e9"
for clip in "${CLIPS[@]}"; do
  [[ -f "$clip" ]] || { echo "crossfade: input not found: $clip" >&2; exit 1; }
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$clip")
  [[ -n "$dur" && "$dur" != "N/A" ]] || { echo "crossfade: cannot probe duration of: $clip" >&2; exit 1; }
  DURATIONS+=("$dur")
  SHORTEST=$(awk -v d="$dur" -v s="$SHORTEST" 'BEGIN { print (d < s) ? d : s }')
done

# Refuse silently broken outputs: XFADE_DUR must be strictly less than the
# shortest clip, otherwise the offset math goes negative.
ok=$(awk -v x="$XFADE_DUR" -v s="$SHORTEST" 'BEGIN { print (x < s) ? 1 : 0 }')
[[ "$ok" == "1" ]] || {
  echo "crossfade: XFADE_DUR (${XFADE_DUR}s) must be < shortest clip (${SHORTEST}s)" >&2
  exit 1
}

mkdir -p "$(dirname "$OUTPUT")"

# Build the ffmpeg -i list and the filter_complex chain.
#
# For N clips with crossfade duration XFD, the i-th xfade (0-indexed, between
# the running chain output and input clip i+1) needs:
#   offset_i = sum(DUR_0 .. DUR_i)  −  (i+1) × XFD
# i.e. the cumulative duration of the chain up to just before this crossfade,
# minus all crossfades consumed so far (including this one).
#
# acrossfade auto-aligns at the boundary, so it only needs the duration.
INPUTS=()
for clip in "${CLIPS[@]}"; do
  INPUTS+=("-i" "$clip")
done

FILTER=""

# Build per-clip input labels and effective durations. Non-final clips get
# PAD_BETWEEN seconds of held-frame + silence appended (when PAD_NEEDED).
V_STREAMS=()
A_STREAMS=()
EFF_DURATIONS=()
for ((i=0; i<N; i++)); do
  if [[ $i -lt $((N-1)) && "$PAD_NEEDED" == "1" ]]; then
    FILTER+="[${i}:v]tpad=stop_mode=clone:stop_duration=${PAD_BETWEEN}[vp${i}];"
    FILTER+="[${i}:a]apad=pad_dur=${PAD_BETWEEN}[ap${i}];"
    V_STREAMS+=("vp${i}")
    A_STREAMS+=("ap${i}")
    EFF_DURATIONS+=("$(awk -v d="${DURATIONS[$i]}" -v p="$PAD_BETWEEN" 'BEGIN { printf "%.6f", d+p }')")
  else
    V_STREAMS+=("${i}:v")
    A_STREAMS+=("${i}:a")
    EFF_DURATIONS+=("${DURATIONS[$i]}")
  fi
done

# Chain N−1 xfades / acrossfades over the (possibly-padded) streams.
#
# offset_i = sum(EFF_DUR_0 .. EFF_DUR_i) − (i+1) × XFD
#
# The padding sits BEFORE the xfade (still inside clip i's stream), so the
# visual transition lands at the end of the padded image — held last frame
# cross-dissolves to clip (i+1)'s first frame. Audio crossfade sits in the
# pad-silence + clip (i+1) lead-in window, so the narrations themselves
# have clear separation.
PREV_V="${V_STREAMS[0]}"
PREV_A="${A_STREAMS[0]}"
CUM=0
for ((i=0; i<N-1; i++)); do
  CUM=$(awk -v c="$CUM" -v d="${EFF_DURATIONS[$i]}" 'BEGIN { printf "%.6f", c + d }')
  OFF=$(awk -v c="$CUM" -v x="$XFADE_DUR" -v i="$i" 'BEGIN { printf "%.6f", c - (i+1)*x }')

  if [[ $i -eq $((N-2)) ]]; then
    NEXT_V_LABEL="vout"
    NEXT_A_LABEL="aout"
  else
    NEXT_V_LABEL="vc$((i+1))"
    NEXT_A_LABEL="ac$((i+1))"
  fi

  FILTER+="[${PREV_V}][${V_STREAMS[$((i+1))]}]xfade=transition=${XFADE_TYPE}:duration=${XFADE_DUR}:offset=${OFF}[${NEXT_V_LABEL}];"
  FILTER+="[${PREV_A}][${A_STREAMS[$((i+1))]}]acrossfade=d=${XFADE_DUR}[${NEXT_A_LABEL}];"

  PREV_V="$NEXT_V_LABEL"
  PREV_A="$NEXT_A_LABEL"
done
FILTER="${FILTER%;}"

ffmpeg -y "${INPUTS[@]}" \
  -filter_complex "$FILTER" \
  -map "[vout]" -map "[aout]" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -movflags +faststart \
  "$OUTPUT"

# Report planned duration (using effective per-clip durations including pad).
EXPECTED=$(awk -v x="$XFADE_DUR" -v n="$N" 'BEGIN { total=0; for (i=1; i<ARGC; i++) total+=ARGV[i]; printf "%.3f", total - (n-1)*x }' "${EFF_DURATIONS[@]}")
echo "crossfade: ${N} clips, XFADE_DUR=${XFADE_DUR}s, XFADE_TYPE=${XFADE_TYPE}, PAD_BETWEEN=${PAD_BETWEEN}s; expected duration ~${EXPECTED}s" >&2
