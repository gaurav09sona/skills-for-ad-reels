#!/usr/bin/env python3
"""Side-by-side compare: reference (left) vs ours (right) at the same timestamps, tiled into one image.

    python3 compare.py --a reference.mp4 --b ours.mp4 --times 1.5,2.0 --out compare.jpg [--w 640] [--cols 2]

Either input may also be a still image (png/jpg); it is then used for every timestamp.
"""
import argparse, subprocess, io
from PIL import Image, ImageDraw
ap = argparse.ArgumentParser()
ap.add_argument('--a', required=True, help='reference video or image')
ap.add_argument('--b', required=True, help='our video or image')
ap.add_argument('--times', default='0', help='comma-separated seconds')
ap.add_argument('--out', required=True)
ap.add_argument('--w', type=int, default=640)
ap.add_argument('--cols', type=int, default=2)
a = ap.parse_args()
w, h = a.w, a.w * 9 // 16

def grab(v, t):
    if v.lower().endswith(('.png', '.jpg', '.jpeg', '.webp')):
        return Image.open(v).convert('RGB').resize((w, h))
    png = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'],
                         capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGB').resize((w, h))

ts = [float(x) for x in a.times.split(',')]
cols = a.cols; rows = (len(ts) + cols - 1) // cols
S = Image.new('RGB', (cols * 2 * w + (cols - 1) * 12, rows * (h + 18)), 'white'); d = ImageDraw.Draw(S)
for i, t in enumerate(ts):
    x = (i % cols) * (2 * w + 12); y = (i // cols) * (h + 18)
    S.paste(grab(a.a, t), (x, y + 18)); S.paste(grab(a.b, t), (x + w, y + 18))
    d.text((x + 3, y + 3), f'{t:.3f}s  reference | ours', fill='black')
S.save(a.out, quality=85); print(a.out)
