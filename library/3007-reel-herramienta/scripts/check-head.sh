#!/usr/bin/env bash
# Confirm which word a cut lands on: transcribe [start, end] of the media and print words@offset.
# A clean head prints the intended first word at ~0.08 s. (Short clips may come back as English
# gibberish — "The gas local" was "te quedas loco"; judge by the sound shape.)
# Usage: check-head.sh <media> <start> <end> [workdir]
set -euo pipefail
WD="${4:-.work/chk}"; N="$WD/h$2"; mkdir -p "$N"
ffmpeg -v error -y -ss "$2" -to "$3" -i "$1" -vn -ac 1 -ar 16000 "$N.wav"
npx --yes hyperframes transcribe "$N.wav" --engine parakeet --dir "$N" >/dev/null 2>&1
python3 -c "import json;print('$2: '+' '.join(w['text']+'@'+str(round(w['start'],2)) for w in json.load(open('$N/transcript.json'))))"
