#!/usr/bin/env python3
"""
Build a rectified canonical 520x680 QR card template from a video frame.
Canonical QR square sits at [[60,140],[460,140],[460,540],[60,540]] (400x400 with surrounding context).

Two modes:
  1) --auto: uses OpenCV QRCodeDetector on the frame at --time (for sharp decodable QRs)
  2) --corners "tlx,tly,trx,try,brx,bry,blx,bly": uses exact 4 corners measured in 1080w coords
     (from inspect_video.py --grid-times) — works even for out-of-focus / HDR-bloomed QRs!
"""
import argparse
import os
import subprocess
import sys
import cv2
import numpy as np

QUAD_TPL = np.float32([[60, 140], [460, 140], [460, 540], [60, 540]])


def extract_frame_1080w(video, t_sec):
    tmp = f"/tmp/tpl_frame_{os.getpid()}.png"
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{t_sec:.3f}", "-i", video, "-frames:v", "1", "-vf", "scale=1080:-2", tmp],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    im = cv2.imread(tmp)
    os.remove(tmp)
    if im is None:
        raise RuntimeError(f"Failed to read frame at {t_sec}s from {video}")
    return im


def main():
    ap = argparse.ArgumentParser(description="Build canonical 520x680 rectified QR template.")
    ap.add_argument("--video", required=True)
    ap.add_argument("--time", type=float, required=True, help="Timestamp in seconds")
    ap.add_argument("--out", required=True, help="Output PNG path")
    ap.add_argument("--auto", action="store_true", help="Auto-detect QR corners via OpenCV QRCodeDetector")
    ap.add_argument("--corners", default="", help="8 comma-separated coords in 1080w space: tlx,tly,trx,try,brx,bry,blx,bly")
    args = ap.parse_args()

    im = extract_frame_1080w(args.video, args.time)

    if args.auto:
        det = cv2.QRCodeDetector()
        ok, pts = det.detect(im)
        if not ok or pts is None:
            sys.exit("Auto QR detection failed on this frame. Generate a grid with inspect_video.py --grid-times and pass --corners.")
        src = pts.reshape(4, 2).astype(np.float32)
        print("Auto-detected corners (1080w):", np.round(src, 1).tolist())
    else:
        vals = [float(x.strip()) for x in args.corners.split(",") if x.strip()]
        if len(vals) != 8:
            sys.exit("Provide either --auto or --corners with 8 numbers (tlx,tly,trx,try,brx,bry,blx,bly).")
        src = np.float32(vals).reshape(4, 2)

    H = cv2.getPerspectiveTransform(src, QUAD_TPL)
    card = cv2.warpPerspective(im, H, (520, 680))
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    cv2.imwrite(args.out, card)
    print(f"Saved canonical 520x680 QR template -> {args.out}")


if __name__ == "__main__":
    main()
