"""Tile a video into timestamped sheets. Usage: python sheet.py <video> <out.jpg> <every_n_frames> [fps]"""
import sys, av
from PIL import Image, ImageDraw

v, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
fps = float(sys.argv[4]) if len(sys.argv) > 4 else 24.0
fr = []
for i, f in enumerate(av.open(v).decode(video=0)):
    if i % n == 0:
        fr.append((i / fps, f.to_image().resize((200, 150))))
rows = (len(fr) + 9) // 10
s = Image.new("RGB", (2000, rows * 150))
d = ImageDraw.Draw(s)
for k, (t, im) in enumerate(fr):
    x, y = (k % 10) * 200, (k // 10) * 150
    s.paste(im, (x, y))
    d.rectangle([x, y, x + 40, y + 12], fill="black")
    d.text((x + 2, y), f"{t:.2f}", fill="yellow")
s.save(out, quality=82)
print(len(fr))
