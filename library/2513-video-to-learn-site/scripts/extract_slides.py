#!/usr/bin/env python3
"""Sample distinct frames (slides) from a video.

Usage:
    python3 extract_slides.py <video> [step_seconds=5]

Samples one frame every `step_seconds`, drops near-duplicate consecutive
frames via perceptual hash, renames kept frames with timestamps, and writes
slides_manifest.txt (idx<TAB>seconds<TAB>path).
"""
import subprocess, os, glob, shutil, sys
from PIL import Image
import imagehash

VIDEO = sys.argv[1] if len(sys.argv) > 1 else "input.mp4"
STEP = int(sys.argv[2]) if len(sys.argv) > 2 else 5
OUTDIR = "frames"
THRESH = 6  # perceptual-hash hamming distance; larger = more tolerant

if os.path.exists(OUTDIR):
    shutil.rmtree(OUTDIR)
os.makedirs(OUTDIR)

subprocess.run(
    ["ffmpeg", "-y", "-i", VIDEO, "-vf", f"fps=1/{STEP},scale=1280:-1",
     "-q:v", "3", f"{OUTDIR}/f_%04d.jpg"],
    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
)

frames = sorted(glob.glob(f"{OUTDIR}/f_*.jpg"))
print("sampled frames:", len(frames))

kept = []
last_hash = None
for i, fp in enumerate(frames):
    h = imagehash.phash(Image.open(fp))
    t = i * STEP
    if last_hash is None or (h - last_hash) > THRESH:
        kept.append((t, fp, h))
        last_hash = h
print("distinct slides kept:", len(kept))

os.makedirs("slides", exist_ok=True)
for f in glob.glob("slides/*.jpg"):
    os.remove(f)


def fmt(t):
    return f"{t // 60:02d}m{t % 60:02d}s"


with open("slides_manifest.txt", "w") as mf:
    for idx, (t, fp, h) in enumerate(kept):
        name = f"slides/slide_{idx:03d}_{fmt(t)}.jpg"
        shutil.copy(fp, name)
        mf.write(f"{idx}\t{t}\t{name}\n")
print("saved to slides/, manifest -> slides_manifest.txt")
