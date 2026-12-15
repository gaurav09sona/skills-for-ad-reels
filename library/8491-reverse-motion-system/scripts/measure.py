#!/usr/bin/env python3
"""
measure.py — The Reverse Motion System, stage 1/2.

Reads a reference video from pixels alone and writes a measured spec.json:
beat structure, per-beat camera motion, elements (bright blobs), palette,
and a global look pass. Method follows the Anthem reverse-engineering
report: frame-diff cuts scored against the local median, fitted black and
flash detectors, Farneback optical flow solved for a similarity transform.

Usage:
    python measure.py reference.mp4 [-o spec.json] [--max-dim 480]

Output: spec.json (the contract stage 2 reads — never re-derive from pixels).
"""

import argparse
import json
import sys

import cv2
import numpy as np


# ---------------------------------------------------------------- decode

def decode(path, max_dim):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        sys.exit(f"cannot open {path}")
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    scale = max_dim / max(src_w, src_h) if max(src_w, src_h) > max_dim else 1.0
    frames = []
    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        if scale < 1.0:
            bgr = cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        frames.append(bgr)
    cap.release()
    if not frames:
        sys.exit("no frames decoded")
    return frames, fps, (src_w, src_h)


# ------------------------------------------------------- structure pass

def largest_gap_threshold(values, floor, ceil):
    """Sort a distribution, threshold at the midpoint of its widest gap
    inside [floor, ceil] — the report's recurring split method."""
    v = np.sort(np.asarray(values, dtype=np.float64))
    v = v[(v >= floor) & (v <= ceil)]
    if len(v) < 4:
        return (floor + ceil) / 2.0
    gaps = np.diff(v)
    i = int(np.argmax(gaps))
    return float((v[i] + v[i + 1]) / 2.0)


def measure_structure(frames, fps):
    n = len(frames)
    grey = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    luma = np.array([g.mean() for g in grey])
    stds = np.array([g.std() for g in grey])

    # black windows: fitted threshold in the dark end of the luma distribution
    black_thr = largest_gap_threshold(luma, luma.min(), np.percentile(luma, 40))
    black = luma < black_thr

    # flat white flash: near-zero texture + bright
    flash_luma_thr = max(150.0, float(np.percentile(luma, 95)))
    flash = (stds < 2.0) & (luma > flash_luma_thr)

    # frame-diff cuts as ratio vs local median (absolute thresholds are unusable)
    diffs = np.zeros(n)
    for i in range(1, n):
        diffs[i] = float(np.mean(cv2.absdiff(grey[i], grey[i - 1])))
    cuts = []
    for i in range(1, n):
        lo, hi = max(0, i - 5), min(n, i + 6)
        med = float(np.median(diffs[lo:hi])) or 1e-6
        if diffs[i] / med > 4.0 and diffs[i] > 8.0:
            cuts.append(i)

    # beat boundaries = cuts + black/flash window edges
    bounds = {0, n}
    bounds.update(cuts)
    for mask in (black, flash):
        for i in range(1, n):
            if mask[i] != mask[i - 1]:
                bounds.add(i)
    bounds = sorted(bounds)

    beats = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        if b - a < 2:  # merge 1-frame slivers into the next beat
            continue
        kind = "scene"
        if black[a:b].mean() > 0.8:
            kind = "black-gap"
        elif flash[a:b].mean() > 0.8:
            kind = "flash"
        beats.append({
            "id": f"beat-{len(beats):02d}",
            "kind": kind,
            "frames": [int(a), int(b - 1)],
            "time": [round(a / fps, 3), round(b / fps, 3)],
        })
    return beats, luma, black_thr


# --------------------------------------------------------- camera pass

def solve_similarity(prev, curr, lit_thr=28):
    """Farneback flow on lit pixels → least-squares similarity
    (scale, rotation, tx, ty). Returns None on unsolvable frames."""
    mask = cv2.max(prev, curr) > lit_thr
    if mask.mean() < 0.005:
        return None
    flow = cv2.calcOpticalFlowFarneback(prev, curr, None, 0.5, 3, 15, 3, 5, 1.2, 0)
    ys, xs = np.where(mask)
    if len(xs) > 4000:  # subsample for speed
        sel = np.random.default_rng(7).choice(len(xs), 4000, replace=False)
        ys, xs = ys[sel], xs[sel]
    h, w = prev.shape
    cx, cy = w / 2.0, h / 2.0
    x0, y0 = xs - cx, ys - cy
    x1 = x0 + flow[ys, xs, 0]
    y1 = y0 + flow[ys, xs, 1]
    # x1 = a*x0 - b*y0 + tx ; y1 = b*x0 + a*y0 + ty
    A = np.zeros((2 * len(x0), 4))
    A[0::2, 0], A[0::2, 1], A[0::2, 2] = x0, -y0, 1
    A[1::2, 0], A[1::2, 1], A[1::2, 3] = y0, x0, 1
    rhs = np.empty(2 * len(x0))
    rhs[0::2], rhs[1::2] = x1, y1
    sol, *_ = np.linalg.lstsq(A, rhs, rcond=None)
    a, b, tx, ty = sol
    scale = float(np.hypot(a, b))
    rot = float(np.degrees(np.arctan2(b, a)))
    # per-step admissibility guard (report §4.2): reject non-physical moves
    if not (0.5 < scale < 2.0) or abs(rot) > 25.0:
        return None
    return scale, rot, float(tx), float(ty)


def measure_camera(frames, beats):
    grey = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    for beat in beats:
        if beat["kind"] != "scene":
            beat["camera"] = {"move": "none"}
            continue
        a, b = beat["frames"]
        scales, rots, txs, tys = [], [], [], []
        for i in range(a + 1, b + 1):
            s = solve_similarity(grey[i - 1], grey[i])
            if s:
                scales.append(s[0]); rots.append(s[1]); txs.append(s[2]); tys.append(s[3])
        if not scales:
            beat["camera"] = {"move": "static"}
            continue
        ms, mr = float(np.median(scales)), float(np.median(rots))
        mx, my = float(np.median(txs)), float(np.median(tys))
        if ms > 1.006:
            move = "push-in"
        elif ms < 0.994:
            move = "pull-back"
        elif abs(mr) > 0.5:
            move = "roll-cw" if mr > 0 else "roll-ccw"
        elif abs(mx) > 0.8 or abs(my) > 0.8:
            move = "pan" if abs(mx) >= abs(my) else "tilt"
        else:
            move = "static"
        beat["camera"] = {
            "move": move,
            "scale_per_frame": round(ms, 4),
            "rotation_deg_per_frame": round(mr, 3),
            "translate_px_per_frame": [round(mx, 2), round(my, 2)],
        }
    return beats


# ------------------------------------------------- elements + palette

def measure_elements(frames, beats, lit_thr=28):
    for beat in beats:
        if beat["kind"] != "scene":
            beat["elements"], beat["palette"] = [], []
            continue
        a, b = beat["frames"]
        mid = frames[(a + b) // 2]
        grey = cv2.cvtColor(mid, cv2.COLOR_BGR2GRAY)
        _, lit = cv2.threshold(grey, lit_thr, 255, cv2.THRESH_BINARY)
        cnt, labels, stats, cents = cv2.connectedComponentsWithStats(lit)
        h, w = grey.shape
        blobs = []
        order = np.argsort(stats[1:, cv2.CC_STAT_AREA])[::-1] + 1  # skip background
        for lab in order[:6]:
            area = int(stats[lab, cv2.CC_STAT_AREA])
            if area < 0.001 * h * w:
                break
            x, y, bw, bh = (int(stats[lab, k]) for k in (
                cv2.CC_STAT_LEFT, cv2.CC_STAT_TOP, cv2.CC_STAT_WIDTH, cv2.CC_STAT_HEIGHT))
            ar = bh / bw if bw else 0
            shape = "line" if (ar > 6 or ar < 0.17) else ("square" if 0.8 < ar < 1.25 else "rect")
            blobs.append({
                "shape": shape,
                "center_norm": [round(cents[lab][0] / w, 3), round(cents[lab][1] / h, 3)],
                "size_norm": [round(bw / w, 3), round(bh / h, 3)],
                "area_frac": round(area / (h * w), 4),
            })
        beat["elements"] = blobs

        # palette: k-means over lit pixels of the mid frame
        pix = mid[lit > 0].reshape(-1, 3).astype(np.float32)
        if len(pix) >= 30:
            k = min(3, len(pix))
            _, _, centers = cv2.kmeans(
                pix, k, None,
                (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 12, 1.0),
                2, cv2.KMEANS_PP_CENTERS)
            beat["palette"] = ["#%02X%02X%02X" % (int(c[2]), int(c[1]), int(c[0]))
                               for c in centers]
        else:
            beat["palette"] = []
    return beats


def measure_look(frames, luma):
    dark = frames[int(np.argmin(luma))]
    floor = float(cv2.cvtColor(dark, cv2.COLOR_BGR2GRAY).mean())
    return {
        "background_floor_luma": round(floor, 2),
        "grain": "subtle static film grain",
        "bloom": "soft glow around every lit element, threshold-free",
    }


# ----------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description="Measure a reference video into spec.json")
    ap.add_argument("video")
    ap.add_argument("-o", "--out", default="spec.json")
    ap.add_argument("--max-dim", type=int, default=480)
    args = ap.parse_args()

    print(f"[1/4] decoding {args.video} ...")
    frames, fps, src = decode(args.video, args.max_dim)
    print(f"      {len(frames)} frames @ {fps:.2f} fps, source {src[0]}x{src[1]}")

    print("[2/4] structure (cuts, black windows, flashes) ...")
    beats, luma, black_thr = measure_structure(frames, fps)
    print(f"      {len(beats)} beats, black threshold {black_thr:.2f}")

    print("[3/4] camera (optical flow similarity solve) ...")
    beats = measure_camera(frames, beats)

    print("[4/4] elements + palette + look ...")
    beats = measure_elements(frames, beats)
    look = measure_look(frames, luma)

    spec = {
        "source": {"file": args.video, "fps": round(fps, 3),
                   "frames": len(frames), "duration_s": round(len(frames) / fps, 3),
                   "resolution": list(src)},
        "beats": beats,
        "look": look,
    }
    with open(args.out, "w") as f:
        json.dump(spec, f, indent=2)
    scenes = sum(1 for b in beats if b["kind"] == "scene")
    print(f"\nspec written -> {args.out}  ({scenes} scene beats, "
          f"{len(beats) - scenes} black/flash windows)")


if __name__ == "__main__":
    main()
