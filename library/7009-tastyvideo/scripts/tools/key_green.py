#!/usr/bin/env python3
"""Chroma-key green-screen frames and KEEP their position in the full frame.

Output: one RGBA png per input, cropped to the subject, plus sprites.json with each crop's top-left
corner and size in the original (e.g. 1920x1080) frame. When an image model drew the character on
#00FF00 using your layout frame as reference, the character already stands at the right spot;
cropping without recording that offset throws the alignment away.

    python3 key_green.py raw/*.png --out project/sprites [--soft 30 --hard 100 --pad 4]
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='+'); ap.add_argument('--out', required=True)
ap.add_argument('--soft', type=float, default=30, help='green dominance where transparency starts')
ap.add_argument('--hard', type=float, default=100, help='green dominance where it is fully transparent')
ap.add_argument('--pad', type=int, default=4)
a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
meta_p = out / 'sprites.json'; meta = json.loads(meta_p.read_text()) if meta_p.exists() else {}
for f in a.files:
    im = np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    spill = g - np.maximum(r, b)                                   # how green-dominant each pixel is
    alpha = 1 - np.clip((spill - a.soft) / (a.hard - a.soft), 0, 1)
    g2 = np.where(spill > 0, np.minimum(g, np.maximum(r, b) + 0.25 * np.clip(spill, 0, 30)), g)   # de-spill edges
    rgba = np.dstack([r, g2, b, alpha * 255]).clip(0, 255).astype(np.uint8)
    ys, xs = np.where(alpha > 0.05)
    if len(xs) == 0: print('empty', f); continue
    x0, y0 = max(0, xs.min() - a.pad), max(0, ys.min() - a.pad)
    x1, y1 = min(im.shape[1], xs.max() + a.pad + 1), min(im.shape[0], ys.max() + a.pad + 1)
    name = Path(f).stem
    Image.fromarray(rgba[y0:y1, x0:x1]).save(out / f'{name}.png')
    meta[name] = {'x': int(x0), 'y': int(y0), 'w': int(x1 - x0), 'h': int(y1 - y0)}
    print(name, meta[name])
meta_p.write_text(json.dumps(meta, indent=1))
