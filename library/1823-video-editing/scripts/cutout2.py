import os
"""RGBA WebP cut-outs (MODNet) of a clip range, named by absolute source frame index.
python cutout2.py in.mp4 outdir t0 t1 step"""
import sys, os, av, numpy as np, onnxruntime as ort
from PIL import Image
src, od, t0, t1, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
os.makedirs(od, exist_ok=True)
sess = ort.InferenceSession(os.environ.get("MODNET_ONNX", "modnet.onnx"), providers=["CPUExecutionProvider"])
c = av.open(src); vs = c.streams.video[0]; fps = float(vs.average_rate)
prev = None; n = 0; first = None
for i, f in enumerate(c.decode(video=0)):
    t = i / fps
    if t < t0 - 1e-6: continue
    if t > t1: break
    if (i - int(round(t0 * fps))) % step: continue
    im = f.to_image().convert("RGB")
    x = np.asarray(im.resize((896, 512)), np.float32) / 127.5 - 1
    a = sess.run(None, {"input": x.transpose(2, 0, 1)[None]})[0][0, 0]
    a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize(im.size, Image.BILINEAR), np.float32)
    a = a if prev is None else 0.7 * a + 0.3 * prev; prev = a
    m = np.clip((a - 40) * 1.4, 0, 255).astype(np.uint8)
    Image.fromarray(np.dstack([np.asarray(im), m]), "RGBA").save(f"{od}/{i:04d}.webp", quality=88, method=4)
    first = i if first is None else first; n += 1
print(os.path.basename(od), "frames", n, "first", first, "fps", fps)
