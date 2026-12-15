"""Join chained clips into one natural-speed dancer video of an exact length, and report joint quality.

usage: join_clips.py CLIPS_JSON OUT.mp4 --length 40 [--fps 30] [--xfade 0.125]
Short chains hold the final pose; long chains are trimmed. No retiming of the dance.
"""
import argparse, json, subprocess
import cv2, numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("clips"); ap.add_argument("out")
ap.add_argument("--length", type=float, required=True); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--xfade", type=float, default=0.125)
a = ap.parse_args()
clips = json.load(open(a.clips))


def frame(p, last):
    c = cv2.VideoCapture(p); n = int(c.get(cv2.CAP_PROP_FRAME_COUNT)); c.set(cv2.CAP_PROP_POS_FRAMES, n - 1 if last else 0)
    ok, f = c.read(); return cv2.resize(f, (90, 160)).astype(np.float32)


c = cv2.VideoCapture(clips[0]); fs = []
for _ in range(48):
    ok, f = c.read()
    if not ok: break
    fs.append(cv2.resize(f, (90, 160)).astype(np.float32))
step = float(np.median([np.abs(x - y).mean() for x, y in zip(fs, fs[1:])]))
for x, y in zip(clips, clips[1:]):
    d = float(np.abs(frame(x, True) - frame(y, False)).mean())
    print(f"joint {x} -> {y}: {d:.1f} (normal frame step {step:.1f}){'  <-- visible jump' if d > step * 1.5 else ''}")

dur = lambda p: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                     capture_output=True, text=True).stdout)
durs = [dur(p) for p in clips]
chain, prev, off = [], "[0:v]", 0.0
for i in range(1, len(clips)):
    off += durs[i - 1] - a.xfade
    chain.append(f"{prev}[{i}:v]xfade=transition=fade:duration={a.xfade}:offset={off:.3f}[x{i}]"); prev = f"[x{i}]"
src = sum(durs) - a.xfade * (len(clips) - 1)
pad = max(0.0, a.length - src)
chain.append(f"{prev}fps={a.fps},tpad=stop_mode=clone:stop_duration={pad:.3f},trim=duration={a.length}[v]")
inputs = sum([["-i", p] for p in clips], [])
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chain), "-map", "[v]", "-an",
                "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", a.out], check=True)
print(f"wrote {a.out}: dance {src:.2f}s from {len(clips)} clips, held last pose {pad:.2f}s")
