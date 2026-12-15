"""Premium animated renderer: cinematic layered 2D art (gradients, god rays, glow, parallax, particles) + the same gold word-synced captions.
python render_anim.py <reel_dir> [--test]   -> <reel_dir>/reel_anim.mp4   (--test writes stills to stills_anim/)
Scenes are matched by scenes.json 'visual': diya, together, care, soul, stars, lamps."""
import json, math, pathlib, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render_real as RL
from render_reel import W, H, SK, eo, eio, cl

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
F32 = np.float32

# ------------------------------------------------------------------ helpers
def vgrad(stops):
    ys = np.linspace(0, 1, H, dtype=F32); out = np.zeros((H, W, 3), F32)
    p = [s[0] for s in stops]
    for c in range(3): out[:, :, c] = np.interp(ys, p, [s[1][c] for s in stops])[:, None]
    return out

def box(cx, cy, r):
    return max(0, int(cx - r)), max(0, int(cy - r)), min(W, int(cx + r)), min(H, int(cy + r))

def glow(a, cx, cy, r, col, k=1.0, power=2.0):
    x0, y0, x1, y1 = box(cx, cy, r * 3.6)
    if x1 <= x0 or y1 <= y0: return
    d2 = ((XX[y0:y1, x0:x1] - cx) ** 2 + (YY[y0:y1, x0:x1] - cy) ** 2) / (r * r)
    e = 1 / (1 + 12.96) ** power
    g = (k * np.clip(1 / (1 + d2) ** power - e, 0, None) / (1 - e))[..., None]
    a[y0:y1, x0:x1] += g * np.array(col, F32)

def ellglow(a, cx, cy, rx, ry, col, k=1.0):
    x0, y0, x1, y1 = box(cx, cy, max(rx, ry) * 3.6)
    if x1 <= x0 or y1 <= y0: return
    d2 = ((XX[y0:y1, x0:x1] - cx) / rx) ** 2 + ((YY[y0:y1, x0:x1] - cy) / ry) ** 2
    e = 1 / (1 + 12.96) ** 2
    a[y0:y1, x0:x1] += (k * np.clip(1 / (1 + d2) ** 2 - e, 0, None) / (1 - e))[..., None] * np.array(col, F32)

_mc = {}
def mask(key, w, h, fn, ss=2, blur=0):
    if key in _mc: return _mc[key]
    im = Image.new("L", (w * ss, h * ss), 0); fn(ImageDraw.Draw(im), ss)
    im = im.resize((w, h), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    m = np.asarray(im, F32) / 255; _mc[key] = m; return m

def paste(a, m, x, y, col, k=1.0, add=False):
    h, w = m.shape; x0, y0 = int(x), int(y); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    mm = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] * k; col = np.asarray(col, F32)
    if add: a[Y0:Y1, X0:X1] += mm * col
    else: a[Y0:Y1, X0:X1] = a[Y0:Y1, X0:X1] * (1 - mm) + col * mm

def fbm(seed, w=1080, h=1920, oct=((6, 1), (14, .5), (32, .25))):
    key = ("fbm", seed, w, h)
    if key in _mc: return _mc[key]
    rnd = np.random.RandomState(seed); out = np.zeros((h, w), F32); tot = 0
    for g, amp in oct:
        base = Image.fromarray((rnd.rand(g, int(g * w / h) + 2) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(base, F32) / 255 * amp; tot += amp
    out /= tot; _mc[key] = out; return out

def blur(a, r):
    sm = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(r / 4)).resize((W, H), Image.BILINEAR)
    return np.asarray(sm, F32)

def dust(a, lt, n, seed, area, col=(255, 210, 140), speed=.05, size=(1.2, 3.2), amp=1.0, up=True):
    rnd = random.Random(seed); x0, y0, x1, y1 = area
    for i in range(n):
        ph = rnd.random(); sp = rnd.uniform(.5, 1.3) * speed; sz = rnd.uniform(*size); bx = rnd.uniform(x0, x1); by = rnd.uniform(y0, y1); wob = rnd.uniform(20, 60); f = rnd.uniform(.6, 1.6)
        u = (lt * sp + ph) % 1; y = by - u * (y1 - y0) * .8 * (1 if up else -1); x = bx + wob * math.sin(lt * f + i)
        al_ = math.sin(u * math.pi) ** 1.5 * amp * (.6 + .4 * math.sin(lt * 3 + i))
        glow(a, x, y, sz * 2.2, col, al_ * .9, 1.5)

def flame(a, x, y, h, lt, ph=0, k=1.0, gk=1.0):
    """realistic-ish flame: teardrop layers rendered in an ROI and softly blurred, additive."""
    fl = 1 + .07 * math.sin(lt * 9 + ph) + .05 * math.sin(lt * 16 + ph * 2.3) + .03 * math.sin(lt * 23 + ph); sway = h * .09 * math.sin(lt * 3.1 + ph) + h * .04 * math.sin(lt * 7.3 + ph * 1.7)
    pw, ph_ = int(h * 1.5), int(h * 2.2); cx, cy = pw // 2, int(ph_ * .72)
    im = Image.new("RGB", (pw * 2, ph_ * 2), (0, 0, 0)); d = ImageDraw.Draw(im)
    for m, col in ((1.0, (255, 95, 20)), (.78, (255, 150, 40)), (.55, (255, 205, 95)), (.32, (255, 245, 200))):
        pts = []
        for u in np.linspace(0, 2 * math.pi, 60):
            wid = m * h * .25 * math.sin(u) * math.sin(u / 2) ** 1.2; hh = -m * h * fl * math.cos(u) * (1 if math.cos(u) > 0 else .6) + (1 - m) * h * .22
            pts.append(((cx + wid + sway * (1 - math.cos(u)) / 2 * m) * 2, (cy + hh) * 2))
        d.polygon(pts, fill=col)
    d.ellipse([(cx - h * .1) * 2, (cy + h * .02) * 2, (cx + h * .1) * 2, (cy + h * .34) * 2], fill=(70, 110, 255))
    im = im.resize((pw, ph_), Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(1.2, h * .02)))
    f = np.asarray(im, F32) * k; x0, y0 = int(x - cx), int(y - cy); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + pw), min(H, y0 + ph_)
    if X1 > X0 and Y1 > Y0: a[Y0:Y1, X0:X1] = np.maximum(a[Y0:Y1, X0:X1], 0) + f[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * .95
    glow(a, x + sway * .3, y - h * .35, h * 1.8, (255, 140, 50), .5 * k * fl * gk, 1.6)
    glow(a, x + sway * .3, y - h * .35, h * .6, (255, 200, 120), .45 * k * fl * gk, 1.8)

def vignette(a, k=.55):
    d = np.sqrt(((XX - W / 2) / (W * .75)) ** 2 + ((YY - H * .46) / (H * .7)) ** 2); a *= (1 - k * np.clip(d, 0, 1.3) ** 2.2)[..., None]

# ------------------------------------------------------------------ scene 0: candle in the dark + faint presence
def s_diya(lt, dur):
    a = vgrad([(0, (4, 3, 6)), (.6, (12, 8, 8)), (1, (20, 12, 9))]).astype(F32)
    z = eio(lt / dur); fx, fy = 540, 930 - 20 * z; br = 1 + .06 * math.sin(lt * 7) + .04 * math.sin(lt * 13.3)
    ig = eo(lt / 1.4)
    # faint luminous person behind the flame (the one who left), fades in
    pk = eio((lt - 1.4) / 2.6) * .55
    if pk > 0:
        sm = mask("p0", 700, 1100, lambda d, s: (d.ellipse([200 * s, 80 * s, 500 * s, 380 * s], fill=255), d.rounded_rectangle([60 * s, 340 * s, 640 * s, 1500 * s], 220 * s, fill=255)), blur=26)
        paste(a, sm, 190, 560, (255, 190, 120), pk * .22 * br, add=True)
    glow(a, fx, fy - 40, 560 * br, (255, 130, 45), .4 * ig, 1.7)
    glow(a, fx, fy + 260, 420, (255, 170, 90), .35 * ig, 1.6)
    # candle body
    body = mask("candle", 190, 760, lambda d, s: (d.rounded_rectangle([14 * s, 10 * s, 176 * s, 750 * s], 26 * s, fill=255)))
    cy0 = int(fy + 60); lit = np.clip(1 - (YY[cy0:cy0 + 760, 445:635] - cy0) / 520, 0, 1)[..., None] if cy0 + 760 <= H else None
    if lit is not None:
        sh = np.clip(1 - np.abs(XX[cy0:cy0 + 760, 445:635] - 540) / 95, 0, 1)[..., None]
        col = (np.array((210, 170, 120), F32) * (.25 + .85 * lit) * (.5 + .5 * sh)) * ig
        m = body[..., None]; a[cy0:cy0 + 760, 445:635] = a[cy0:cy0 + 760, 445:635] * (1 - m) + col * m
        d_ = Image.new("L", (190, 60), 0); ImageDraw.Draw(d_).ellipse([10, 8, 180, 52], fill=255)
    # wick + flame
    a[int(fy + 10):int(fy + 66), 537:543] = (30, 20, 16)
    flame(a, fx, fy + 18, 190 * ig + 1, lt)
    # wax melt rim light
    glow(a, fx, cy0 + 8, 120, (255, 200, 140), .5 * ig, 2)
    dust(a, lt, 38, 11, (110, 700, 970, 1500), (255, 190, 110), .06, (1, 2.8), .9)
    # embers
    rnd = random.Random(4)
    for i in range(18):
        u = (lt * rnd.uniform(.18, .38) + rnd.random()) % 1; x = fx + 18 * math.sin(u * 7 + i) + rnd.uniform(-30, 30) * u; y = fy - 120 - u * 640
        glow(a, x, y, 5 + 3 * rnd.random(), (255, 170, 70), (1 - u) ** 1.4 * .9, 1.6)
    vignette(a, .5); return a

# ------------------------------------------------------------------ scene 1: person at window at dusk, a presence beside them
def s_together(lt, dur):
    a = vgrad([(0, (14, 11, 22)), (1, (22, 15, 20))]).astype(F32)
    wx0, wy0, wx1, wy1 = 170, 300, 910, 1180
    sky = vgrad([(0, (60, 40, 110)), (.18, (150, 80, 120)), (.34, (255, 150, 90)), (.5, (255, 205, 130)), (1, (255, 190, 120))])
    sun = eio(lt / dur) * .5
    skyc = sky.copy(); glow(skyc, 540, 760 + 90 * sun, 300, (255, 220, 150), .5, 1.5)
    # skyline + soft clouds
    n = fbm(3); cl_ = np.clip((np.roll(n, int(lt * 6), axis=1) - .5) * 3, 0, 1)
    cm = np.clip(1 - np.abs(YY - 620) / 320, 0, 1) * cl_
    skyc = skyc * (1 - cm[..., None] * .35) + np.array((255, 160, 120), F32) * cm[..., None] * .35
    sk = mask("sky", W, H, lambda d, s: d.rectangle([wx0 * s, wy0 * s, wx1 * s, wy1 * s], fill=255), ss=1)
    city = mask("city", W, H, lambda d, s: [d.rectangle([(wx0 + i * 74 + 6) * s, (1180 - [180, 260, 140, 300, 200, 240, 160, 280, 190, 220][i % 10]) * s, (wx0 + i * 74 + 70) * s, 1180 * s], fill=255) for i in range(10)], ss=2)
    a = a * (1 - sk[..., None]) + skyc * sk[..., None]
    a = a * (1 - (city * sk)[..., None]) + np.array((40, 24, 46), F32) * (city * sk)[..., None]
    for i in range(14):  # lit windows of the city twinkling
        rnd = random.Random(i); bx = wx0 + rnd.randint(0, 9) * 74 + 20 + rnd.choice([0, 22]); by = 1180 - rnd.randint(40, 230)
        glow(a, bx, by, 7, (255, 210, 120), (.5 + .5 * math.sin(lt * rnd.uniform(.5, 1.5) + i)) * .8, 1.2)
    # window frame & mullions
    fr = mask("frame", W, H, lambda d, s: (d.rectangle([(wx0 - 34) * s, (wy0 - 34) * s, (wx1 + 34) * s, (wy1 + 34) * s], fill=255), d.rectangle([wx0 * s, wy0 * s, wx1 * s, wy1 * s], fill=0), d.rectangle([(540 - 9) * s, wy0 * s, (540 + 9) * s, wy1 * s], fill=255), d.rectangle([wx0 * s, (740 - 9) * s, wx1 * s, (740 + 9) * s], fill=255)), ss=2)
    paste(a, fr, 0, 0, (14, 10, 16)); glow(a, 540, wy1 + 20, 420, (255, 170, 100), .25, 1.5)
    # light shaft on the floor
    sh = mask("shaft", W, H, lambda d, s: d.polygon([(wx0 * s, wy1 * s), (wx1 * s, wy1 * s), (1060 * s, 1920 * s), (20 * s, 1920 * s)], fill=255), ss=1, blur=18)
    a += sh[..., None] * np.array((255, 170, 100), F32) * (.16 + .03 * math.sin(lt * 1.3))
    dust(a, lt, 40, 21, (200, 300, 900, 1500), (255, 215, 160), .035, (1.2, 3), .8, up=False)
    # curtains (animated sway)
    for side in (-1, 1):
        sw = math.sin(lt * .9 + (0 if side < 0 else 1.7)) * 14; x_in = 150 if side < 0 else 930
        key = ("curt", side, int(sw)); cw = 230
        def fn(d, s, side=side, sw=sw):
            top = [(0, 0)]; pts = []
            for y in range(0, 1301, 30):
                edge = 150 + 40 * math.sin(y / 90 + sw / 10) + sw * y / 1300 + 28 * (y / 1300)
                pts.append((edge, y))
            poly = [(0, 0)] + pts + [(0, 1300)]
            if side > 0: poly = [(cw - px, py) for px, py in poly]
            d.polygon([(px * s, py * s) for px, py in poly], fill=255)
        cm_ = mask(key, cw, 1300, fn, ss=2)
        folds = (.55 + .45 * np.sin(XX[:1300, :cw] * .09 + (0 if side < 0 else 2)))[..., None]
        x0 = 0 if side < 0 else 850
        reg = a[0:1300, x0:x0 + cw]; col = np.array((96, 40, 58), F32) * (.35 + .65 * folds) * (.55 + .45 * np.clip(YY[:1300, :cw] / 1300, 0, 1)[..., None])
        m = cm_[..., None]; a[0:1300, x0:x0 + cw] = reg * (1 - m) + col * m
        paste(a, cm_, x0, 0, (255, 150, 90), .12, add=True)
    # person from behind, and a luminous presence beside them
    def person(d, s): d.ellipse([110 * s, 20 * s, 250 * s, 175 * s], fill=255); d.rectangle([150 * s, 150 * s, 210 * s, 230 * s], fill=255); d.rounded_rectangle([0, 200 * s, 360 * s, 900 * s], 130 * s, fill=255)
    pm = mask("man", 360, 900, person)
    px, py = 270, 1220; bob = 3 * math.sin(lt * 1.1)
    glow(a, 450, py + 60, 260, (255, 175, 110), .4, 1.6)
    paste(a, pm, px, py + bob, (9, 7, 10))
    rim = mask("manrim", 360, 900, person, blur=7); paste(a, np.clip(rim - pm, 0, 1), px, py + bob, (255, 160, 90), .75, add=True)
    pk = eio((lt - 2.2) / 3)
    if pk > 0:
        gm = mask("ghost", 360, 900, lambda d, s: (d.ellipse([110 * s, 20 * s, 250 * s, 175 * s], fill=255), d.rounded_rectangle([0, 200 * s, 360 * s, 900 * s], 130 * s, fill=255)), blur=9)
        paste(a, gm, 560 + 10 * math.sin(lt * .8), 1190, (255, 205, 140), pk * .5, add=True)
        glow(a, 740, 1360, 300, (255, 190, 120), pk * .3, 1.5)
        dust(a, lt, 24, 31, (580, 1000, 950, 1500), (255, 215, 150), .09, (1.2, 3.4), pk)
    vignette(a, .6); return a

# ------------------------------------------------------------------ scene 2: mother & child, golden hour
def s_care(lt, dur):
    a = vgrad([(0, (86, 52, 112)), (.25, (200, 100, 120)), (.45, (255, 165, 95)), (.62, (255, 214, 140)), (1, (255, 190, 110))]).astype(F32)
    pk = 1 + .02 * math.sin(lt * 1.4)
    glow(a, 540, 1000, 200 * pk, (255, 240, 190), 1.0, 1.8); glow(a, 540, 1000, 800, (255, 170, 90), .25, 1.4)
    n = fbm(8); cm = np.clip((np.roll(n, int(lt * 10), axis=1) - .52) * 3.2, 0, 1) * np.clip(1 - np.abs(YY - 640) / 340, 0, 1)
    a = a * (1 - cm[..., None] * .5) + np.array((255, 150, 110), F32) * cm[..., None] * .5
    # rays
    ang = np.arctan2(YY - 1000, XX - 540); rays = (.5 + .5 * np.sin(ang * 9 + lt * .25)) ** 3 * np.clip(1 - np.hypot(XX - 540, YY - 1000) / 1500, 0, 1)
    a += rays[..., None] * np.array((255, 190, 110), F32) * .14
    # hills
    def hill(seed, base, amp, col, haze):
        key = ("hill", seed)
        def fn(d, s):
            rnd = random.Random(seed); ph = [rnd.uniform(0, 6) for _ in range(3)]
            pts = [(x * s, (base + amp * (math.sin(x / 210 + ph[0]) * .6 + math.sin(x / 90 + ph[1]) * .25 + math.sin(x / 400 + ph[2]) * .5)) * s) for x in range(0, W + 20, 12)]
            d.polygon(pts + [(W * s, H * s), (0, H * s)], fill=255)
        m = mask(key, W, H, fn, ss=1, blur=1); paste(a, m, 0, 0, col)
    hill(1, 1130, 50, (170, 92, 100), 1); hill(2, 1230, 70, (120, 62, 84), 1); hill(3, 1360, 80, (62, 34, 58), 1)
    # figures: woman + child holding hands, rim lit
    def fig(d, s):
        d.ellipse([86 * s, 0, 136 * s, 52 * s], fill=255); d.ellipse([92 * s, -8 * s, 128 * s, 22 * s], fill=255); d.ellipse([104 * s, 44 * s, 118 * s, 66 * s], fill=255)  # head/bun/neck
        d.polygon([(70 * s, 70 * s), (150 * s, 70 * s), (186 * s, 520 * s), (36 * s, 520 * s)], fill=255)  # dress
        d.line([(150 * s, 90 * s), (240 * s, 250 * s)], fill=255, width=int(18 * s))  # arm reaching to child
        d.line([(70 * s, 90 * s), (40 * s, 260 * s)], fill=255, width=int(18 * s))
        d.ellipse([60 * s, 60 * s, 160 * s, 130 * s], fill=255)
    def kid(d, s):
        d.ellipse([40 * s, 0, 100 * s, 62 * s], fill=255); d.polygon([(34 * s, 72 * s), (106 * s, 72 * s), (130 * s, 290 * s), (10 * s, 290 * s)], fill=255)
        d.line([(34 * s, 90 * s), (-30 * s, 170 * s)], fill=255, width=int(14 * s)); d.line([(106 * s, 90 * s), (130 * s, 180 * s)], fill=255, width=int(14 * s))
    fm = mask("wom", 300, 540, fig); km = mask("kid", 170, 300, kid)
    ph = lt * 1.2; hop = abs(math.sin(ph)) * 0 + 4 * math.sin(lt * 2.2); sway = 3 * math.sin(lt * .8)
    fx, fy = 300, 1090 + sway; kx, ky = 560, 1280 + hop
    glow(a, 480, 1380, 330, (255, 200, 120), .35, 1.5)
    paste(a, fm, fx, fy, (22, 12, 26)); paste(a, np.clip(mask("womr", 300, 540, fig, blur=6) - fm, 0, 1), fx, fy, (255, 190, 120), .8, add=True)
    paste(a, km, kx, ky, (22, 12, 26)); paste(a, np.clip(mask("kidr", 170, 300, kid, blur=5) - km, 0, 1), kx, ky, (255, 190, 120), .8, add=True)
    glow(a, 545, 1330, 70, (255, 230, 170), .9 + .3 * math.sin(lt * 3), 1.6)  # joined hands glow
    # love radiating outward: orbs leave from the joined hands, drift out
    k = eo((lt - .8) / 1.2); rnd = random.Random(9)
    for i in range(16):
        u = (lt * rnd.uniform(.1, .2) + rnd.random()) % 1; ang = rnd.uniform(-math.pi * .95, -math.pi * .05); r = 80 + u * rnd.uniform(500, 900)
        x = 545 + r * math.cos(ang) * 1.15; y = 1330 + r * math.sin(ang) * .95; glow(a, x, y, 12 + 18 * rnd.random() * (1 - u * .4), (255, 215, 140), (1 - u) ** 1.2 * .85 * k, 1.5)
    # foreground grass
    rnd = random.Random(2); lay = Image.new("L", (W * 2, 420 * 2), 0); d = ImageDraw.Draw(lay)
    for i in range(300):
        x = rnd.uniform(0, W); hh = rnd.uniform(70, 230); wv = math.sin(lt * 1.5 + x / 80) * (10 + hh * .08)
        d.line([(x * 2, 840), ((x + wv * .5) * 2, 840 - hh), ((x + wv) * 2, 840 - hh * 1.8)], fill=255, width=3)
    lay = np.asarray(lay.resize((W, 420), Image.LANCZOS), F32) / 255
    paste(a, lay, 0, H - 420, (14, 8, 20)); paste(a, lay, 0, H - 420, (255, 170, 100), .15, add=True)
    dust(a, lt, 36, 5, (60, 800, 1020, 1500), (255, 215, 140), .05, (1.2, 3), .7)
    vignette(a, .45); return a

# ------------------------------------------------------------------ scene 3: the soul, radiant light through clouds
def s_soul(lt, dur):
    a = vgrad([(0, (10, 16, 48)), (.3, (40, 50, 110)), (.55, (150, 110, 150)), (.78, (255, 170, 110)), (1, (255, 200, 130))]).astype(F32)
    cx, cy = 540, 860 - 40 * eio(lt / dur); pk = 1 + .04 * math.sin(lt * 1.8)
    glow(a, cx, cy, 650, (255, 200, 120), .4, 1.5)
    ang = np.arctan2(YY - cy, XX - cx); dist = np.hypot(XX - cx, YY - cy)
    r1 = (.5 + .5 * np.sin(ang * 11 + lt * .28)) ** 4; r2 = (.5 + .5 * np.sin(ang * 23 - lt * .18 + 1)) ** 5
    fall = np.clip(1 - dist / 1700, 0, 1) ** 1.3
    a += ((r1 * .7 + r2 * .5) * fall)[..., None] * np.array((255, 215, 140), F32) * .3
    # cloud layers, drifting at different speeds
    for lay_i, (seed, sp, ylo, k, col) in enumerate(((5, 9, 1200, .95, (70, 58, 100)), (6, 16, 1480, 1.0, (40, 30, 70)))):
        n = np.roll(fbm(seed), int(lt * sp), axis=1)
        band = np.clip(1 - np.abs(YY - ylo) / 380, 0, 1)
        m = np.clip((n - .45) * 3.5, 0, 1) * band * k
        lit = np.clip(1 - dist / 900, 0, 1)[..., None]
        col_ = np.array(col, F32) + lit * np.array((200, 110, 60), F32) * .8
        a = a * (1 - m[..., None]) + col_ * m[..., None]
    n = np.roll(fbm(7), int(-lt * 7), axis=1); m = np.clip((n - .5) * 3, 0, 1) * np.clip(1 - np.abs(YY - 330) / 260, 0, 1) * .6
    a = a * (1 - m[..., None]) + np.array((90, 80, 140), F32) * m[..., None]
    # the soul light + halo rings
    glow(a, cx, cy, 70 * pk, (255, 250, 230), 1.4, 1.8); glow(a, cx, cy, 170 * pk, (255, 220, 150), .55, 1.8)
    for i in range(3):
        u = (lt * .3 + i / 3) % 1; ring = np.exp(-((dist - 120 - u * 520) / 6) ** 2) * (1 - u) * .5
        a += ring[..., None] * np.array((255, 220, 150), F32)
    dust(a, lt, 70, 17, (40, 400, 1040, 1700), (255, 225, 160), .06, (1.4, 3.8), 1.0)
    vignette(a, .4); return a

# ------------------------------------------------------------------ scene 4: milky way, two people under stars
def s_stars(lt, dur):
    a = vgrad([(0, (3, 5, 16)), (.5, (9, 16, 40)), (.85, (22, 28, 60)), (1, (8, 10, 24))]).astype(F32)
    # milky way band (diagonal)
    t = (XX - 540) * .55 + (YY - 700) * .83; band = np.exp(-(t / 300) ** 2)
    n = fbm(12); n2 = np.roll(fbm(13), int(lt * 2), axis=1); dens = band * (.35 + 1.1 * n) * (.7 + .5 * n2)
    a += dens[..., None] * np.array((100, 105, 170), F32) * .6 + (dens ** 2)[..., None] * np.array((255, 200, 170), F32) * .25
    # aurora-ish soft sweep
    wv = np.exp(-((YY - 520 - 90 * np.sin(XX / 220 + lt * .5)) / 90) ** 2) * .22 * (.6 + .4 * np.sin(lt * .4))
    a += wv[..., None] * np.array((60, 220, 170), F32) * .55
    # stars
    rnd = np.random.RandomState(7); sx = rnd.randint(0, W, 900); sy = rnd.randint(0, 1450, 900); sb = rnd.rand(900) ** 3 * 255; tw = rnd.rand(900) * 6
    for i in range(900):
        v = sb[i] * (.65 + .35 * math.sin(lt * (1 + tw[i] % 2) + tw[i])) * (1 + 1.4 * band[sy[i], sx[i]] * .3)
        a[sy[i], sx[i]] += v
        if sb[i] > 120: a[max(0, sy[i] - 1):sy[i] + 2, sx[i]] += v * .35; a[sy[i], max(0, sx[i] - 1):sx[i] + 2] += v * .35
    for i in range(22):
        r_ = random.Random(i + 40); glow(a, r_.uniform(40, 1040), r_.uniform(80, 1200), 16, (255, 240, 215), (.5 + .5 * math.sin(lt * 1.3 + i)) * .8, 1.7)
    # shooting stars
    for k_ in range(3):
        u = (lt - 1.2 - k_ * 3.6) / .9
        if 0 <= u <= 1:
            x0, y0 = 800 - k_ * 330, 260 + k_ * 130; x1, y1 = x0 - 360, y0 + 190
            for j in range(26):
                q = max(0, u - j * .018); x = x0 + (x1 - x0) * q; y = y0 + (y1 - y0) * q; glow(a, x, y, 5 + 1.5 * (1 - j / 26), (255, 240, 220), (1 - j / 26) ** 1.6 * math.sin(u * math.pi) * 1.2, 1.5)
    # mountains with mist
    def ridge(seed, base, amp, col, kk):
        def fn(d, s):
            rnd = random.Random(seed); ph = [rnd.uniform(0, 6) for _ in range(3)]
            pts = [(x * s, (base + amp * (math.sin(x / 260 + ph[0]) * .6 + math.sin(x / 95 + ph[1]) * .22 + math.sin(x / 520 + ph[2]))) * s) for x in range(0, W + 20, 10)]
            d.polygon(pts + [(W * s, H * s), (0, H * s)], fill=255)
        paste(a, mask(("ridge", seed), W, H, fn, ss=1, blur=1), 0, 0, col)
    ridge(31, 1480, 90, (24, 30, 60), 1); mist = np.exp(-((YY - 1560) / 120) ** 2)[..., None] * np.array((70, 90, 140), F32) * .3; a += mist
    ridge(32, 1600, 70, (7, 9, 20), 1)
    # two people sitting on the ridge looking up, warm lantern between them
    def sit(d, s): d.ellipse([30 * s, 0, 78 * s, 50 * s], fill=255); d.rounded_rectangle([14 * s, 50 * s, 98 * s, 190 * s], 30 * s, fill=255); d.rectangle([14 * s, 150 * s, 130 * s, 190 * s], fill=255)
    sm = mask("sit", 140, 195, sit)
    k = eo((lt - .3) / 1.3); lantern = (.8 + .2 * math.sin(lt * 7))
    glow(a, 600, 1560, 150 * k + 1, (255, 170, 80), .5 * lantern, 1.6)
    paste(a, sm, 440, 1470, (6, 7, 16)); paste(a, sm, 650, 1480, (6, 7, 16)); glow(a, 595, 1565, 11, (255, 210, 130), 1.2 * k, 1.6)
    dust(a, lt, 22, 61, (60, 1250, 1020, 1600), (255, 225, 160), .04, (1.1, 2.6), .6)
    vignette(a, .4); return a

# ------------------------------------------------------------------ scene 5: rows of diyas lighting up
def s_lamps(lt, dur):
    a = vgrad([(0, (8, 5, 8)), (.4, (20, 11, 10)), (1, (42, 22, 15))]).astype(F32)
    z = 1 + .04 * eio(lt / dur)
    # bokeh in the warm dark
    rnd = random.Random(3)
    for i in range(22):
        x, y = rnd.uniform(0, W), rnd.uniform(160, 1000); r = rnd.uniform(40, 110); tl = .3 + i * .1; k = eo((lt - tl) / 1.5)
        glow(a, x + 14 * math.sin(lt * .3 + i), y, r, (255, 150, 60), .1 * k * (.7 + .3 * math.sin(lt * .9 + i)), 3)
    rows = [(1040, .62, 5), (1250, .88, 4), (1500, 1.15, 3)]; order = []
    for ri, (y, sc, n) in enumerate(rows):
        for ci in range(n):
            x = W / 2 + (ci - (n - 1) / 2) * (W - 260) / max(n - 1, 1) * (.78 if ri == 0 else .9 if ri == 1 else 1.0) * (1 if n > 1 else 0) + (24 if ri == 1 else 0); order.append((abs(x - W / 2) * .002 + ri * .5, x, y, sc, ri * 7 + ci))
    # table reflection of light
    for tl, x, y, sc, idx in order:
        k = eo((lt - .4 - tl) / .6)
        if k <= 0: continue
        glow(a, x, y + 40, 300 * sc * k, (255, 150, 60), .07, 1.6); ellglow(a, x, y + 70, 200 * sc, 50 * sc, (255, 140, 60), .12 * k)
    bowl = mask("bowl", 340, 160, lambda d, s: (d.pieslice([10 * s, 10 * s, 330 * s, 300 * s], 0, 180, fill=255), d.ellipse([10 * s, 30 * s, 330 * s, 100 * s], fill=255)))
    for tl, x, y, sc, idx in sorted(order, key=lambda o: o[2]):
        k = eo((lt - .4 - tl) / .6)
        bw = int(340 * sc * .62); bm = np.asarray(Image.fromarray((bowl * 255).astype(np.uint8)).resize((bw, int(160 * sc * .62)), Image.LANCZOS), F32) / 255
        bx, by = int(x - bw / 2), int(y)
        shade = (.6 + .4 * k)
        paste(a, bm, bx, by, (190 * shade, 96 * shade, 50 * shade)); paste(a, np.clip(bm - np.roll(bm, 6, axis=0), 0, 1), bx, by, (255, 170, 90), .5 * k, add=True)
        paste(a, bm[:int(bm.shape[0] * .25)], bx, by, (255, 160, 70), .18 * k, add=True)
        if k > .02: flame(a, x, by - 6, 150 * sc * k + 1, lt, idx * 1.3, k * .8, .18)
    dust(a, lt, 34, 71, (40, 400, 1040, 1500), (255, 190, 110), .05, (1.2, 3), .7)
    # slow push-in
    if z > 1.001:
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); w2, h2 = int(W / z), int(H / z); l, t = (W - w2) // 2, int((H - h2) * .62)
        a = np.asarray(im.crop((l, t, l + w2, t + h2)).resize((W, H), Image.BICUBIC), F32)
    vignette(a, .5); return a

PAINT = {"diya": s_diya, "together": s_together, "care": s_care, "soul": s_soul, "stars": s_stars, "lamps": s_lamps}

def painter(sc, lt):
    a = PAINT[sc["visual"]](lt, sc["duration"])
    # soft film bloom
    a = 255 * (1 - np.exp(-np.maximum(a, 0) / 255 * 1.7))
    bl = blur(np.clip(a - 170, 0, 255), 24); a = a + bl * .35
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ------------------------------------------------------------------ render
def seg(args):
    dr, i = args; dr = pathlib.Path(dr); st = json.loads((SK / "references/style.json").read_text(encoding="utf-8"))
    scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8")); r = RL.RealR(st, scenes); fps = st["canvas"]["fps"]; tr = .6
    sc = scenes[i]; g = sum(x["duration"] for x in scenes[:i]); od = dr / "seg_anim"; od.mkdir(exist_ok=True); out = od / f"seg{i}.mp4"
    if i > 0:
        pv = scenes[i - 1]; r.prev = r.frame_real(pv, pv["duration"] - .05, g - .05, painter(pv, pv["duration"] - .05))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "17", str(out)], stdin=subprocess.PIPE)
    n = round(sc["duration"] * fps)
    for f in range(n):
        lt = f / fps; img = r.frame_real(sc, lt, g + lt, painter(sc, lt)); ff.stdin.write(r.transition(img, sc, lt, tr).tobytes())
    ff.stdin.close(); ff.wait(); return i

def main(dr, test=False):
    dr = pathlib.Path(dr); scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8"))
    if test:
        st = json.loads((SK / "references/style.json").read_text(encoding="utf-8")); r = RL.RealR(st, scenes); od = dr / "stills_anim"; od.mkdir(exist_ok=True); g = 0
        for sc in scenes:
            for lt in (1.0, sc["duration"] * .7):
                r.prev = None; r.frame_real(sc, lt, g + lt, painter(sc, lt)).save(od / f"s{sc['id']}_{lt:.1f}.png")
            g += sc["duration"]
        return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=6) as ex:
        for i in ex.map(seg, [(str(dr), i) for i in range(len(scenes))]): print("segment", i, flush=True)
    od = dr / "seg_anim"; (od / "list.txt").write_text("".join(f"file 'seg{i}.mp4'\n" for i in range(len(scenes))))
    audio = dr / "audio" / ("mix.wav" if (dr / "audio/mix.wav").exists() else "voice.wav"); out = dr / "reel_anim.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(od / "list.txt"), "-i", str(audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    print("->", out)

if __name__ == "__main__":
    main(sys.argv[1], "--test" in sys.argv)
