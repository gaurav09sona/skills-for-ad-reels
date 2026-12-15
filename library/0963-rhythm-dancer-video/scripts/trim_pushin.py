"""Detect and trim trailing close-up push-ins / jump-cuts on green-screen dance clips.

Muse often adds a sudden waist-up zoom in the last 1-2s (e.g. around 8.8s) of a 10s clip.
If an intermediate chain clip ends in a half-body shot, the next clip's prompt ("Whole body
including feet always fully in frame") conflicts with the reference image and Muse refuses
with text only across all retries.

 Modes:
  - Intermediate clip (default): trims before feet approach the bottom edge (ymax >= 98.1%)
    or silhouette width/height jumps, guaranteeing full-body head-to-boots in clip_XX_last.jpg.
  - Final clip (--final): only trims true camera zoom (feet clipped at bottom edge AND
    foreground width > 1.30x baseline), preserving normal forward steps to the end.

usage: trim_pushin.py CLIP.mp4 [--final] [--min-keep 4.5]
"""
import argparse, os, subprocess
import cv2, numpy as np


def trim_trailing_pushin(mp4_path: str, is_final: bool = False, min_keep: float = 4.5) -> float:
    cap = cv2.VideoCapture(mp4_path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    info = []
    idx = 0
    while True:
        ok, f = cap.read()
        if not ok:
            break
        s = cv2.resize(f, (180, 320))
        hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
        fg = ~((hsv[..., 0] > 35) & (hsv[..., 0] < 85) & (hsv[..., 1] > 90))
        ys, xs = np.where(fg)
        if len(ys) > 40:
            y0, y1 = int(ys.min()), int(ys.max())
            w = float(np.percentile(xs, 90) - np.percentile(xs, 10))
            info.append((idx, y0, y1, y1 - y0, w))
        else:
            info.append((idx, 0, 0, 0, 0.0))
        idx += 1
    cap.release()

    total_dur = len(info) / fps
    if len(info) < int(fps * 4.0):
        return total_dur

    base_slice = [x for x in info[:int(fps * 3.0)] if x[3] > 20]
    if not base_slice:
        return total_dur
    base_h = float(np.median([x[3] for x in base_slice]))
    base_w = float(np.median([x[4] for x in base_slice]))

    def is_zoomed(item):
        _, y0, y1, h, w = item
        if is_final:
            return y1 >= 319 and base_w > 0 and w > base_w * 1.30
        return y1 >= 314 or (y0 <= 4 and y1 >= 308) or (base_w > 0 and w > base_w * 1.24) or (base_h > 0 and h > base_h * 1.09)

    cut_frame = None
    start_i = int(fps * 4.0)
    for pos in range(start_i, len(info)):
        if is_zoomed(info[pos]):
            ahead = info[pos:min(len(info), pos + 5)]
            if sum(1 for a in ahead if is_zoomed(a)) >= 3:
                cut_frame = max(int(fps * min_keep), pos - 3)
                break

    if cut_frame is not None and (len(info) - cut_frame) >= 3:
        cut_sec = round(cut_frame / fps, 3)
        print(f"  [trim_pushin] {os.path.basename(mp4_path)}: cropped trailing push-in at {cut_sec:.2f}s/{total_dur:.2f}s", flush=True)
        tmp = mp4_path + ".trim.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-ss", "0", "-t", str(cut_sec),
            "-i", mp4_path, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-an", tmp
        ], check=True)
        os.replace(tmp, mp4_path)
        return cut_sec
    return total_dur


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--final", action="store_true", help="Final clip in chain: only cut true width-expanded close-ups")
    ap.add_argument("--min-keep", type=float, default=4.5)
    args = ap.parse_args()
    kept = trim_trailing_pushin(args.video, is_final=args.final, min_keep=args.min_keep)
    print(f"{args.video}: {kept:.2f}s")
