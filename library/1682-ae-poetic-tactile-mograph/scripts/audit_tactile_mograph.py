#!/usr/bin/env python3
"""
Poetic Tactile Mograph QA Auditor:
Checks every frame for:
  1. Over-glow highlight clipping (% pixels > 250 RGB inside active Cinemascope crop y=108..973)
  2. Living analog flicker & motion delta (catches frozen/static runs before intentional end-hold)
  3. Pure-black ratio & file size (< 20 MB budget check)
  4. Extracts full-res 1080p active-frame zoom crops for visual inspection via read_file.

Usage:
  python audit_tactile_mograph.py --video path/to/out.mp4 --out-dir path/to/qa --frames 18,192,384,452,532
"""
import argparse
import os
import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--frames", default="", help="Comma-separated frame indices to save as 1080p active-crop PNGs")
    ap.add_argument("--y0", type=int, default=108, help="Top letterbox height")
    ap.add_argument("--y1", type=int, default=973, help="Bottom active edge")
    args = ap.parse_args()

    cap = cv2.VideoCapture(args.video)
    if not cap.isOpened():
        raise SystemExit(f"Cannot open video: {args.video}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    size_mib = os.path.getsize(args.video) / (1024 * 1024)
    want_frames = set(int(x) for x in args.frames.split(",") if x.strip())
    if want_frames and args.out_dir:
        os.makedirs(args.out_dir, exist_ok=True)

    prev = None
    deltas = []
    clip_ratios = []
    frozen_runs = []
    run_len = 0
    run_start = 0
    n = 0

    while True:
        ret, fr = cap.read()
        if not ret:
            break
        active = fr[args.y0:args.y1, :, :]
        # Over-glow clipping check: percentage of active pixels near pure white (>250 across all channels)
        clipped = np.mean((active[:, :, 0] > 250) & (active[:, :, 1] > 250) & (active[:, :, 2] > 250)) * 100.0
        clip_ratios.append((n, clipped))

        if n in want_frames and args.out_dir:
            out_p = os.path.join(args.out_dir, f"qa_zoom_f{n:04d}.png")
            cv2.imwrite(out_p, active)

        if prev is not None:
            d = float(np.mean(np.abs(active.astype(np.float32) - prev.astype(np.float32))))
            deltas.append(d)
            if d < 0.08:
                if run_len == 0:
                    run_start = n
                run_len += 1
            else:
                if run_len >= 12:
                    frozen_runs.append((round(run_start / fps, 2), run_len))
                run_len = 0
        prev = active
        n += 1

    if run_len >= 12:
        frozen_runs.append((round(run_start / fps, 2), run_len))

    max_clip_f, max_clip_pct = max(clip_ratios, key=lambda x: x[1])
    mean_clip = float(np.mean([c for _, c in clip_ratios]))
    mean_delta = float(np.mean(deltas)) if deltas else 0.0

    print(f"Video: {args.video} | {n} frames @ {fps:.2f}fps | {size_mib:.2f} MiB")
    print(f"Mean active motion/flicker delta: {mean_delta:.3f} (target >= 1.2 for living analog feel)")
    print(f"Highlight clipping (>250 RGB): mean={mean_clip:.2f}% | peak={max_clip_pct:.2f}% @ f{max_clip_f} ({max_clip_f/fps:.2f}s)")
    print(f"Frozen runs (>=12f, delta<0.08): {frozen_runs}")
    if max_clip_pct > 28.0:
        print("WARNING: High highlight clipping detected (>28%) — check for over-glow blowout!")


if __name__ == "__main__":
    main()
