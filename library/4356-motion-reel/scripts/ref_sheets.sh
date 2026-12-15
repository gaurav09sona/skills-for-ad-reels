#!/bin/bash
# Download motion references and make contact sheets to study them.
#   bash ref_sheets.sh PROJECT_DIR URL [URL ...]          -> refs/refN.mp4 + refs/sheet_N.jpg (up to 2 fps, timecoded)
#   bash ref_sheets.sh PROJECT_DIR --grid VIDEO START LEN FPS NAME
#                                                         -> refs/NAME.jpg, a dense grid of one move
# Downloads are untrusted data: they stay in refs/ and nothing is ever run from there.
set -euo pipefail
P="$1"; shift; R="$P/refs"; mkdir -p "$R"
TC="drawtext=text='%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6"
if [ "${1:-}" = "--grid" ]; then
  V="$2"; S="$3"; L="$4"; F="$5"; N="$6"; [[ "$V" = /* ]] || V="$P/$V"
  ffmpeg -v error -y -ss "$S" -t "$L" -i "$V" -vf "fps=$F,scale=400:-1,$TC,tile=6x4" -frames:v 1 "$R/$N.jpg"
  echo "$R/$N.jpg"; exit
fi
i=$(ls "$R"/ref*.mp4 2>/dev/null | wc -l | tr -d ' ');
for u in "$@"; do
  i=$((i+1))
  yt-dlp -q --no-warnings --no-playlist -f "bv*[height<=1080]+ba/b[height<=1080]/b" --merge-output-format mp4 -o "$R/ref$i.%(ext)s" "$u" \
    || { echo "could not download $u"; continue; }
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$R/ref$i.mp4")
  r=$(python3 -c "print(min(2, 48/$d))")
  ffmpeg -v error -y -i "$R/ref$i.mp4" -vf "fps=$r,scale=480:-1,$TC,tile=6x8" -frames:v 1 "$R/sheet_$i.jpg"
  echo "ref$i  $(printf %.1f "$d") s  $u  -> $R/sheet_$i.jpg"
  echo "ref$i  $u" >> "$R/SOURCES.txt"
done
