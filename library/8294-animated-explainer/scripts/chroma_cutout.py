#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

import cv2
import numpy as np


def read_image(path):
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    if img is None:
        raise SystemExit(f"cannot read {path}")
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:
        img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
    return img


def border_mask(h, w):
    mask = np.zeros((h, w), dtype=bool)
    mask[0, :] = True
    mask[-1, :] = True
    mask[:, 0] = True
    mask[:, -1] = True
    return mask


def border_connected(mask, min_area):
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    keep = np.zeros(num, dtype=bool)
    edges = np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])
    for idx in np.unique(edges):
        if idx and stats[idx, cv2.CC_STAT_AREA] >= min_area:
            keep[idx] = True
    return keep[labels]


def parse_crop(value):
    parts = [int(p) for p in value.split(",")]
    if len(parts) != 4:
        raise SystemExit("--crop expects x,y,w,h")
    return parts


def main():
    ap = argparse.ArgumentParser(description="Chroma-green cutout for character sprites")
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("--green-delta", type=int, default=40)
    ap.add_argument("--color-distance", type=float, default=80.0)
    ap.add_argument("--feather", type=float, default=2.0)
    ap.add_argument("--erode", type=int, default=1)
    ap.add_argument("--spill", type=float, default=0.8)
    ap.add_argument("--min-area", type=int, default=64)
    ap.add_argument("--crop", type=str, default=None)
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args()

    img = read_image(args.input)
    if args.crop:
        x, y, w, h = parse_crop(args.crop)
        img = img[y:y + h, x:x + w]

    b = img[:, :, 0].astype(np.int16)
    g = img[:, :, 1].astype(np.int16)
    r = img[:, :, 2].astype(np.int16)
    delta = g - np.maximum(r, b)
    candidate = delta > args.green_delta

    borders = border_mask(*img.shape[:2])
    border_pixels = img[borders & candidate].astype(np.float32)
    if border_pixels.size == 0:
        median = np.array([64, 177, 0], dtype=np.float32)
    else:
        median = np.median(border_pixels, axis=0)

    distance = np.linalg.norm(img.astype(np.float32) - median, axis=2)
    background_candidate = candidate & (distance < args.color_distance)
    background = border_connected(background_candidate, args.min_area)

    alpha = np.where(background, 0, 255).astype(np.uint8)
    if args.erode > 0:
        alpha = cv2.erode(alpha, np.ones((3, 3), np.uint8), iterations=args.erode)
    if args.feather > 0:
        alpha = cv2.GaussianBlur(alpha, (0, 0), args.feather / 2.0)

    rgb = img.astype(np.float32)
    green_floor = np.maximum(rgb[:, :, 2], rgb[:, :, 0])
    spill = rgb[:, :, 1] > green_floor
    rgb[:, :, 1] = np.where(
        spill,
        green_floor + (rgb[:, :, 1] - green_floor) * (1.0 - args.spill),
        rgb[:, :, 1]
    )

    out = np.clip(rgb, 0, 255).astype(np.uint8)
    rgba = np.dstack([out, alpha])
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    if not cv2.imwrite(str(output), rgba):
        raise SystemExit(f"cannot write {output}")

    if args.debug:
        debug = np.dstack([out, np.full_like(alpha, 255)])
        debug[background] = (0, 0, 255)
        cv2.imwrite(str(output.with_name(output.stem + "-mask.png")), debug)

    removed = float(np.count_nonzero(background)) / background.size * 100.0
    ys, xs = np.where(alpha > 8)
    box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
    print(f"wrote {output} alpha_box={box} removed={removed:.1f}% median_bgr={median.round(1).tolist()}")


if __name__ == "__main__":
    main()
