#!/usr/bin/env bash
# track_edges.sh: measure how something moves in a reference video, frame by frame.
#
#   tools/track_edges.sh VIDEO [--start S] [--dur D] [--fps F] --crop X:Y:W:H --colors RRGGBB[,...]
#                        [--cols C1,C2,...] [--row R] [--tol T] [--run N]
#
# Checks every argument, decodes the cropped frames with ffmpeg and pipes them to
# track_edges.py, which prints the edges per frame. See track_edges.py for what it measures.
set -euo pipefail
# Bound ffmpeg/ffprobe run time where `timeout` exists (GNU coreutils; not stock macOS).
limit() { local secs=$1; shift; if command -v timeout >/dev/null; then timeout "$secs" "$@"; else "$@"; fi; }
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
die() { echo "track_edges.sh: $*" >&2; exit 2; }
num='^[0-9]+([.][0-9]+)?$'

[[ $# -ge 1 ]] || die "usage: track_edges.sh VIDEO --crop X:Y:W:H --colors RRGGBB [options]"
video=$1; shift
# Local files only: no network/pseudo-protocol inputs, no names that look like options.
[[ "$video" != *://* && "$video" != -* && -f "$video" ]] || die "not a local file: $video"
video="file:$(realpath -- "$video")"

start=0 dur=2 fps=60 crop="" rest=()
while [[ $# -gt 0 ]]; do
  [[ $# -ge 2 ]] || die "missing value for $1"
  case $1 in
    --start) start=$2 ;;
    --dur) dur=$2 ;;
    --fps) fps=$2 ;;
    --crop) crop=$2 ;;
    --colors) [[ "$2" =~ ^#?[0-9A-Fa-f]{6}(,#?[0-9A-Fa-f]{6})*$ ]] || die "--colors must be RRGGBB[,RRGGBB...]"
              rest+=("$1" "$2") ;;
    --cols) [[ "$2" =~ ^[0-9]+(,[0-9]+)*$ ]] || die "--cols must be whole numbers, comma-separated"
            rest+=("$1" "$2") ;;
    --row|--run) [[ "$2" =~ ^[0-9]+$ ]] || die "$1 must be a whole number"
                 rest+=("$1" "$2") ;;
    --tol) [[ "$2" =~ $num ]] || die "--tol must be a non-negative number"
           rest+=("$1" "$2") ;;
    *) die "unknown option: $1" ;;
  esac
  shift 2
done
[[ "$start" =~ $num && "$dur" =~ $num ]] || die "--start and --dur must be non-negative seconds"
[[ "$fps" =~ $num ]] || die "--fps must be a positive number"
[[ "$crop" =~ ^([0-9]+):([0-9]+):([0-9]+):([0-9]+)$ ]] || die "--crop must be X:Y:W:H in whole pixels"
x=${BASH_REMATCH[1]} y=${BASH_REMATCH[2]} w=${BASH_REMATCH[3]} h=${BASH_REMATCH[4]}

limit 300 ffmpeg -nostdin -v error -ss "$start" -t "$dur" -i "$video" \
  -vf "fps=$fps,crop=$w:$h:$x:$y" -f rawvideo -pix_fmt rgb24 - |
  python3 -I "$here/track_edges.py" --fps "$fps" --crop "$crop" "${rest[@]}"
