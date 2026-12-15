#!/bin/bash
# Render the reel and add it to the review player.
#   bash render.sh proxy v1   -> ../render/<name>_proxy_v1.mp4   540x960, quick, for review
#   bash render.sh final v3   -> ../render/<name>_final_v3.mp4   1080x1920, the deliverable
# Low priority (nice) and 2 threads so the machine stays usable. Voice from public/voice.wav is muxed in.
set -euo pipefail
MODE="$1"; VER="$2"
case "$MODE" in proxy) SCALE=0.5; CRF=22;; final) SCALE=1; CRF=16;; *) echo "mode is proxy or final"; exit 1;; esac
P="$(cd .. && pwd)"; NAME="$(basename "$P" | sed 's/_reel$//')"
OUT="$P/render/${NAME}_${MODE}_${VER}.mp4"
[ -e "$OUT" ] && { echo "$OUT exists. Every render is a new version."; exit 1; }
mkdir -p "$P/render" out
S=$(date +%s)
nice -n 15 npx remotion render src/index.tsx Reel out/muted.mp4 --scale=$SCALE --concurrency=2 --crf=$CRF --muted --log=error
ffmpeg -v error -y -i out/muted.mp4 -i public/voice.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "$OUT"
rm out/muted.mp4
SECS=$(( $(date +%s) - S ))
LUFS=$(ffmpeg -hide_banner -nostats -i "$OUT" -af ebur128 -f null - 2>&1 | awk '/I:/{v=$2} END{print v}')
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT")
python3 - "$P/render/index.json" "render/$(basename "$OUT")" "$VER $MODE" <<'EOF'
import json, os, sys, time
p, f, label = sys.argv[1:]
L = json.load(open(p)) if os.path.exists(p) else []
L.insert(0, {'file': f, 'label': f"{label} · {time.strftime('%-d %b %Y, %-I:%M %p')}"})
json.dump(L, open(p, 'w'), indent=1)
EOF
echo "$OUT  ${DUR}s  rendered in ${SECS}s  voice ${LUFS} LUFS"
