"""Silhouette test for a pair of characters on the cast sheet.

    python check_sheet.py <cast-sheet.png> [--max-iou 0.85]

Reads the two silhouette boxes from engine/src/films/cast-sheet/layout.json, turns each into a black/white mask
and fails (exit 1) when the masks overlap too much: two characters that share a silhouette are not
recognisable apart at a glance.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

LAYOUT = Path(__file__).resolve().parents[1] / "engine/src/films/cast-sheet/layout.json"


def masks(png: Path):
    lay = json.loads(LAYOUT.read_text())
    img = np.asarray(Image.open(png).convert("L"), dtype=np.float32)
    out = []
    for x, y, w, h in lay["silhouettes"]:
        out.append(img[y:y + h, x:x + w] < 60)  # silhouettes are near-black on a light card
    return out


def iou(a, b):
    union = np.logical_or(a, b).sum()
    return float(np.logical_and(a, b).sum() / union) if union else 1.0


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("png", type=Path)
    ap.add_argument("--max-iou", type=float, default=0.85)
    a = ap.parse_args(argv)
    m = masks(a.png)
    if min(x.sum() for x in m) < 500:
        print("FAIL: a silhouette box is empty")
        return 1
    v = iou(*m)
    print(f"silhouette IoU {v:.3f} (max {a.max_iou})")
    return 0 if v < a.max_iou else 1


if __name__ == "__main__":
    sys.exit(main())
