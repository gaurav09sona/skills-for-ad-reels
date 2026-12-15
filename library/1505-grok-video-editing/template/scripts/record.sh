#!/bin/sh
# Screen-record an X11 display (the original was a 1280x800 virtual desktop, 30 fps).
# Usage: scripts/record.sh out.mp4 [display=:0] [size=1280x800] [seconds]
# Stop with q / Ctrl-C if no duration is given. Drive the app by hand or with Playwright meanwhile.
set -e
OUT=${1:?output.mp4}; DISP=${2:-${DISPLAY:-:0}}; SIZE=${3:-1280x800}; DUR=$4
exec ffmpeg -y -f x11grab -framerate 30 -video_size "$SIZE" -i "$DISP" ${DUR:+-t $DUR} \
  -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p "$OUT"
