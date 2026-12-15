"""Person matte → white-on-black mask video (MODNet via onnxruntime; no torch).
Usage: python matte_video.py <in.mp4> <out_mask.mp4> <modnet.onnx> [max_frames] [fps]
Model: https://huggingface.co/Xenova/modnet/resolve/main/onnx/model.onnx
Colour the mask in Remotion with a gradient div over it using mix-blend-mode: multiply."""
import sys, av, numpy as np, onnxruntime as ort
from PIL import Image

src, dst, model = sys.argv[1], sys.argv[2], sys.argv[3]
max_frames = int(sys.argv[4]) if len(sys.argv) > 4 else 120
fps = int(sys.argv[5]) if len(sys.argv) > 5 else 24
sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
c = av.open(src); vs = c.streams.video[0]
out = av.open(dst, "w"); st = out.add_stream("libx264", rate=fps)
st.width, st.height, st.pix_fmt, st.options = 1280, 720, "yuv420p", {"crf": "16"}
prev = None; n = 0; step = float(vs.average_rate) / fps; nxt = 0
for i, f in enumerate(c.decode(video=0)):
    if i < nxt: continue
    nxt += step
    im = f.to_image().convert("RGB").resize((1280, 720))
    x = np.asarray(im.resize((896, 512)), np.float32) / 127.5 - 1
    a = sess.run(None, {"input": x.transpose(2, 0, 1)[None]})[0][0, 0]
    a = np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((1280, 720)), np.float32)
    a = a if prev is None else 0.6 * a + 0.4 * prev; prev = a          # temporal smoothing
    m = np.clip((a - 60) * 1.6, 0, 255).astype(np.uint8)
    for p in st.encode(av.VideoFrame.from_ndarray(np.dstack([m, m, m]), format="rgb24")): out.mux(p)
    n += 1
    if n >= max_frames: break
for p in st.encode(): out.mux(p)
out.close(); print("frames", n)
