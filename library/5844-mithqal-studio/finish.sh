#!/usr/bin/env bash
# Mithqal Studio — check / render / cover / still
#   finish.sh check  PROJ                    lint + snapshots at every beat (PROJ/beats.txt) → PROJ/snaps/contact-sheet*.jpg
#   finish.sh render PROJ VOICE.wav OUT.mp4  render 30 fps, add the voice, check the loop (first vs last frame)
#   finish.sh cover  PROJ OUT.png            the cover (PROJ_cover: hook + type capsule, no captions)
#   finish.sh still  DIR T OUT.png           one still of any composition (identity card, a test frame)
set -e
MS_HOME="${MS_HOME:-$PWD/mstudio}"; [ -f "$MS_HOME/env.sh" ] && source "$MS_HOME/env.sh"
HF="$MS_HOME/node_modules/.bin/hyperframes"
cmd="$1"; shift
case "$cmd" in
  check)
    P="$1"; "$HF" lint "$P" 2>&1 | tail -4
    AT="$(cat "$P/beats.txt" 2>/dev/null || echo 0)"
    rm -rf "$P/snaps"; "$HF" snapshot "$P" --at "$AT" -o "$P/snaps" >/dev/null 2>&1
    ls "$P"/snaps/contact-sheet*.jpg ;;
  render)
    P="$1"; V="$2"; O="$3"; mkdir -p "$(dirname "$O")"
    echo "rendering… (about 1–3 frames per second)"
    "$HF" render "$P" -o "$O.raw.mp4" --fps 30 -q delivery --quiet
    ffmpeg -hide_banner -loglevel error -y -i "$O.raw.mp4" -i "$V" -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p \
      -c:a aac -b:a 192k -shortest -movflags +faststart "$O" && rm -f "$O.raw.mp4"
    python3 - "$O" <<'EOF'
import subprocess, sys, numpy as np
f = sys.argv[1]
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
def fr(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", f, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "270x480", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).astype(float)
diff = np.abs(fr(0) - fr(max(0, d - .04))).mean()
print(f"done: {f}  {d:.1f}s  loop diff {diff:.2f} ({'ok' if diff < 3 else 'CHECK the last frame'})")
EOF
    ;;
  cover)
    P="${1%/}"; O="$2"; rm -rf "${P}_cover/snaps"; "$HF" snapshot "${P}_cover" --at 0.3 -o "${P}_cover/snaps" >/dev/null 2>&1
    cp "${P}_cover"/snaps/frame-00-*.png "$O"; echo "cover → $O" ;;
  still)
    D="$1"; T="$2"; O="$3"; rm -rf "$D/snaps"; "$HF" snapshot "$D" --at "$T" -o "$D/snaps" >/dev/null 2>&1
    cp "$D"/snaps/frame-00-*.png "$O"; echo "still → $O" ;;
  *) echo "usage: finish.sh check|render|cover|still …"; exit 1 ;;
esac
