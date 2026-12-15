"""Remove Muse ease-in/ease-out stalls around clip seams and align minor framing drift.

usage: smooth_dance.py CLIPS_JSON OUT.mp4 --length 36 [--fps 30]
1. Aligns minor scale/offset drift (>2.5%) across seams using green-screen foreground bbox.
2. Blends 2 boundary frames and accelerates ONLY low-motion stalled frames near seams
   (never global-warps or ping-pongs the dance).
3. Pads final pose (if shorter) or trims (if longer) to exact --length at --fps.
"""
import argparse, json, os, subprocess, tempfile
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("clips")
ap.add_argument("out")
ap.add_argument("--length", type=float, required=True)
ap.add_argument("--fps", type=int, default=30)
a = ap.parse_args()

clip_paths = json.load(open(a.clips))


def read_clip(path):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    fs = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fs.append(f)
    cap.release()
    return fs, fps


def fg_bbox(bgr):
    s = cv2.resize(bgr, (180, 320))
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
    fg = ~((hsv[..., 0] > 35) & (hsv[..., 0] < 85) & (hsv[..., 1] > 90))
    ys, xs = np.where(fg)
    if len(ys) < 50:
        return None
    x0, x1 = np.percentile(xs, [5, 95])
    y0, y1 = np.percentile(ys, [3, 98])
    return float((x0 + x1) * 0.5 / 180.0), float(y1 / 320.0), float((y1 - y0) / 320.0)


def tiny(f):
    return cv2.resize(f, (90, 160)).astype(np.float32)


raw_clips = []
src_fps = 24.0
target_wh = None
for idx, p in enumerate(clip_paths):
    fs, r = read_clip(p)
    if idx == 0:
        src_fps = r
        target_wh = (fs[0].shape[1], fs[0].shape[0])
    else:
        fs = [cv2.resize(f, target_wh, interpolation=cv2.INTER_AREA) if (f.shape[1], f.shape[0]) != target_wh else f for f in fs]
    raw_clips.append(fs)

W0, H0 = target_wh
c0_s = [tiny(f) for f in raw_clips[0][:48]]
normal_step = float(np.median([np.abs(x - y).mean() for x, y in zip(c0_s, c0_s[1:])]))

aligned = [raw_clips[0]]
for i in range(1, len(raw_clips)):
    prev_last = aligned[i - 1][-1]
    cur = raw_clips[i]
    bp, bc = fg_bbox(prev_last), fg_bbox(cur[0])
    if bp and bc and bc[2] > 0.2:
        sc = bp[2] / bc[2]
        dx = (bp[0] - bc[0] * sc) * W0
        dy = (bp[1] - bc[1] * sc) * H0
        if abs(sc - 1.0) > 0.025 or abs(dx) > W0 * 0.015 or abs(dy) > H0 * 0.012:
            sc = float(np.clip(sc, 0.88, 1.12))
            dx = float(np.clip((bp[0] - bc[0] * sc) * W0, -W0 * 0.07, W0 * 0.07))
            dy = float(np.clip((bp[1] - bc[1] * sc) * H0, -H0 * 0.05, H0 * 0.05))
            M = np.array([[sc, 0.0, dx], [0.0, sc, dy]], dtype=np.float32)
            cur = [cv2.warpAffine(f, M, (W0, H0), flags=cv2.INTER_LINEAR,
                                  borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 255, 0)) for f in cur]
    d = float(np.abs(tiny(prev_last) - tiny(cur[0])).mean())
    flag = "  <-- visible jump" if d > normal_step * 1.5 else ""
    print(f"joint {os.path.basename(clip_paths[i-1])} -> {os.path.basename(clip_paths[i])}: {d:.2f} (normal step {normal_step:.2f}){flag}")
    aligned.append(cur)

frames, seams = [], []
for idx, clip in enumerate(aligned):
    if idx > 0:
        if len(frames) >= 2 and len(clip) >= 3:
            frames[-1] = cv2.addWeighted(frames[-1], 0.67, clip[0], 0.33, 0)
            tail = [cv2.addWeighted(frames[-1], 0.33, clip[1], 0.67, 0)] + clip[2:]
        else:
            tail = clip[1:]
        seams.append(len(frames))
        frames.extend(tail)
    else:
        frames.extend(clip)

small_g = [cv2.cvtColor(cv2.resize(f, (180, 320)), cv2.COLOR_BGR2GRAY).astype(np.float32) for f in frames]
motion = np.array([0.0] + [float(np.abs(small_g[i] - small_g[i - 1]).mean()) for i in range(1, len(small_g))])
smooth_m = np.convolve(motion, np.ones(9) / 9.0, "same")
vals = smooth_m[smooth_m > 0.08]
target_m = 0.85 * float(np.median(vals)) if len(vals) else 0.5

rate = np.ones(len(frames), dtype=np.float64)
for seam in seams:
    lo, hi = max(0, seam - 42), min(len(frames), seam + 52)
    rate[lo:hi] = np.clip(target_m / np.maximum(smooth_m[lo:hi], 0.10), 1.0, 5.5)
rate = np.convolve(rate, np.ones(11) / 11.0, "same")
rate[:24] = 1.0

picked, pos = [], 0.0
while pos <= len(frames) - 1:
    picked.append(int(round(pos)))
    pos += rate[min(int(pos), len(rate) - 1)]

tmp_raw = os.path.join(tempfile.mkdtemp(), "smooth_raw.mp4")
ff = subprocess.Popen([
    "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
    "-s", f"{W0}x{H0}", "-r", f"{src_fps:.3f}", "-i", "-",
    "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p", tmp_raw
], stdin=subprocess.PIPE)
for idx in picked:
    ff.stdin.write(frames[idx].tobytes())
ff.stdin.close()
ff.wait()

smooth_dur = len(picked) / src_fps
pad_sec = max(0.0, a.length - smooth_dur + 0.15)
subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-i", tmp_raw,
    "-vf", f"fps={a.fps},tpad=stop_mode=clone:stop_duration={pad_sec:.3f},trim=duration={a.length}",
    "-an", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out
], check=True)
os.remove(tmp_raw)
print(f"wrote {a.out}: {len(frames)} src frames ({len(frames)/src_fps:.2f}s) -> {len(picked)} smooth frames ({smooth_dur:.2f}s), output {a.length:.2f}s @ {a.fps}fps")
