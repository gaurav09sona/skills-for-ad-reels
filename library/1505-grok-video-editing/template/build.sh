#!/bin/sh
# Re-extract screen clips from clips.json, remix audio, render a new version: ./build.sh v2
set -e; cd "$(dirname "$0")"; V=${1:?version e.g. v1}
python3 scripts/extract_clips.py
[ -f assets/sfx/tick.wav ] || python3 scripts/make_sfx.py
DUR=$(node -e "import('./src/data.js').then(m=>console.log(m.DURATION))")
python3 scripts/mix.py "$DUR"
node src/render.js --fps 30 --out "renders/$V" --name "Video_$V" --audio cache/mix.wav
