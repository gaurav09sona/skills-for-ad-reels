# composite_shot.py — cut element layers out with SAM and paste them onto the background.
#
# Usage:
#   python composite_shot.py --shot-dir <dir> [--sam-ckpt <dir>]
#
# Expects in <dir>:
#   background.png          full-canvas base layer
#   <element>.png           one file per element layer (env/character/prop/...),
#                           each generated as an isolated subject on plain parchment paper
#   shot_layout.json        optional; auto-created with defaults if missing.
#                           {"canvas": [1664, 928],
#                            "layers": [{"name": "env", "x": 1130, "y": 320,
#                                        "target_w": 830, "rotation_deg": -1.5}, ...]}
#                           x/y = center of the pasted cutout in canvas coords,
#                           target_w = cutout width in px after scaling,
#                           layers are pasted in list order (later = on top).
#
# Outputs in <dir>:
#   <element>_cut.png       RGBA cutout (torn paper border kept) — Remotion consumes these
#   _check/<element>_mask.png  mask overlay for inspection
#   composite.png           final canvas-sized composite preview
import argparse
import json
import os

import cv2
import numpy as np
import torch
from PIL import Image
from segment_anything import sam_model_registry, SamPredictor

DEFAULT_SAM_DIR = r"D:\ComfyUI\models\sam"

BG_DIST_THRESH = 28   # RGB distance from border background color that counts as subject
UNION_GROW_PX = 18    # color-mask pixels must lie within this distance of the SAM mask
FINAL_DILATE_PX = 2   # swallow the cream/white torn border
CLOSE_K = 5
CROP_PAD = 8


def pick_model(ckpt_dir):
    for mt, fn in [("vit_h", "sam_vit_h_4b8939.pth"), ("vit_b", "sam_vit_b_01ec64.pth")]:
        p = os.path.join(ckpt_dir, fn)
        if os.path.exists(p):
            return mt, p
    raise SystemExit("no SAM checkpoint in " + ckpt_dir)


def largest_cc(m):
    num, lab, stats, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    if num <= 1:
        return m.astype(bool)
    idx = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return lab == idx


def fill_holes(m):
    inv = np.pad((~m).astype(np.uint8) * 255, 1, constant_values=255)
    ff = np.zeros((inv.shape[0] + 2, inv.shape[1] + 2), np.uint8)
    cv2.floodFill(inv, ff, (0, 0), 128)
    return m | (inv[1:-1, 1:-1] == 255)


def extract_mask(img, predictor):
    """Subject = SAM mask of the centered object, unioned with nearby non-background
    color pixels so the torn paper border survives."""
    H, W = img.shape[:2]
    cx, cy = W // 2, H // 2
    inset = 10
    pos = [(cx, cy), (cx - W // 12, cy), (cx + W // 12, cy),
           (cx, cy - H // 12), (cx, cy + H // 12)]
    neg = [(inset, inset), (W - inset, inset), (inset, H - inset), (W - inset, H - inset),
           (cx, inset), (cx, H - inset), (inset, cy), (W - inset, cy)]
    coords = np.array(pos + neg, dtype=np.float32)
    labels = np.array([1] * len(pos) + [0] * len(neg), dtype=np.int32)
    cands, scores, _ = predictor.predict(point_coords=coords, point_labels=labels,
                                         multimask_output=True)
    order = np.argsort(-scores)
    sam_m = None
    for i in order:
        frac = cands[i].mean()
        if 0.005 < frac < 0.85:   # reject tiny fragments and whole-image masks
            sam_m = cands[i]
            break
    if sam_m is None:
        sam_m = cands[order[0]]

    border = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3),
                             img[:, :8].reshape(-1, 3), img[:, -8:].reshape(-1, 3)])
    bg_col = np.median(border, axis=0)
    dist = np.linalg.norm(img.astype(np.float32) - bg_col, axis=2)
    color_m = dist > BG_DIST_THRESH

    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * UNION_GROW_PX + 1,) * 2)
    near_sam = cv2.dilate(sam_m.astype(np.uint8), k) > 0
    m = largest_cc(sam_m | (color_m & near_sam))

    if FINAL_DILATE_PX > 0:
        k2 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * FINAL_DILATE_PX + 1,) * 2)
        m = cv2.dilate(m.astype(np.uint8), k2) > 0
        m = m & (color_m | near_sam)  # don't grow into plain background
        m = largest_cc(m)
    k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (CLOSE_K, CLOSE_K))
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, k3) > 0
    return fill_holes(m)


def cutout(img, m):
    ys, xs = np.where(m)
    y0, y1 = max(0, ys.min() - CROP_PAD), min(img.shape[0], ys.max() + 1 + CROP_PAD)
    x0, x1 = max(0, xs.min() - CROP_PAD), min(img.shape[1], xs.max() + 1 + CROP_PAD)
    rgba = np.dstack([img, (m * 255).astype(np.uint8)])
    return rgba[y0:y1, x0:x1]


def overlay(img, m):
    vis = (img * 0.45).astype(np.uint8)
    vis[m] = (0.45 * np.array([255, 70, 70]) + 0.55 * vis[m]).astype(np.uint8)
    cnts, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(vis, cnts, -1, (0, 255, 0), 2)
    return vis


def default_layout(names, canvas):
    W, H = canvas
    slots = {
        "env":         dict(x=int(W * 0.68), y=int(H * 0.34), target_w=int(W * 0.50), rotation_deg=-1.5),
        "environment": dict(x=int(W * 0.68), y=int(H * 0.34), target_w=int(W * 0.50), rotation_deg=-1.5),
        "character":   dict(x=int(W * 0.30), y=int(H * 0.56), target_w=int(W * 0.42), rotation_deg=1.0),
        "prop":        dict(x=int(W * 0.70), y=int(H * 0.80), target_w=int(W * 0.36), rotation_deg=2.0),
        "props":       dict(x=int(W * 0.70), y=int(H * 0.80), target_w=int(W * 0.36), rotation_deg=2.0),
    }
    layers = []
    for n in names:
        layers.append({"name": n, **slots.get(n, dict(x=W // 2, y=H // 2, target_w=W // 2, rotation_deg=0))})
    return {"canvas": list(canvas), "layers": layers}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--shot-dir", required=True)
    ap.add_argument("--sam-ckpt", default=DEFAULT_SAM_DIR, help="dir containing sam_vit_*.pth")
    args = ap.parse_args()
    d = args.shot_dir
    check_dir = os.path.join(d, "_check")
    os.makedirs(check_dir, exist_ok=True)

    bg_path = os.path.join(d, "background.png")
    if not os.path.exists(bg_path):
        raise SystemExit("missing " + bg_path)
    elements = sorted(f[:-4] for f in os.listdir(d)
                      if f.endswith(".png") and f != "background.png"
                      and not f.endswith("_cut.png") and f != "composite.png")
    if not elements:
        raise SystemExit("no element layers found in " + d)

    layout_path = os.path.join(d, "shot_layout.json")
    if os.path.exists(layout_path):
        layout = json.load(open(layout_path, encoding="utf-8"))
    else:
        layout = default_layout(elements, (1664, 928))
        json.dump(layout, open(layout_path, "w", encoding="utf-8"), indent=2)
        print("created default shot_layout.json — edit positions and rerun to adjust")
    canvas_w, canvas_h = layout.get("canvas", [1664, 928])

    mt, ckpt = pick_model(args.sam_ckpt)
    sam = sam_model_registry[mt](checkpoint=ckpt)
    sam.to("cuda" if torch.cuda.is_available() else "cpu")
    predictor = SamPredictor(sam)

    cutouts = {}
    for name in elements:
        img = np.array(Image.open(os.path.join(d, name + ".png")).convert("RGB"))
        predictor.set_image(img)
        m = extract_mask(img, predictor)
        cut = cutout(img, m)
        Image.fromarray(cut, "RGBA").save(os.path.join(d, name + "_cut.png"))
        Image.fromarray(overlay(img, m)).save(os.path.join(check_dir, name + "_mask.png"))
        cutouts[name] = cut
        print(f"{name}: mask px={int(m.sum())} cutout={cut.shape[1]}x{cut.shape[0]}")

    canvas = Image.open(bg_path).convert("RGB").resize((canvas_w, canvas_h), Image.LANCZOS)
    for entry in layout["layers"]:
        name = entry["name"]
        if name not in cutouts:
            print(f"skip {name}: no cutout")
            continue
        cut = cutouts[name]
        scale = entry["target_w"] / cut.shape[1]
        tw, th = max(1, int(cut.shape[1] * scale)), max(1, int(cut.shape[0] * scale))
        layer = Image.fromarray(cut, "RGBA").resize((tw, th), Image.LANCZOS)
        rot = entry.get("rotation_deg", 0)
        if rot:
            layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
        px = int(entry["x"] - layer.width / 2)
        py = int(entry["y"] - layer.height / 2)
        canvas.paste(layer, (px, py), layer)
        print(f"pasted {name} at ({entry['x']},{entry['y']}) w={tw} rot={rot}")

    out = os.path.join(d, "composite.png")
    canvas.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
