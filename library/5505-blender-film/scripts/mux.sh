#!/usr/bin/env bash
# mux.sh FRAMES_DIR OUT.mp4 [audio] [fps=24]  -> H.264 mp4 from frame_NNNN.png (+ optional audio, faded & loudnorm'd)
set -euo pipefail
dir=${1:?frames dir}; out=${2:?out.mp4}; audio=${3:-}; fps=${4:-24}
n=$(ls "$dir"/frame_*.png | wc -l | tr -d ' ')
[ "$n" -gt 0 ] || { echo "no frames in $dir"; exit 1; }
first=$(ls "$dir"/frame_*.png | head -1 | sed -E 's/.*frame_0*([0-9]+)\.png/\1/')
last=$(ls "$dir"/frame_*.png | tail -1 | sed -E 's/.*frame_0*([0-9]+)\.png/\1/')
[ $((last - first + 1)) -eq "$n" ] || echo "WARNING: frames $first..$last but only $n files (gap -> render missing shots)"
dur=$(python3 -c "print($n/$fps)")
v=(-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -movflags +faststart)
if [ -n "$audio" ]; then
  ffmpeg -y -loglevel error -framerate "$fps" -start_number "$first" -i "$dir/frame_%04d.png" -i "$audio" \
    -map 0:v -map 1:a "${v[@]}" -af "afade=t=out:st=$(python3 -c "print(max(0,$dur-0.4))"):d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11" \
    -c:a aac -b:a 192k -t "$dur" "$out"
else
  ffmpeg -y -loglevel error -framerate "$fps" -start_number "$first" -i "$dir/frame_%04d.png" "${v[@]}" "$out"
fi
echo "$out  ${dur}s  $(du -h "$out" | cut -f1)"
