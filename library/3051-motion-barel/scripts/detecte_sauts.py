# Origin: claude-motion-design, pops() function of skill/motion-design/scripts/render_template.py (remake_qa.py does not do this detection) (Copyright (c) 2026 Howseen AI, Raphaël Aubry), MIT license: see LICENSES/claude-motion-design-MIT.txt.
# Role: reads a rendered MP4, flags pops (difference between two frames > 3 times that of the neighbors and > 2.0) and one-frame flashes; local computation, writes no file, prints the result.
# Python dependencies: numpy (system ffmpeg). Change: video and frame rate passed on the command line instead of the hard-coded out/crave_video.mp4 and FPS = 60; body of the computation unchanged. Usage: python -I detecte_sauts.py render.mp4 --fps 30
# motion-barel change (10/10/2026): system ffmpeg instead of the imageio_ffmpeg module (one dependency less); computation unchanged.
"""Scan a rendered MP4 for single-frame pops (diff spikes 3x their neighbours) and one-frame flashes."""
import argparse, subprocess
import numpy as np
import shutil

FF = shutil.which("ffmpeg") or "ffmpeg"


def pops(path, FPS):
    # Streamed read: a single frame (180 x 180 bytes) and the two previous ones in memory, instead of the whole film as float32
    # (the old version needed about 750 MB per minute at 30 frames/s). Only the series of differences (one number per frame) are kept.
    proc = subprocess.Popen([FF, "-v", "quiet", "-i", str(path), "-vf", "scale=180:180,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    d, skip, prev, prev2 = [], [], None, None
    while True:
        buf = proc.stdout.read(180 * 180)
        if len(buf) < 180 * 180: break
        cur = np.frombuffer(buf, np.uint8).astype(np.int16)
        if prev is not None: d.append(float(np.abs(cur - prev).mean()))
        if prev2 is not None: skip.append(float(np.abs(cur - prev2).mean()))     # |frame n+1 - frame n-1| for n = index of prev
        prev2, prev = prev, cur
    if proc.wait() != 0 or not d: raise SystemExit("unreadable file or no frames: " + str(path))
    hits = []
    for i in range(1, len(d) - 1):
        nb = max(d[i - 1], d[i + 1], 0.3)
        if d[i] > 3 * nb and d[i] > 2.0: hits.append((i + 1, round((i + 1) / FPS, 3), round(float(d[i]), 2), round(float(nb), 2)))
    print("pops:", len(hits))
    for h in hits: print("  frame", h[0], "t", h[1], "diff", h[2], "neighbours", h[3])
    # one-frame flash: two big diffs side by side mask each other above; frame n differs from both
    # neighbours while n-1 and n+1 look alike
    flashes = []
    for n in range(1, len(d)):
        a, b = d[n - 1], d[n]
        sk = skip[n - 1]
        if min(a, b) > 2.0 and sk < 0.35 * min(a, b): flashes.append((n, round(n / FPS, 3), round(float(min(a, b)), 2), round(float(sk), 2)))
    print("one-frame flashes:", len(flashes))
    for f in flashes: print("  frame", f[0], "t", f[1], "diff", f[2], "n-1 vs n+1", f[3])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Detects pops and one-frame flashes in a rendered MP4.")
    ap.add_argument("video", help="path of the MP4 to analyze")
    ap.add_argument("--fps", type=float, required=True, help="render frame rate (used to convert frame numbers to seconds)")
    a = ap.parse_args()
    pops(a.video, a.fps)
