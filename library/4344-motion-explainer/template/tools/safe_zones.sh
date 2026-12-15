#!/usr/bin/env bash
# safe_zones.sh <video> [out_dir] [every_seconds] [profile]
#
# Paints the platform's own chrome over frames sampled from a render, so you can see that nothing readable sits
# under the buttons, the caption, the username or the audio ticker. Red = the app covers it (nothing readable
# there). Amber = headers only. Cyan = the caption band (kept for captions when the film has them).
#
#   bash tools/safe_zones.sh renders/film-9x16.mp4                 every 3 seconds, the reels profile
#   bash tools/safe_zones.sh renders/film-9x16.mp4 qa/zones 2 meta-ad
#
# Profiles for 1080 x 1920: reels (organic Reels, TikTok, Shorts; the default), tiktok-ad, meta-ad (paid Reels:
# Meta asks for 14% top, 35% bottom, 6% sides free). For 1920 x 1080 the only band is the caption band.
# The numbers are working numbers checked against the apps (references/safe-zones.md), not official specs.
set -euo pipefail
V="${1:?usage: safe_zones.sh <video> [out_dir] [every_seconds] [profile]}"
OUT="${2:-qa/zones}"; EVERY="${3:-3}"; PROF="${4:-reels}"
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -f "$V" ] || { echo "no such file: $V" >&2; exit 2; }
W=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$V" | tr -d '\r')
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$V" | tr -d '\r')
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V" | tr -d '\r')
box() { printf 'drawbox=x=%s:y=%s:w=%s:h=%s:color=%s:t=fill' "$1" "$2" "$3" "$4" "$5"; }
R="red@0.38"; A="orange@0.32"; C="cyan@0.28"
if [ "$W" -lt "$H" ]; then
  case "$PROF" in
    reels)     F="$(box 0 0 iw 150 $R),$(box 0 150 iw 100 $A),$(box 0 1500 iw 420 $R),$(box 60 1350 880 150 $C),$(box 950 1000 130 500 $R)" ;;
    tiktok-ad) F="$(box 0 0 iw 150 $R),$(box 0 150 iw 100 $A),$(box 0 1430 iw 490 $R),$(box 60 1280 880 150 $C),$(box 940 900 140 530 $R)" ;;
    meta-ad)   F="$(box 0 0 iw 270 $R),$(box 0 1248 iw 672 $R),$(box 0 270 65 978 $R),$(box 1015 270 65 978 $R)" ;;
    *) echo "unknown profile $PROF (reels | tiktok-ad | meta-ad)" >&2; exit 2 ;;
  esac
else
  PROF="landscape"; F="$(box 260 860 1400 156 $C)"
fi
FR="$OUT/.frames"; rm -rf "$FR"; mkdir -p "$FR"
k=0; : > "$FR/labels.txt"
t=$(awk -v e="$EVERY" 'BEGIN { printf "%.2f", e / 2 }')
while awk -v t="$t" -v d="$DUR" 'BEGIN { exit !(t < d - 0.05) }'; do
  k=$((k + 1))
  ffmpeg -hide_banner -loglevel error -y -ss "$t" -i "$V" -frames:v 1 -vf "${F},scale=$([ "$W" -lt "$H" ] && echo 270 || echo 480):-2" -q:v 3 "$(printf '%s/z_%04d.jpg' "$FR" "$k")"
  printf '%ss %s\n' "$t" "$PROF" >> "$FR/labels.txt"
  t=$(awk -v t="$t" -v e="$EVERY" 'BEGIN { printf "%.2f", t + e }')
done
node -e 'const fs=require("fs");fs.writeFileSync(process.argv[2],JSON.stringify(fs.readFileSync(process.argv[1],"utf8").trim().split("\n")))' -- "$FR/labels.txt" "$FR/labels.json"
mkdir -p "$OUT"
if node "$HERE/sheets.mjs" "$FR" "$OUT" --per 30 --prefix "zones_${PROF}" --labels "$FR/labels.json" > /dev/null 2>&1; then :; else
  ffmpeg -hide_banner -loglevel error -y -framerate 1 -i "$FR/z_%04d.jpg" -vf "tile=10x3:padding=4:color=white" -q:v 3 "$OUT/zones_${PROF}_%03d.jpg"
fi
rm -rf "$FR"
echo "safe zones ($PROF): $(ls "$OUT"/zones_"${PROF}"_*.jpg | tr '\n' ' ')"
echo "Read it: anything readable under red, or anything but a header under amber, is a bug. Cyan is the caption band: with captions on, only captions belong there."
