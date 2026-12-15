#!/usr/bin/env python3
"""
General-purpose multi-instance QR & mirror-reflection tracker for macOS videos.
- Hardware-accelerated sequential decode with -fps_mode passthrough (exact 1-to-1 VFR sync)
- Highlight-restoring CLAHE for HDR videos + multi-template SIFT (normal + reverse-matched mirror)
- Automatic reflection discovery & clustering in main-relative (alpha, beta) space,
  plus optional --slot-priors JSON for known room geometries
- Bidirectional pyramidal LK optical-flow bridging across hair/hand/edge occlusions
- Automatic pruning of inactive slots (never blurs clean background areas)
- Visual verification overlay sheet including evenly spaced frames + worst occlusion bridge midpoints
"""
import argparse
import json
import os
import subprocess
import sys
import time
import cv2
import numpy as np
from scipy.signal import savgol_filter

QUAD_TPL = np.float32([[60, 140], [460, 140], [460, 540], [60, 540]])


def to_gray(img_bgr, is_hdr=False):
    g = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    if is_hdr:
        lut = (np.power(np.arange(256, dtype=np.float32) / 255.0, 1.8) * 255.0).clip(0, 255).astype(np.uint8)
        g = cv2.LUT(g, lut)
    return cv2.createCLAHE(clipLimit=3.5, tileGridSize=(8, 8)).apply(g)


def quad_basis(q):
    C = q.mean(axis=0)
    u = 0.5 * ((q[1] - q[0]) + (q[2] - q[3]))
    v = 0.5 * ((q[3] - q[0]) + (q[2] - q[1]))
    return C, u, v


def world_to_rel(pts, q_main):
    C, u, v = quad_basis(q_main)
    M = np.stack([u, v], axis=1)
    if abs(np.linalg.det(M)) < 1e-3:
        return np.zeros_like(pts)
    return (pts - C) @ np.linalg.inv(M).T


def rel_to_world(rel_pts, q_main):
    C, u, v = quad_basis(q_main)
    return C + rel_pts @ np.stack([u, v], axis=1).T


def order_quad_screen(q):
    pts = q.reshape(4, 2)
    s = pts.sum(axis=1)
    d = pts[:, 0] - pts[:, 1]
    return np.float32([pts[np.argmin(s)], pts[np.argmax(d)], pts[np.argmax(s)], pts[np.argmin(d)]])


def is_valid_main_quad(q, max_tilt_deg=40.0):
    if not cv2.isContourConvex(q.astype(np.float32)):
        return False
    u = q[1] - q[0]
    v = q[3] - q[0]
    if u[0] * v[1] - u[1] * v[0] <= 0:
        return False
    sides = [np.linalg.norm(q[(i + 1) % 4] - q[i]) for i in range(4)]
    if min(sides) < 55 or max(sides) > 550 or max(sides) / min(sides) > 1.65:
        return False
    if abs(np.degrees(np.arctan2(u[1], u[0]))) > max_tilt_deg:
        return False
    return True


def is_valid_refl_quad(q):
    if not cv2.isContourConvex(q.astype(np.float32)):
        return False
    sides = [np.linalg.norm(q[(i + 1) % 4] - q[i]) for i in range(4)]
    if min(sides) < 35 or max(sides) > 450 or max(sides) / min(sides) > 3.2:
        return False
    area = cv2.contourArea(q.astype(np.float32))
    return 2000 <= area <= 180000


def probe_video(path):
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,nb_frames,avg_frame_rate,color_transfer,color_primaries",
        "-of", "json", path,
    ]
    info = json.loads(subprocess.check_output(cmd).decode())["streams"][0]
    w, h = int(info["width"]), int(info["height"])
    nb = int(info.get("nb_frames", 0) or 0)
    num, den = map(int, info["avg_frame_rate"].split("/"))
    fps = num / max(1, den)
    is_hdr = info.get("color_transfer", "") in ("arib-std-b67", "smpte2084")
    is_p3 = (not is_hdr) and (info.get("color_primaries", "") == "smpte432")
    return w, h, nb, fps, is_hdr, is_p3


def apply_affine(pts, M):
    ones = np.ones((pts.shape[0], 1), dtype=np.float32)
    return (np.hstack([pts, ones]) @ M.T).astype(np.float32)


def invert_affine(M):
    A = M[:, :2]
    b = M[:, 2]
    Ainv = np.linalg.inv(A)
    return np.hstack([Ainv, (-Ainv @ b).reshape(2, 1)]).astype(np.float32)


def cluster_reflections(raw_hits, dist_thresh=0.45, min_hits=3):
    """
    Cluster raw reflection hits [(frame_idx, rel_quad_4x2), ...] in (alpha, beta) center space
    so arbitrary mirror/ceiling geometries are discovered automatically without hardcoded coordinates.
    """
    clusters = []  # list of {"center": np.array(2), "items": [(t, rel_q)]}
    for t_k, rq in raw_hits:
        c = rq.mean(axis=0)
        # Ignore hits sitting directly on top of main (0,0)
        if np.hypot(c[0], c[1]) < 0.65:
            continue
        best_cl = None
        best_d = dist_thresh
        for cl in clusters:
            d = float(np.linalg.norm(c - cl["center"]))
            if d < best_d:
                best_d = d
                best_cl = cl
        if best_cl is not None:
            best_cl["items"].append((t_k, rq))
            n = len(best_cl["items"])
            best_cl["center"] = best_cl["center"] * ((n - 1) / n) + c * (1.0 / n)
        else:
            clusters.append({"center": c.copy(), "items": [(t_k, rq)]})
    # Keep clusters with >= min_hits, sorted left-to-right by alpha
    valid = [cl for cl in clusters if len(cl["items"]) >= min_hits]
    valid.sort(key=lambda cl: (round(cl["center"][1], 1), cl["center"][0]))
    return valid


def main():
    ap = argparse.ArgumentParser(description="Multi-QR + reflection tracker with optical-flow occlusion bridging.")
    ap.add_argument("--video", required=True)
    ap.add_argument("--template", action="append", required=True, help="Canonical 520x680 QR template PNG (repeatable)")
    ap.add_argument("--out-json", required=True)
    ap.add_argument("--debug-sheet", default="", help="Optional path to save visual verification sheet")
    ap.add_argument("--roi-top-ratio", type=float, default=1.0, help="Track only top fraction of frame (e.g. 0.55 for speed)")
    ap.add_argument("--detect-reflections", action="store_true", help="Discover and track mirrored/ceiling QR reflections")
    ap.add_argument("--max-reflections", type=int, default=4, help="Max reflections per keyframe")
    ap.add_argument("--slot-priors", default="", help="Optional JSON file of {name: {center:[a,b], quad:[[a,b]*4], require_sibling:name}}")
    ap.add_argument("--key-stride", type=int, default=0, help="SIFT keyframe stride (0 = auto: 4 at 60fps, 2 at 30fps)")
    args = ap.parse_args()

    t0 = time.time()
    orig_w, orig_h, nb_frames, fps, is_hdr, is_p3 = probe_video(args.video)
    W_TRK = 1080
    H_FULL_1080 = int(round(orig_h * (W_TRK / float(orig_w))))
    H_TRK = max(64, int(round(H_FULL_1080 * args.roi_top_ratio)) // 2 * 2)
    W_OF, H_OF = W_TRK // 2, H_TRK // 2
    print(f"[track_qr] {os.path.basename(args.video)}: {orig_w}x{orig_h} nb={nb_frames} fps={fps:.3f} HDR={is_hdr} P3={is_p3} track_roi={W_TRK}x{H_TRK}")

    sift = cv2.SIFT_create(nfeatures=4500, contrastThreshold=0.012)
    bf = cv2.BFMatcher(cv2.NORM_L2)

    main_tpls = []
    flip_tpls = []
    for idx_t, tpath in enumerate(args.template):
        im_t = cv2.imread(tpath)
        if im_t is None:
            sys.exit(f"Failed to read template: {tpath}")
        g_t = to_gray(im_t, is_hdr=(is_hdr and idx_t > 0))
        kp_n, des_n = sift.detectAndCompute(g_t, None)
        main_tpls.append((kp_n, des_n, QUAD_TPL))
        if args.detect_reflections:
            kp_f, des_f = sift.detectAndCompute(cv2.flip(g_t, 1), None)
            flip_tpls.append((kp_f, des_f, QUAD_TPL))
            if idx_t == 0:
                # Foreshortened vertical flip for ceiling/table reflections
                g_c = cv2.resize(cv2.flip(g_t, 0), (520, 374), interpolation=cv2.INTER_AREA)
                q_c = QUAD_TPL.copy()
                q_c[:, 1] *= (374.0 / 680.0)
                kp_c, des_c = sift.detectAndCompute(g_c, None)
                flip_tpls.append((kp_c, des_c, q_c))

    slot_priors = {}
    if args.slot_priors and os.path.exists(args.slot_priors):
        slot_priors = json.load(open(args.slot_priors))

    vf = f"crop=iw:ih*{args.roi_top_ratio:.4f}:0:0,scale={W_TRK}:{H_TRK}" if args.roi_top_ratio < 0.999 else f"scale={W_TRK}:{H_TRK}"
    cmd = [
        "ffmpeg", "-v", "error", "-hwaccel", "videotoolbox",
        "-i", args.video, "-vf", vf,
        "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "bgr24", "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=W_TRK * H_TRK * 3 * 4)
    frame_bytes = W_TRK * H_TRK * 3

    key_stride = args.key_stride if args.key_stride > 0 else (4 if fps > 45 else 2)
    refl_stride = key_stride * 2

    prev_of_gray = None
    motions = []
    main_anchors = {}
    raw_refl_hits = []  # (frame_idx, world_quad_4x2)

    last_pred_main = None
    frames_since_main = 999

    def match_main_roi(gray_full, roi_box, pred_c=None, max_dist=140.0):
        x0, y0, x1, y1 = [int(v) for v in roi_box]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(W_TRK, x1), min(H_TRK, y1)
        if x1 - x0 < 60 or y1 - y0 < 50:
            return None
        crop = gray_full[y0:y1, x0:x1]
        kp, des = sift.detectAndCompute(crop, None)
        if des is None or len(kp) < 10:
            return None
        best = None
        for kt, dt, qt in main_tpls:
            matches = bf.knnMatch(des, dt, k=2)
            good = [m[0] for m in matches if len(m) == 2 and m[0].distance < 0.80 * m[1].distance]
            if len(good) < 10:
                continue
            src = np.float32([kt[m.trainIdx].pt for m in good]).reshape(-1, 1, 2)
            dst = np.float32([[kp[m.queryIdx].pt[0] + x0, kp[m.queryIdx].pt[1] + y0] for m in good]).reshape(-1, 1, 2)
            H, mask = cv2.findHomography(src, dst, cv2.USAC_MAGSAC, 4.5)
            if H is None or mask is None:
                continue
            inl = int(mask.sum())
            if inl < (12 if pred_c is not None else 16):
                continue
            proj = cv2.perspectiveTransform(qt.reshape(-1, 1, 2), H).reshape(4, 2)
            if not is_valid_main_quad(proj):
                continue
            if pred_c is not None and np.linalg.norm(proj.mean(axis=0) - pred_c) > max_dist:
                continue
            if best is None or inl > best[0]:
                best = (inl, proj.astype(np.float32))
        return best

    def match_reflections_full(gray_full):
        kp, des = sift.detectAndCompute(gray_full, None)
        if des is None or len(kp) < 12:
            return []
        found = []
        for kt, dt, qt in flip_tpls:
            matches = bf.knnMatch(des, dt, k=2)
            good = [m[0] for m in matches if len(m) == 2 and m[0].distance < 0.78 * m[1].distance]
            active = np.ones(len(good), dtype=bool)
            for _ in range(args.max_reflections):
                idx = np.where(active)[0]
                if len(idx) < 10:
                    break
                src = np.float32([kt[good[i].trainIdx].pt for i in idx]).reshape(-1, 1, 2)
                dst = np.float32([kp[good[i].queryIdx].pt for i in idx]).reshape(-1, 1, 2)
                H, mask = cv2.findHomography(src, dst, cv2.USAC_MAGSAC, 4.5)
                if H is None or mask is None:
                    break
                inl = int(mask.sum())
                if inl < 11:
                    break
                for ki, mi in enumerate(idx):
                    if mask[ki]:
                        active[mi] = False
                proj = cv2.perspectiveTransform(qt.reshape(-1, 1, 2), H).reshape(4, 2)
                if is_valid_refl_quad(proj):
                    q_ord = order_quad_screen(proj)
                    # Deduplicate against already found reflections on this frame
                    c_new = q_ord.mean(axis=0)
                    if all(np.linalg.norm(c_new - q_old.mean(axis=0)) > 45.0 for _, q_old in found):
                        found.append((inl, q_ord))
                for mi in np.where(active)[0]:
                    px, py = kp[good[mi].queryIdx].pt
                    tp = np.float32([[kt[good[mi].trainIdx].pt]]).reshape(1, 1, 2)
                    pp = cv2.perspectiveTransform(tp, H).reshape(2)
                    if np.linalg.norm(pp - np.array([px, py])) < 20.0:
                        active[mi] = False
        return found

    f_idx = 0
    while True:
        raw = proc.stdout.read(frame_bytes)
        if len(raw) < frame_bytes:
            break
        frame = np.frombuffer(raw, dtype=np.uint8).reshape((H_TRK, W_TRK, 3))

        # 1. Optical flow at half res
        of_gray = cv2.cvtColor(cv2.resize(frame, (W_OF, H_OF), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        M_cur = np.float32([[1, 0, 0], [0, 1, 0]])
        if prev_of_gray is not None:
            pts0 = cv2.goodFeaturesToTrack(prev_of_gray, maxCorners=220, qualityLevel=0.015, minDistance=10)
            if pts0 is not None and len(pts0) >= 8:
                pts1, st1, _ = cv2.calcOpticalFlowPyrLK(prev_of_gray, of_gray, pts0, None, winSize=(21, 21), maxLevel=3)
                pts0_b, st2, _ = cv2.calcOpticalFlowPyrLK(of_gray, prev_of_gray, pts1, None, winSize=(21, 21), maxLevel=3)
                fb = np.linalg.norm(pts0 - pts0_b, axis=2).reshape(-1)
                good = (st1.reshape(-1) == 1) & (st2.reshape(-1) == 1) & (fb < 1.2)
                if good.sum() >= 6:
                    M_est, inl = cv2.estimateAffinePartial2D(
                        pts0[good].reshape(-1, 2) * 2.0,
                        pts1[good].reshape(-1, 2) * 2.0,
                        method=cv2.RANSAC, ransacReprojThreshold=2.5,
                    )
                    if M_est is not None and inl is not None and inl.sum() >= 5:
                        sc = np.hypot(M_est[0, 0], M_est[0, 1])
                        sh = np.hypot(M_est[0, 2], M_est[1, 2])
                        if 0.95 <= sc <= 1.05 and sh < 80.0:
                            M_cur = M_est.astype(np.float32)
        motions.append(M_cur)
        prev_of_gray = of_gray
        if last_pred_main is not None:
            last_pred_main = apply_affine(last_pred_main, M_cur)
            frames_since_main += 1

        # 2. Keyframe SIFT anchoring
        need_main = (f_idx % key_stride == 0) or (last_pred_main is None) or (frames_since_main > key_stride * 2 and f_idx % 2 == 0)
        need_refl = args.detect_reflections and (f_idx % refl_stride == 0) and (last_pred_main is not None)

        if need_main or need_refl:
            gray_full = to_gray(frame, is_hdr=is_hdr)
            if need_main:
                det = None
                if last_pred_main is not None and frames_since_main <= 45:
                    roi = (
                        last_pred_main[:, 0].min() - 160, last_pred_main[:, 1].min() - 160,
                        last_pred_main[:, 0].max() + 160, last_pred_main[:, 1].max() + 160,
                    )
                    det = match_main_roi(gray_full, roi, pred_c=last_pred_main.mean(axis=0))
                if det is None and (last_pred_main is None or f_idx % (key_stride * 4) == 0):
                    det = match_main_roi(gray_full, (0, 0, W_TRK, H_TRK))
                if det is not None:
                    main_anchors[f_idx] = det
                    last_pred_main = det[1].copy()
                    frames_since_main = 0
            if need_refl:
                for inl, rq in match_reflections_full(gray_full):
                    raw_refl_hits.append((f_idx, rq))

        f_idx += 1
        if f_idx % 1000 == 0:
            print(f"  scanned {f_idx}/{nb_frames} ({time.time()-t0:.1f}s) main_anchors={len(main_anchors)} refl_hits={len(raw_refl_hits)}", flush=True)

    proc.wait()
    N = f_idx
    anchor_keys = sorted(main_anchors.keys())
    if len(anchor_keys) < 2:
        sys.exit(f"Too few main QR anchors found ({len(anchor_keys)}). Check template corners or lighting.")

    # Clean outlier main anchors
    centers = np.array([main_anchors[k][1].mean(axis=0) for k in anchor_keys])
    scales = np.array([np.linalg.norm(main_anchors[k][1][1] - main_anchors[k][1][0]) for k in anchor_keys])
    med_scale = np.median(scales)
    clean_keys = []
    for i, k in enumerate(anchor_keys):
        inl, q = main_anchors[k]
        if not (0.55 * med_scale <= scales[i] <= 1.55 * med_scale):
            continue
        lo, hi = max(0, i - 3), min(len(anchor_keys), i + 4)
        local_med = np.median(centers[lo:hi], axis=0)
        dt_nbr = min([abs(anchor_keys[j] - k) for j in range(lo, hi) if j != i] + [100])
        if np.linalg.norm(centers[i] - local_med) > max(65.0, dt_nbr * 3.5) and inl < 30:
            continue
        clean_keys.append(k)

    # Bidirectional optical-flow bridging for main
    Q_main = np.zeros((N, 4, 2), dtype=np.float32)
    k0 = clean_keys[0]
    Q_main[k0] = main_anchors[k0][1]
    cur = Q_main[k0].copy()
    for t in range(k0 - 1, -1, -1):
        cur = apply_affine(cur, invert_affine(motions[t + 1]))
        Q_main[t] = cur

    gap_info = []
    for ia in range(len(clean_keys) - 1):
        ta, tb = clean_keys[ia], clean_keys[ia + 1]
        qa, qb = main_anchors[ta][1], main_anchors[tb][1]
        Q_main[ta], Q_main[tb] = qa, qb
        gap = tb - ta
        if gap == 1:
            continue
        fwd = np.zeros((gap + 1, 4, 2), dtype=np.float32)
        bwd = np.zeros((gap + 1, 4, 2), dtype=np.float32)
        fwd[0], bwd[gap] = qa, qb
        for s in range(1, gap + 1):
            fwd[s] = apply_affine(fwd[s - 1], motions[ta + s])
        for s in range(gap - 1, -1, -1):
            bwd[s] = apply_affine(bwd[s + 1], invert_affine(motions[ta + s + 1]))
        err = float(np.linalg.norm(fwd[gap].mean(axis=0) - qb.mean(axis=0)))
        if gap >= int(fps * 1.2) or err > 25.0:
            gap_info.append((ta, tb, round(gap / fps, 2), round(err, 1)))
        for s in range(1, gap):
            ws = 0.5 - 0.5 * np.cos(np.pi * (s / float(gap)))
            Q_main[ta + s] = (1.0 - ws) * fwd[s] + ws * bwd[s]

    klast = clean_keys[-1]
    cur = Q_main[klast].copy()
    for t in range(klast + 1, N):
        cur = apply_affine(cur, motions[t])
        Q_main[t] = cur

    win_m = 9 if fps > 45 else 5
    if N >= win_m:
        for c in range(4):
            for d in range(2):
                Q_main[:, c, d] = savgol_filter(Q_main[:, c, d], window_length=win_m, polyorder=2)

    Q_slots = {"main": Q_main}

    # Auto-cluster reflections in main-relative (alpha, beta) space!
    if args.detect_reflections and raw_refl_hits:
        rel_hits = [(t_k, world_to_rel(q_r, Q_main[t_k])) for t_k, q_r in raw_refl_hits]
        clusters = cluster_reflections(rel_hits, dist_thresh=0.45, min_hits=3)
        print(f"  Discovered {len(clusters)} active reflection slot(s) automatically:")
        for ci, cl in enumerate(clusters):
            sname = f"refl_{ci + 1}"
            # If user passed slot_priors, adopt matching semantic name
            for pname, pcfg in slot_priors.items():
                pc = np.array(pcfg["center"], dtype=np.float32)
                if np.linalg.norm(cl["center"] - pc) < 0.45:
                    sname = pname
                    break
            ts = np.array([it[0] for it in cl["items"]])
            qs = np.array([it[1] for it in cl["items"]], dtype=np.float32)
            med_q = np.median(qs, axis=0)
            keep = np.linalg.norm(qs - med_q, axis=2).mean(axis=1) < 0.35
            if keep.sum() < 2:
                continue
            ts, qs = ts[keep], qs[keep]
            rel_traj = np.zeros((N, 4, 2), dtype=np.float32)
            t_all = np.arange(N, dtype=np.float32)
            for c in range(4):
                for d in range(2):
                    rel_traj[:, c, d] = np.interp(t_all, ts, qs[:, c, d])
            win_r = 31 if fps > 45 else 15
            if N >= win_r:
                for c in range(4):
                    for d in range(2):
                        rel_traj[:, c, d] = savgol_filter(rel_traj[:, c, d], window_length=win_r, polyorder=2)
            Q_s = np.zeros((N, 4, 2), dtype=np.float32)
            for t in range(N):
                Q_s[t] = rel_to_world(rel_traj[t], Q_main[t])
            Q_slots[sname] = Q_s
            print(f"    - {sname}: {len(ts)} anchors, center=({cl['center'][0]:.2f}, {cl['center'][1]:.2f})")

        # Optional sibling prior slots (e.g. narrow intermediate mirror panel present only when outer panel is detected)
        for pname, pcfg in slot_priors.items():
            if pname in Q_slots:
                continue
            sib = pcfg.get("require_sibling")
            if sib and sib in Q_slots and "quad" in pcfg:
                rel_q = np.float32(pcfg["quad"])
                Q_s = np.zeros((N, 4, 2), dtype=np.float32)
                for t in range(N):
                    Q_s[t] = rel_to_world(rel_q, Q_main[t])
                Q_slots[pname] = Q_s
                print(f"    - {pname}: enabled via active sibling '{sib}'")

    # Save normalized JSON
    data = {
        "video": os.path.abspath(args.video),
        "width": orig_w,
        "height": orig_h,
        "fps": fps,
        "is_hdr": is_hdr,
        "is_p3": is_p3,
        "frame_count": N,
        "slots": {},
    }
    for sname, arr in Q_slots.items():
        norm = np.empty_like(arr)
        norm[:, :, 0] = arr[:, :, 0] / float(W_TRK)
        norm[:, :, 1] = arr[:, :, 1] / float(H_FULL_1080)
        slot_list = []
        vis = 0
        for t in range(N):
            xs, ys = norm[t, :, 0], norm[t, :, 1]
            if xs.max() < -0.08 or xs.min() > 1.08 or ys.max() < -0.08 or ys.min() > 1.08:
                slot_list.append(None)
            else:
                vis += 1
                slot_list.append([round(float(v), 5) for v in norm[t].reshape(8)])
        data["slots"][sname] = slot_list
        print(f"  Slot {sname:10s}: visible on {vis}/{N} frames ({100*vis/max(1,N):.1f}%)")

    os.makedirs(os.path.dirname(os.path.abspath(args.out_json)), exist_ok=True)
    with open(args.out_json, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print(f"[track_qr] Saved {args.out_json} in {time.time()-t0:.1f}s")

    # Optional visual verification sheet
    if args.debug_sheet:
        sample_ts = [int(N * p) for p in [0.06, 0.20, 0.35, 0.50, 0.65, 0.80, 0.94]]
        for ta, tb, sec, err in sorted(gap_info, key=lambda x: -x[2])[:3]:
            sample_ts.append((ta + tb) // 2)
        sample_ts = sorted(set(min(max(0, t), N - 1) for t in sample_ts))
        palette = [(0, 255, 0), (0, 165, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255), (120, 255, 180)]
        slot_names = list(Q_slots.keys())
        tiles = []
        for f_i in sample_ts:
            t_sec = f_i / fps
            tmp = f"/tmp/trk_v_{os.getpid()}_{f_i}.jpg"
            subprocess.run(
                ["ffmpeg", "-y", "-ss", f"{t_sec:.3f}", "-i", args.video, "-frames:v", "1", "-vf", vf, "-q:v", "2", tmp],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            if not os.path.exists(tmp):
                continue
            im = cv2.imread(tmp)
            os.remove(tmp)
            for si, sname in enumerate(slot_names):
                q = Q_slots[sname][f_i]
                if q[:, 0].max() < -40 or q[:, 0].min() > W_TRK + 40 or q[:, 1].max() < -40 or q[:, 1].min() > H_TRK + 40:
                    continue
                pts = q.astype(np.int32).reshape(-1, 1, 2)
                col = palette[si % len(palette)]
                cv2.polylines(im, [pts], True, col, 3)
                lbl_pt = tuple(np.clip(pts[0][0], [5, 25], [W_TRK - 120, H_TRK - 10]))
                cv2.putText(im, sname, lbl_pt, cv2.FONT_HERSHEY_SIMPLEX, 0.7, col, 2)
            tag = f"f={f_i} ({t_sec:.1f}s)" + (" [ANCHOR]" if f_i in main_anchors else " [BRIDGE]")
            cv2.putText(im, tag, (15, H_TRK - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 255), 2)
            tiles.append(cv2.resize(im, (540, int(round(540 * H_TRK / float(W_TRK))))))
        if tiles:
            th, tw = tiles[0].shape[:2]
            cols = 2
            rows = (len(tiles) + 1) // 2
            sheet = np.zeros((rows * th, cols * tw, 3), dtype=np.uint8)
            for idx, tile in enumerate(tiles):
                r, c = idx // cols, idx % cols
                sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = tile
            os.makedirs(os.path.dirname(os.path.abspath(args.debug_sheet)), exist_ok=True)
            cv2.imwrite(args.debug_sheet, sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
            print(f"[track_qr] Verification sheet -> {args.debug_sheet}")


if __name__ == "__main__":
    main()
