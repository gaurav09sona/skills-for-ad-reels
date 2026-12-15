#!/usr/bin/env bash
# sample_colors.sh: read exact colours from one frame of a reference video.
#
#   tools/sample_colors.sh VIDEO [--at SECONDS] X1,Y1 [X2,Y2 ...]
#
# Checks every argument, decodes the frame with ffmpeg and pipes it to sample_colors.py,
# which prints each point and its hex colour.
set -euo pipefail
# Bound ffmpeg/ffprobe run time where `timeout` exists (GNU coreutils; not stock macOS).
limit() { local secs=$1; shift; if command -v timeout >/dev/null; then timeout "$secs" "$@"; else "$@"; fi; }
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
die() { echo "sample_colors.sh: $*" >&2; exit 2; }

[[ $# -ge 2 ]] || die "usage: sample_colors.sh VIDEO [--at SECONDS] X,Y [X,Y ...]"
video=$1; shift
# Local files only: no network/pseudo-protocol inputs, no names that look like options.
[[ "$video" != *://* && "$video" != -* && -f "$video" ]] || die "not a local file: $video"
video="file:$(realpath -- "$video")"

at=0
if [[ "${1:-}" == --at ]]; then
  [[ $# -ge 2 ]] || die "missing value for --at"
  at=$2; shift 2
fi
[[ "$at" =~ ^[0-9]+([.][0-9]+)?$ ]] || die "--at must be non-negative seconds"
[[ $# -ge 1 ]] || die "give at least one X,Y point"
for p in "$@"; do [[ "$p" =~ ^[0-9]+,[0-9]+$ ]] || die "point must be X,Y in whole pixels: $p"; done

size=$(limit 60 ffprobe -v error -select_streams v:0 -show_entries stream=width,height \
  -of csv=s=x:p=0 "$video")
[[ "$size" =~ ^[0-9]+x[0-9]+$ ]] || die "could not read the video size"

limit 300 ffmpeg -nostdin -v error -ss "$at" -i "$video" -frames:v 1 -f rawvideo -pix_fmt rgb24 - |
  python3 -I "$here/sample_colors.py" --size "$size" "$@"
