#!/usr/bin/env bash
# trim_window.sh — extract a frame-accurate sub-clip from a video.
#
# Usage:
#   trim_window.sh INPUT OUTPUT START END
#
# START / END: seconds (decimal) or hh:mm:ss[.fff]. END is the absolute
#              end time, not a duration.
#
# Re-encodes (libx264 CRF 18 / AAC 192k) for true frame accuracy. The
# faster `-c copy` path would seek to the nearest keyframe and is therefore
# off by ~0–2s in either direction — not acceptable when the sub-clip is
# being subtitled or aligned to narration.
#
# Examples:
#   trim_window.sh in.mp4 out.mp4 5 22.5
#   trim_window.sh in.mp4 out.mp4 00:01:26.880 00:01:44.000

set -euo pipefail

usage() {
  sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

[[ $# -ge 4 ]] || usage

INPUT="$1"
OUTPUT="$2"
START="$3"
END="$4"

[[ -f "$INPUT" ]] || { echo "trim_window: input not found: $INPUT" >&2; exit 1; }

# Convert hh:mm:ss[.fff] or mm:ss to seconds so arithmetic is uniform.
to_seconds() {
  local t="$1"
  awk -v t="$t" 'BEGIN {
    n = split(t, p, ":")
    if (n == 1) { print p[1] + 0; exit }
    if (n == 2) { print p[1]*60 + p[2]; exit }
    if (n == 3) { print p[1]*3600 + p[2]*60 + p[3]; exit }
    exit 1
  }'
}

S_SEC=$(to_seconds "$START")
E_SEC=$(to_seconds "$END")
[[ -n "$S_SEC" && -n "$E_SEC" ]] || { echo "trim_window: cannot parse START/END" >&2; exit 1; }

ok=$(awk -v s="$S_SEC" -v e="$E_SEC" 'BEGIN { print (e > s) ? 1 : 0 }')
[[ "$ok" == "1" ]] || { echo "trim_window: END ($END) must be > START ($START)" >&2; exit 1; }

DUR=$(awk -v s="$S_SEC" -v e="$E_SEC" 'BEGIN { printf "%.6f", e - s }')

mkdir -p "$(dirname "$OUTPUT")"

# -ss before -i + re-encode = fast accurate seek. -t (duration) instead of
# -to (absolute) because once -ss has shifted the input timeline, -to would
# be interpreted on the shifted clock — duration is unambiguous.
ffmpeg -y -ss "$S_SEC" -i "$INPUT" -t "$DUR" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -movflags +faststart \
  "$OUTPUT"

echo "trim_window: ${INPUT} [${START} → ${END}] (${DUR}s) -> $(basename "$OUTPUT")" >&2
