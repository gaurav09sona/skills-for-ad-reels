"""Render one evidence still per cut using the exact delivered crop.

Reviewing the delivered crop (not the raw source frame) is the point: it proves
both that the right thing is on screen and that the crop did not push it out.
"""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

from cropgeom import FG_H, FG_W, ROOT, crop_window, load

WHEN = sys.argv[1] if len(sys.argv) > 1 else "mid"  # mid | start | end
sources, cuts = load()
out_dir = ROOT / "work" / "evidence"
out_dir.mkdir(parents=True, exist_ok=True)

tiles = []
for cut in cuts:
    source = sources[cut["sourceId"]]
    cw, ch, cx, cy = crop_window(source, cut)
    if WHEN == "start":
        t = cut["sourceStartMs"] + 60
    elif WHEN == "end":
        t = cut["sourceEndMs"] - 60
    else:
        t = (cut["sourceStartMs"] + cut["sourceEndMs"]) // 2
    path = out_dir / f"{cut['id']}_{WHEN}.jpg"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", f"{t/1000:.3f}", "-i", str(ROOT / source["path"]),
         "-frames:v", "1", "-vf", f"crop={cw}:{ch}:{cx}:{cy},scale={FG_W}:{FG_H}",
         "-q:v", "2", "-y", str(path)],
        check=True,
    )
    img = cv2.imread(str(path))
    img = cv2.resize(img, (540, 304), interpolation=cv2.INTER_AREA)
    cv2.rectangle(img, (0, 0), (540, 30), (0, 0, 0), -1)
    cv2.putText(img, f"{cut['id']} {cut['fromMs']/1000:.1f}s {cut['sourceId']}",
                (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 235, 255), 2)
    tiles.append(img)
    print(f"{cut['id']:8s} {cut['sourceId']:12s} src={t/1000:8.2f}s crop={cw}x{ch}+{cx}+{cy}")

cols = 4
rows = (len(tiles) + cols - 1) // cols
sheet = np.zeros((rows * 304, cols * 540, 3), dtype="uint8")
for i, tile in enumerate(tiles):
    r, c = divmod(i, cols)
    sheet[r * 304:(r + 1) * 304, c * 540:(c + 1) * 540] = tile
sheet_path = ROOT / "work" / "index" / f"evidence_{WHEN}.jpg"
cv2.imwrite(str(sheet_path), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(f"\n{sheet_path}")
