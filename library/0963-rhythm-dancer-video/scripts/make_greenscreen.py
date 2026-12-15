"""Turn a character reference (定妆照) into a full-body pure-green-screen first frame.

usage: make_greenscreen.py REF_IMAGE OUT_PNG --look "white long hair, dragon horns, ..." [--ratio 9:16]
Costs one muse-image generation. Inspect the result before generating video.
"""
import argparse, os, subprocess, tempfile
import muse_client as m

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("out")
ap.add_argument("--look", required=True, help="English appearance description to lock identity")
ap.add_argument("--pose", default="elegant pose ready to dance, arms relaxed slightly open (not crossed)")
ap.add_argument("--ratio", default="9:16")
a = ap.parse_args()

# reference files are sometimes webp with a .png name; normalise to real PNG
tmp = os.path.join(tempfile.mkdtemp(), "ref.png")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.ref, tmp], check=True)
prompt = (f"Same anime character exactly as reference: {a.look}. Full body standing centered, whole figure from head "
          f"to feet visible with margin, {a.pose}. Background is a flat uniform pure chroma key green screen (#00FF00), "
          "no gradient, no floor, no shadow, no other objects. Clean anime illustration, even soft lighting.")
url = m.image_edit(prompt, tmp, a.ratio)
raw = a.out + ".download"
m.download(url, raw)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, a.out], check=True)
os.remove(raw)
print("wrote", a.out)
