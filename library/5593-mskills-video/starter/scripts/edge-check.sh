#!/bin/sh
set -eu
if [ $# -lt 1 ]; then echo "usage: sh scripts/edge-check.sh <video.mp4> [out_dir]"; exit 2; fi
f="$1"
dir="${2:-out/edge-$(basename "$f" .mp4)}"
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$dir"
case "$(cd "$(dirname "$f")" && pwd)/" in "$(cd "$dir" && pwd)/"*) echo "FAIL out_dir $dir holds the input $f; give edge-check a folder of its own"; exit 2 ;; esac
rm -f "$dir"/f[0-9]*.png "$dir/times.txt" "$dir/words.tsv" "$dir/ocr.tsv" "$dir/ocr.err"
step=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$f" | awk -F/ '{s = int(2 * $1 / ($2 ? $2 : 1) + 0.5); print (s > 0 ? s : 1)}')
ffmpeg -nostats -i "$f" -map 0:v:0 -vf "select='gt(scene\,0.3)+not(mod(n\,$step))',showinfo" -fps_mode vfr "$(printf '%s' "$dir" | sed 's/%/%%/g')/f%04d.png" 2>&1 |
  sed -n 's/.*pts_time:\([0-9.]*\).*/\1/p' > "$dir/times.txt"
n=$(ls "$dir"/f[0-9]*.png | wc -l | tr -d ' ')
size=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$f")
w=${size%x*}; h=${size#*x}
echo "$n frames (scene changes + every 2 s), ${w}x${h}, margin 1.5 %"
[ "$n" -gt 0 ] || { echo "FAIL no frames could be taken from $f"; exit 1; }
if [ "${EDGE_OCR:-}" != "vision" ] && command -v tesseract >/dev/null; then
  engine=tesseract
elif command -v swift >/dev/null; then
  engine=vision
elif [ "${EDGE_OCR:-}" = "vision" ]; then
  echo "FAIL EDGE_OCR=vision but swift is not installed: ocr-vision.swift needs swift (macOS); unset EDGE_OCR to use tesseract"; exit 1
else
  echo "FAIL no OCR engine (install tesseract)"; exit 1
fi
echo "ocr: $engine"
if [ "$engine" = tesseract ]; then
  : > "$dir/words.tsv"; crashed=0
  for img in "$dir"/f[0-9]*.png; do
    if tesseract "$img" - tsv > "$dir/ocr.tsv" 2> "$dir/ocr.err"; then
      awk -F'\t' -v img="$(basename "$img")" 'NR>1 && $1==5 {print img "\t" $7 "\t" $8 "\t" $9 "\t" $10 "\t" $12 "\t" $11}' "$dir/ocr.tsv" >> "$dir/words.tsv"
    else
      crashed=$((crashed + 1)); err=$(head -1 "$dir/ocr.err")
    fi
  done
  if [ "$crashed" -gt 0 ]; then echo "FAIL tesseract failed on $crashed of $n frames: $err"; exit 1; fi
  sure=60
else
  sure=50
  swift "$here/ocr-vision.swift" "$dir"/f[0-9]*.png > "$dir/words.tsv" || { echo "FAIL ocr-vision.swift could not read the frames"; exit 1; }
fi
awk -F'\t' -v w="$w" -v h="$h" -v sure="$sure" -v times="$dir/times.txt" '
  function edge() { bad++; printf "EDGE %s t=%.2fs \"%s\" box x=%d y=%d w=%d h=%d\n", $1, at[$1], $6, $2, $3, $4, $5 }
  BEGIN { i = 0; while ((getline t < times) > 0) { i++; at[sprintf("f%04d.png", i)] = t }
          top = 360 * h / 1920; bot = 1420 * h / 1920; right = w - 120 * w / 1080; px = 1080 / (h > w ? h * 1080 / 1920 : h) }
  { word = $6; gsub(/[[:punct:]]/, "", word); rest = word; n = gsub(/[[:alnum:]]/, "", rest) + gsub(/[^[:alnum:]]+/, "", rest)
    if (n < 2) next
    if (($7 == "" ? 100 : $7 + 0) < sure) { if ($2 <= 1 || $3 <= 1 || $2 + $4 >= w - 1 || $3 + $5 >= h - 1) edge(); next }
    mx = 0.015 * w; my = 0.015 * h
    if ($2 < mx || $3 < my || $2 + $4 > w - mx || $3 + $5 > h - my) edge()
    else if ($5 <= 0.15 * h && h > w && ($3 < top || $3 + $5 > bot || $2 + $4 > right)) {
      safe++; printf "SAFE %s t=%.2fs \"%s\" y=%d-%d x-end=%d (9:16 zone y %d-%d, x < %d)\n", $1, at[$1], $6, $3, $3 + $5, $2 + $4, top, bot, right }
    shape = 0.55 + (word ~ /[^acegmnopqrstuvwxyz]/ ? 0.2 : word ~ /t/ ? 0.14 : 0) + (word ~ /[gjpqy]/ ? 0.2 : 0)
    if ($5 * px / shape < 27 && n > 2) { small++; if (small < 6) printf "SMALL %s t=%.2fs \"%s\" box height %d px: likely under 28 px type\n", $1, at[$1], $6, $5 } }
  END { if (bad) printf "FAIL %d word boxes touch the outer 1.5 pct; open the frames to judge clipped text\n", bad
        if (safe) printf "FAIL %d word boxes outside the 9:16 safe zone; a known breach is never graded below P1\n", safe
        if (small) printf "WARN %d word boxes look smaller than 28 px type\n", small
        if (bad || safe) exit 1; print "ok" }
' "$dir/words.tsv"
