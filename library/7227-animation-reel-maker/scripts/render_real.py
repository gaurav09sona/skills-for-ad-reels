"""Real-footage renderer: scenes with `clip` get graded stock footage + premium text; others fall back to procedural art.
python render_real.py <reel_dir>   (needs scenes.json with audio/voice timings; clips from fetch_stock.py or user files)"""
import json, math, pathlib, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import render_reel as RR
from render_reel import R, W, H, SK, eo, eio, cl

GRADE = {"night": "eq=contrast=1.12:saturation=0.78:brightness=-0.07,colorbalance=rs=-.04:bs=.07:rm=.03:bm=.02:rh=.05:bh=-.02",
         "warm": "eq=contrast=1.1:saturation=0.9:brightness=-0.04,colorbalance=rs=.06:bs=-.06:rm=.05:bm=-.04",
         "cool": "eq=contrast=1.12:saturation=0.75:brightness=-0.05,colorbalance=bs=.07:rs=-.04",
         "dawn": "eq=contrast=1.08:saturation=0.95:brightness=-0.02,colorbalance=rs=.07:bs=-.07"}
OW, OH = 1300, 2312

class RealR(R):
    def __init__(s, st, scenes):
        super().__init__(st, scenes)
        top = np.zeros((H, 1), np.float32); y = np.arange(H, dtype=np.float32)
        top[:, 0] = np.clip((620 - y) / 620, 0, 1) ** 1.6 * .62 + np.clip((y - (H - 1050)) / 1050, 0, 1) ** 1.5 * .78
        s.shade = top[..., None]

    def frame_real(s, sc, lt, gt, bg):
        img = bg
        sm = img.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR)
        img = ImageChops.screen(img, sm.point(lambda v: int(max(0, v - 90) * .55)))
        a = np.asarray(img).astype(np.float32); a = a * (1 - s.shade) * s.vig + s.grain[int(gt * 30) % 5]
        s.cv = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
        h = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.headline(sc, lt, h)
        fade = 1 - eio((lt - 2.6) / .7)
        if fade < 1: h.putalpha(h.getchannel("A").point(lambda v: int(v * fade)))
        s.cv.alpha_composite(h); c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.captions(sc, lt, c); s.cv.alpha_composite(c)
        fr = s.cv.convert("RGB"); d = ImageDraw.Draw(fr, "RGBA")
        d.rounded_rectangle([90, 96, 990, 101], 3, fill=(255, 255, 255, 40)); d.rounded_rectangle([90, 96, 90 + 900 * gt / s.total, 101], 3, fill=(255, 201, 60, 230))
        return fr

def clip_frames(sc, dur, fps):
    p = sc["clip"]; cd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
    k = min(2.2, max(1.0, dur / cd)); g = GRADE.get(sc["theme"], GRADE["night"])
    vf = f"setpts=PTS*{k:.3f},fps={fps},scale={OW}:{OH}:force_original_aspect_ratio=increase,crop={OW}:{OH},{g}"
    pr = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-stream_loop", "-1", "-i", p, "-t", f"{dur:.3f}", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = OW * OH * 3
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        yield Image.frombytes("RGB", (OW, OH), b)
    pr.wait()

def cam(im, sc, lt):
    z0, z1 = sc.get("cam", (1.0, 1.09)); z = z0 + (z1 - z0) * eio(lt / sc["duration"]); w, h = OW / z * (W / OW) * (OW / W), OH / z
    w = OW / z; h = w * H / W; cx = OW / 2 + (sc["id"] % 2 * 2 - 1) * 30 * eio(lt / sc["duration"]); cy = OH / 2
    return im.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.BILINEAR)

def seg(args):
    dr, i = args; dr = pathlib.Path(dr); st = json.loads((SK / "references/style.json").read_text(encoding="utf-8"))
    scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8")); r = RealR(st, scenes); fps = st["canvas"]["fps"]; tr = .6
    sc = scenes[i]; g = sum(x["duration"] for x in scenes[:i]); (dr / "seg").mkdir(exist_ok=True); out = dr / "seg" / f"seg{i}.mp4"
    def render(sc_, lt, gt, bgs):
        return r.frame_real(sc_, lt, gt, cam(bgs, sc_, lt)) if sc_.get("clip") else r.frame(sc_, lt, gt)
    def one_frame(sc_, lt, gt):
        if sc_.get("clip"):
            for im in clip_frames(sc_, max(lt + .2, .3), fps): last = im
            return render(sc_, lt, gt, last)
        return r.frame(sc_, lt, gt)
    if i > 0: pv = scenes[i - 1]; r.prev = one_frame(pv, pv["duration"] - .05, g - .05)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "16", str(out)], stdin=subprocess.PIPE)
    n = round(sc["duration"] * fps); f = 0
    src = clip_frames(sc, sc["duration"], fps) if sc.get("clip") else None
    while f < n:
        lt = f / fps
        if src is not None:
            try: bg = next(src)
            except StopIteration: src = clip_frames(sc, sc["duration"], fps); bg = next(src)
            img = r.frame_real(sc, lt, g + lt, cam(bg, sc, lt))
        else: img = r.frame(sc, lt, g + lt)
        ff.stdin.write(r.transition(img, sc, lt, tr).tobytes()); f += 1
    ff.stdin.close(); ff.wait(); return i

def main(dr):
    dr = pathlib.Path(dr); sc = json.loads((dr / "scenes.json").read_text(encoding="utf-8"))
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=6) as ex:
        for i in ex.map(seg, [(str(dr), i) for i in range(len(sc))]): print("segment", i, flush=True)
    (dr / "seg" / "list.txt").write_text("".join(f"file 'seg{i}.mp4'\n" for i in range(len(sc))))
    audio = dr / "audio" / ("mix.wav" if (dr / "audio/mix.wav").exists() else "voice.wav"); out = dr / "reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(dr / "seg/list.txt"), "-i", str(audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    print("->", out)

if __name__ == "__main__":
    main(sys.argv[1])
