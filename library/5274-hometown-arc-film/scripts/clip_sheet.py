#!/usr/bin/env python3
"""Contact sheet for picking clean motion windows: 4 time samples per clip, labelled.

usage: clip_sheet.py --project P --out sheet.jpg [--scenes 01 02 ...]
Look for: real motion inside the window you will use, no morphing (late-clip artefacts are
common after ~5 s), no new objects crossing the title band, the arc still where it should be.
"""
import argparse, subprocess, json
from pathlib import Path
import numpy as np, cv2

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))

def grab(f, t, w=400, h=225):
    raw = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', str(f), '-frames:v', '1',
                                   '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'])
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).copy()

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--scenes', nargs='*')
    a = ap.parse_args()
    ids = a.scenes or [f'{i:02d}' for i in range(1, 38)]
    rows = []
    for s in ids:
        f = a.project/'clips'/f'scene{s}.mp4'
        if not f.exists():
            print('missing', f); continue
        d = dur(f)
        ts = [0.1, d*0.33, d*0.63, d-0.15] if d < 5 else [0.2, 2, 4, 6, d-0.2]
        fr = []
        for t in ts:
            im = grab(f, t); cv2.putText(im, f's{s} {t:.1f}s', (6, 18), 0, 0.5, (0, 255, 255), 1); fr.append(im)
        while len(fr) < 5: fr.append(np.zeros_like(fr[0]))
        rows.append(np.hstack(fr))
    cv2.imwrite(str(a.out), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])
    print('wrote', a.out)

if __name__ == '__main__':
    main()
