"""Hierarchical contact sheets for source inspection.

usage: contact_sheet.py <video> <out.jpg> --start S --end E --interval SEC [--cols N] [--tile W]
Every tile is stamped with its absolute source time in seconds.

The per-tile JPEGs are scratch and are deleted once the sheet is written; over a
full indexing pass they otherwise add up to hundreds of megabytes of files
nobody ever opens. Pass --keep-tiles when you need a single frame at full size.
"""
import argparse
import shutil
import subprocess
from pathlib import Path

import cv2


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--interval", type=float, default=2.0)
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--tile", type=int, default=360)
    ap.add_argument("--keep-tiles", action="store_true",
                    help="keep the per-tile JPEGs instead of deleting them")
    args = ap.parse_args()

    cap = cv2.VideoCapture(args.video)
    fps = cap.get(cv2.CAP_PROP_FPS)
    total = cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps if fps else 0
    cap.release()
    end = args.end if args.end is not None else total

    times = []
    t = args.start
    while t < end:
        times.append(round(t, 3))
        t += args.interval

    tmp = Path(args.out).with_suffix("")
    tmp.mkdir(parents=True, exist_ok=True)
    tiles = []
    for i, ts in enumerate(times):
        frame_path = tmp / f"f{i:04d}.jpg"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", str(ts), "-i", args.video,
             "-frames:v", "1", "-q:v", "3", "-y", str(frame_path)],
            check=False,
        )
        img = cv2.imread(str(frame_path))
        if img is None:
            continue
        h, w = img.shape[:2]
        th = int(args.tile * h / w)
        img = cv2.resize(img, (args.tile, th), interpolation=cv2.INTER_AREA)
        label = f"{ts:.2f}s"
        cv2.rectangle(img, (0, 0), (118, 26), (0, 0, 0), -1)
        cv2.putText(img, label, (5, 19), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 235, 255), 2)
        tiles.append(img)

    if not tiles:
        raise SystemExit("no frames sampled")

    cols = args.cols
    rows = (len(tiles) + cols - 1) // cols
    th, tw = tiles[0].shape[:2]
    import numpy as np

    sheet = np.zeros((rows * th, cols * tw, 3), dtype="uint8")
    for i, tile in enumerate(tiles):
        r, c = divmod(i, cols)
        sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = tile
    cv2.imwrite(args.out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
    if not args.keep_tiles:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{args.out} tiles={len(tiles)} span={args.start}->{end:.1f}s step={args.interval}s")


if __name__ == "__main__":
    main()
