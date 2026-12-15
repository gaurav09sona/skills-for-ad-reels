#!/usr/bin/env bash
# Segment-aligned transcript. Full-file Parakeet drifts words INTO long pauses (seen 7 s off on the
# Harvey take), so split on real silences and transcribe each speech island on its own.
# Usage: segment-transcribe.sh <media> <workdir>   -> <workdir>/segs.json, <workdir>/transcript.json
set -euo pipefail
IN="$1"; WD="$2"; mkdir -p "$WD/seg" "$WD/segt"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
ffmpeg -hide_banner -i "$IN" -vn -af "highpass=f=80,silencedetect=n=-38dB:d=0.3" -f null - 2>&1 \
  | grep -oE "silence_(start|end): [0-9.]+" | awk '{print $2}' > "$WD/sil.txt"
python3 - "$WD" "$DUR" <<'PY'
import json, sys
wd, dur = sys.argv[1], float(sys.argv[2])
v = [float(x) for x in open(f'{wd}/sil.txt').read().split()]
segs, prev = [], 0.0
for s, e in zip(v[0::2], v[1::2]):
    if s - prev > 0.15: segs.append((round(max(0, prev - 0.05), 3), round(s + 0.05, 3)))
    prev = e
if dur - prev > 0.15: segs.append((round(prev - 0.05, 3), dur))
json.dump(segs, open(f'{wd}/segs.json', 'w'))
PY
python3 - "$WD" "$IN" <<'PY'
import json, subprocess, sys
wd, src = sys.argv[1], sys.argv[2]
for i, (a, b) in enumerate(json.load(open(f'{wd}/segs.json'))):
    w = f'{wd}/seg/{i:02d}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-to',str(b),'-i',src,'-vn','-ac','1','-ar','16000',w], check=True)
    subprocess.run(['npx','--yes','hyperframes','transcribe',w,'--engine','parakeet','--dir',f'{wd}/segt/{i:02d}'], capture_output=True)
out = []
for i, (a, b) in enumerate(json.load(open(f'{wd}/segs.json'))):
    try: W = json.load(open(f'{wd}/segt/{i:02d}/transcript.json'))
    except FileNotFoundError: W = []
    print(f'{i:02d} [{a:7.2f}-{b:7.2f}] ' + ' '.join(x['text'] for x in W))
    out += [{'text': x['text'], 'start': round(a + x['start'], 3), 'end': round(a + x['end'], 3), 'seg': i} for x in W]
json.dump(out, open(f'{wd}/transcript.json', 'w'), indent=0)
PY
