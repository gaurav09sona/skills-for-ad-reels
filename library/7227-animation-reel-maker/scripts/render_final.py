"""FINAL cinematic pass on render_anim scenes: vivid colour grade, mandala + marigold petals, moving light leaks, living camera (push, drift, handheld, beat-pulses on gold words).
python render_final.py <reel_dir> [--test]  -> <reel_dir>/reel_final.mp4"""
import json, math, pathlib, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_real as RL
import render_anim as RA
from render_anim import W, H, SK, F32, glow, eo, eio, XX, YY, blur

GAIN = {"diya": (1.05, .98, .92), "together": (1.05, .95, 1.05), "care": (1.08, .98, .92), "soul": (1.02, .9, 1.22), "stars": (.88, 1.05, 1.28), "lamps": (1.08, .97, .86)}

def mandala(a, cx, cy, lt, k):
    S = 1100; ss = 2; im = Image.new("L", (S * ss, S * ss), 0); d = ImageDraw.Draw(im); c = S * ss / 2
    for li, (r0, r1, n, w, sp) in enumerate(((60, 190, 8, .30, .16), (150, 300, 12, .24, -.12), (260, 420, 16, .2, .09), (380, 540, 24, .14, -.07))):
        rot = lt * sp
        for i in range(n):
            ang = rot + i * 2 * math.pi / n; ca, sa = math.cos(ang), math.sin(ang); pa, pb = -sa, ca
            tip = (c + r1 * ss * ca, c + r1 * ss * sa); base = (c + r0 * ss * ca, c + r0 * ss * sa); mid = (r0 + (r1 - r0) * .45) * ss; ww = (r1 - r0) * w * ss
            pts = [base, (c + mid * ca + ww * pa, c + mid * sa + ww * pb), tip, (c + mid * ca - ww * pa, c + mid * sa - ww * pb)]
            d.polygon(pts, outline=255, width=3 * ss)
            d.line([base, tip], fill=150, width=ss * 2)
    for rr, dots in ((580, 72), (600, 0)):
        if dots:
            for i in range(dots):
                ang = lt * .05 + i * 2 * math.pi / dots; x, y = c + rr * ss * math.cos(ang), c + rr * ss * math.sin(ang); d.ellipse([x - 4 * ss, y - 4 * ss, x + 4 * ss, y + 4 * ss], fill=255)
        else: d.ellipse([c - rr * ss, c - rr * ss, c + rr * ss, c + rr * ss], outline=200, width=2 * ss)
    m = np.asarray(im.resize((S, S), Image.LANCZOS), F32) / 255
    mm = np.asarray(im.resize((S, S), Image.LANCZOS).filter(ImageFilter.GaussianBlur(7)), F32) / 255
    x0, y0 = int(cx - S / 2), int(cy - S / 2); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + S), min(H, y0 + S)
    lay = (m * .55 + mm * 1.1)[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] * np.array((255, 205, 110), F32) * k
    a[Y0:Y1, X0:X1] += lay

def petals(a, lt, n, seed, cols, k=1.0, area=(0, 0, W, H), size=(10, 22), fall=.08):
    rnd = random.Random(seed); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(n):
        ph = rnd.random(); sp = rnd.uniform(.6, 1.3) * fall; sz = rnd.uniform(*size); bx = rnd.uniform(area[0], area[2]); sw = rnd.uniform(40, 120); rs = rnd.uniform(.8, 2.2); col = rnd.choice(cols)
        u = (lt * sp + ph) % 1; y = area[1] + u * (area[3] - area[1]); x = bx + sw * math.sin(lt * rs * .6 + i) ; rot = lt * rs + i
        fade = math.sin(u * math.pi) ** .6 * k; sq = abs(math.cos(lt * rs + i * 1.7)) * .75 + .25
        pts = [(x + sz * math.cos(t) * math.cos(rot) - sz * sq * .55 * math.sin(t) * math.sin(rot), y + sz * math.cos(t) * math.sin(rot) + sz * sq * .55 * math.sin(t) * math.cos(rot)) for t in np.linspace(0, 2 * math.pi, 14)]
        d.polygon(pts, fill=col + (int(235 * fade),))
    lay = lay.filter(ImageFilter.GaussianBlur(.7)); la = np.asarray(lay, F32); al_ = la[..., 3:4] / 255
    a[:] = a * (1 - al_) + la[..., :3] * al_ * 1.0

def grade(a, sc):
    a = 255 * (1 - np.exp(-np.maximum(a, 0) / 255 * 1.7))
    g = np.array(GAIN[sc["visual"]], F32); a = a * g
    lum = (a[..., 0] * .3 + a[..., 1] * .59 + a[..., 2] * .11)[..., None]
    a = lum + (a - lum) * 1.28                                         # saturation
    n = np.clip(a / 255, 0, 1); n = n * n * (3 - 2 * n) * .55 + n * .45  # S-curve contrast
    a = n * 255
    sh = np.clip(1 - lum / 140, 0, 1)
    a += sh * np.array((-6, 4, 16), F32)                                 # teal shadows
    return a

def camera(img, sc, lt, gt):
    dur = sc["duration"]; p = lt / dur
    pulse = 0.0
    gold = set(RA.__dict__.get("_g", ())) or set(sc.get("gold", []))
    import re
    for w in sc["words"]:
        if re.sub(r"[^\wऀ-ॿ]", "", w["w"]) in {re.sub(r"[^\wऀ-ॿ]", "", x) for x in gold}:
            t = lt - w["s"]
            if 0 <= t < .6: pulse = max(pulse, math.exp(-t * 6))
    z = 1.04 + (.08 if sc["id"] % 2 == 0 else .05) * eio(p) + (.02 if sc["id"] % 2 == 0 else -.0) * 0 + .022 * pulse
    if sc["id"] % 2 == 1: z = 1.13 - .07 * eio(p) + .022 * pulse                           # alternate push-in / pull-back
    px = 26 * math.sin(lt * .55 + sc["id"]) + 3.2 * math.sin(lt * 7.3) ; py = 16 * math.cos(lt * .4 + sc["id"]) + 2.6 * math.sin(lt * 6.1)
    rot = math.radians(.7 * math.sin(lt * .35 + sc["id"] * 1.3)); c, s = math.cos(rot) / z, math.sin(rot) / z
    cx, cy = W / 2, H / 2
    return img.transform((W, H), Image.AFFINE, (c, -s, cx - c * cx + s * cy + px, s, c, cy - s * cx - c * cy + py), Image.BICUBIC)

def painter(sc, lt, gt=0.0):
    v = sc["visual"]; dur = sc["duration"]; a = RA.PAINT[v](lt, dur)
    if v == "soul": mandala(a, 540, 860 - 40 * eio(lt / dur), lt, .55 * eo(lt / 2.5) * (1 - .0))
    if v == "care": petals(a, lt, 34, 5, [(255, 160, 30), (255, 190, 50), (240, 110, 20), (255, 215, 90)], .95, (0, -80, W, 1500), (11, 24), .07)
    if v == "lamps": petals(a, lt, 26, 8, [(210, 40, 40), (250, 120, 30), (255, 170, 50)], .9, (0, 300, W, 1750), (9, 20), .06)
    if v == "diya": petals(a, lt, 12, 12, [(255, 150, 30), (255, 190, 60)], .8, (200, 300, 880, 1750), (8, 16), .05)
    a = grade(a, sc)
    # moving warm light-leak + cool counter-leak
    leak = 1 - abs(math.sin(lt * .42 + sc["id"]))
    glow(a, W * (.5 + .62 * math.sin(lt * .31 + sc["id"] * 1.9)), H * .08 + 50 * math.sin(lt * .5), 520, (255, 120, 50), .24 * (.5 + .5 * leak), 1.4)
    glow(a, W * (.5 - .6 * math.sin(lt * .27 + sc["id"])), H * .95, 600, (60, 140, 255) if v in ("stars", "soul", "together") else (255, 70, 90), .14, 1.4)
    bl = blur(np.clip(a - 175, 0, 255), 24); a = a + bl * .4
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return camera(img, sc, lt, gt)

def seg(args):
    dr, i = args; dr = pathlib.Path(dr); st = json.loads((SK / "references/style.json").read_text(encoding="utf-8"))
    scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8")); r = RL.RealR(st, scenes); fps = st["canvas"]["fps"]; tr = .6
    sc = scenes[i]; g = sum(x["duration"] for x in scenes[:i]); od = dr / "seg_final"; od.mkdir(exist_ok=True); out = od / f"seg{i}.mp4"
    if i > 0:
        pv = scenes[i - 1]; r.prev = r.frame_real(pv, pv["duration"] - .05, g - .05, painter(pv, pv["duration"] - .05))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "17", str(out)], stdin=subprocess.PIPE)
    for f in range(round(sc["duration"] * fps)):
        lt = f / fps; img = r.frame_real(sc, lt, g + lt, painter(sc, lt)); ff.stdin.write(r.transition(img, sc, lt, tr).tobytes())
    ff.stdin.close(); ff.wait(); return i

def main(dr, test=False):
    dr = pathlib.Path(dr); scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8"))
    if test:
        st = json.loads((SK / "references/style.json").read_text(encoding="utf-8")); r = RL.RealR(st, scenes); od = dr / "stills_final"; od.mkdir(exist_ok=True); g = 0
        for sc in scenes:
            for lt in (1.5, sc["duration"] * .7):
                r.prev = None; r.frame_real(sc, lt, g + lt, painter(sc, lt)).save(od / f"s{sc['id']}_{lt:.1f}.png")
            g += sc["duration"]
        return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=6) as ex:
        for i in ex.map(seg, [(str(dr), i) for i in range(len(scenes))]): print("segment", i, flush=True)
    od = dr / "seg_final"; (od / "list.txt").write_text("".join(f"file 'seg{i}.mp4'\n" for i in range(len(scenes))))
    audio = dr / "audio" / ("mix.wav" if (dr / "audio/mix.wav").exists() else "voice.wav"); out = dr / "reel_final.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(od / "list.txt"), "-i", str(audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    print("->", out)

if __name__ == "__main__":
    main(sys.argv[1], "--test" in sys.argv)
