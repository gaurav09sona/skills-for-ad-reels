#!/usr/bin/env python3
"""Automated quality checker for a vfxkit project — the vision-free feedback loop.

Loads a project's build(), then samples frames and reports the mistakes weak
models make most: empty frames, off-screen / clipped text, low text contrast,
overlapping text. Prints actionable warnings so you can fix WITHOUT looking at
an image. Run this before rendering the full video.

  python <skill>/scripts/check_comp.py my_video.py

Exit code 0 = clean; 1 = issues found (read the warnings).
"""
import argparse
import importlib.util
import os
import sys

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SKILL_ROOT)
os.environ.setdefault("VFXKIT_HOME", SKILL_ROOT)

import numpy as np
from vfxkit.layer import TextLayer

G, R, Y, X = "\033[1;32m", "\033[1;31m", "\033[1;33m", "\033[0m"


def lum(rgb):
    return float(0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2])


def contrast(a, b):
    lo, hi = sorted([a, b])
    return (hi + 0.05) / (lo + 0.05)


def load_build(path):
    spec = importlib.util.spec_from_file_location("vfx_project", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    fn = getattr(mod, "build", None) or getattr(mod, "build_comp", None)
    if fn is None:
        raise SystemExit(f"{path} must define build() returning a vfxkit.Composition")
    return fn


def bbox_of(alpha, thr=0.1):
    ys, xs = np.where(alpha > thr)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())


def render_without_text(comp, t):
    """Composite only the non-text, non-effect backdrop at time t."""
    layers, effects = comp.layers, comp.effects
    try:
        comp.layers = [L for L in layers if not isinstance(L, TextLayer)]
        comp.effects = []
        return comp._render_single(t)
    finally:
        comp.layers, comp.effects = layers, effects


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    args = ap.parse_args()

    comp = load_build(args.project)()
    W, H, D = comp.width, comp.height, comp.duration
    issues = []

    def warn(msg):
        issues.append(msg)
        print(f"{Y}[WARN]{X} {msg}")

    print(f"checking {os.path.basename(args.project)}  ({W}x{H}, {comp.fps}fps, {D}s, {len(comp.layers)} layers)")

    # 1) empty / near-empty frames
    bg_plate = comp._bg
    for frac in (0.05, 0.2, 0.4, 0.6, 0.8, 0.97):
        t = D * frac
        frame = comp.render_frame(t)
        diff = np.abs(frame[..., :3] - bg_plate[..., :3]).max(axis=-1)
        lit = float((diff > 0.06).mean())
        if lit < 0.004:
            warn(f"t={t:.1f}s: frame looks almost empty ({lit*100:.2f}% lit). "
                 f"Element missing/invisible? check start/end windows & opacity keys.")

    # 2) per-text-layer checks: clipping, contrast
    texts = [L for L in comp.layers if isinstance(L, TextLayer)]
    for idx, L in enumerate(texts):
        # time of peak opacity
        ts = np.linspace(0, D, 60)
        ops = [float(np.clip(L.opacity.value(tt), 0, 1)) for tt in ts]
        tb = ts[int(np.argmax(ops))]
        if max(ops) < 0.3:
            continue
        la = L.render_into(W, H, tb)
        if la is None:
            continue
        bb = bbox_of(la[..., 3])
        if bb is None:
            continue
        m = la[..., 3]
        msum = m.sum() + 1e-6
        # off-screen / clipped: compare the layer's PLACED extent to the frame
        # (rendered bbox is post-clip, so it can't reveal off-screen overflow).
        src = getattr(L, "source", None)
        if isinstance(src, np.ndarray):
            sh, sw = src.shape[:2]
            sc = L.scale.value(tb)
            sx = float(sc if np.ndim(sc) == 0 else sc[0])
            sy = float(sc if np.ndim(sc) == 0 else sc[1])
            pw, ph = sw * sx, sh * sy
            pos = L.position.value(tb) if L.position._explicit else [W / 2, H / 2]
            ax, ay = L.anchor
            left, top = pos[0] - ax * pw, pos[1] - ay * ph
            right, bot = left + pw, top + ph
            over = max(-left, right - W, -top, bot - H)
            if over > 3:
                warn(f"text layer #{idx} overflows the frame by ~{over:.0f}px at t={tb:.1f}s "
                     f"(placed {pw:.0f}x{ph:.0f}). Shrink size or move it inward — it's being clipped.")
        # contrast vs backdrop
        txt_rgb = (la[..., :3] * m[..., None]).reshape(-1, 3).sum(0) / msum
        bgf = render_without_text(comp, tb)
        bg_lum = float((np.dot(bgf[..., :3], [0.2126, 0.7152, 0.0722]) * m).sum() / msum)
        cr = contrast(lum(txt_rgb), bg_lum)
        if cr < 2.0:
            warn(f"text layer #{idx} low contrast {cr:.2f}:1 at t={tb:.1f}s "
                 f"(text lum {lum(txt_rgb):.2f} vs bg {bg_lum:.2f}). "
                 f"Use a contrasting color, add a scrim/shadow, or darken the area behind it.")

    # 3) overlapping text at mid-point
    mid = D * 0.5
    boxes = []
    for idx, L in enumerate(texts):
        if float(np.clip(L.opacity.value(mid), 0, 1)) < 0.3:
            continue
        la = L.render_into(W, H, mid)
        if la is None:
            continue
        bb = bbox_of(la[..., 3])
        if bb:
            boxes.append((idx, bb))
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            (ai, A), (bj, B) = boxes[i], boxes[j]
            ix = max(0, min(A[2], B[2]) - max(A[0], B[0]))
            iy = max(0, min(A[3], B[3]) - max(A[1], B[1]))
            inter = ix * iy
            amin = min((A[2] - A[0]) * (A[3] - A[1]), (B[2] - B[0]) * (B[3] - B[1])) + 1e-6
            if inter / amin > 0.15:
                warn(f"text layers #{ai} and #{bj} overlap at t={mid:.1f}s "
                     f"({inter/amin*100:.0f}% of the smaller). Separate them or stagger timing.")

    print()
    if issues:
        print(f"{R}[ISSUES]{X} {len(issues)} potential problem(s) above. Fix, then re-run check_comp + render a --still to confirm.")
        return 1
    print(f"{G}[CLEAN]{X} no obvious problems. Render a --still at a key moment to eyeball it, then render the video.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
