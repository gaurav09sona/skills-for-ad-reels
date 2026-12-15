"""scenes.json (+ audio/mix.wav) -> reel.mp4. v2: layered depth, camera moves, bloom, wheel/characters, transitions, kinetic text."""
import pathlib
import json, math, pathlib, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import textassets

SK = pathlib.Path(__file__).resolve().parent.parent
W, H = 1080, 1920
CX, CY = W / 2, 900
DY = {'glow': 100, 'crowd': 100, 'stage': -110, 'canvas': -50, 'dawn': -50, 'pulse': 0, 'diya': 40, 'together': 0, 'care': 0, 'soul': 60, 'stars': 0, 'lamps': 0}
SKIN = (240, 205, 165)

def hexc(h):
    h = h.lstrip("#"); c = tuple(int(h[i:i+2], 16) for i in (0, 2, 4)); return c + ((int(h[6:8], 16),) if len(h) == 8 else (255,))
def cl(t): return max(0.0, min(1.0, t))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return t * t * (3 - 2 * t)
def back(t):
    t = cl(t); c1 = 1.70158; c3 = c1 + 1; return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def al(c, a): return tuple(int(v) for v in c[:3]) + (int(max(0, min(255, a))),)
def norm(w): return re.sub(r"[^\w\u0900-\u097F]", "", w)
def FONT(n): return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", n)

# ---------------- drawing primitives ----------------
def circ(d, x, y, r, f, **k): d.ellipse([x - r, y - r, x + r, y + r], fill=f, **k)
def heart(d, x, y, s, col):
    pts = [(x + s * 16 * math.sin(t) ** 3 / 16, y - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, 6.2832, 48)]
    d.polygon(pts, fill=col)
def star(d, x, y, s, col):
    d.polygon([(x + (s if q % 2 == 0 else s * .42) * math.sin(q * math.pi / 5), y - (s if q % 2 == 0 else s * .42) * math.cos(q * math.pi / 5)) for q in range(10)], fill=col)
def note(d, x, y, s, col):
    d.ellipse([x - .75 * s, y + .35 * s, x - .1 * s, y + .8 * s], fill=col); d.rectangle([x - .16 * s, y - .8 * s, x - .02 * s, y + .6 * s], fill=col)
    d.polygon([(x - .02 * s, y - .8 * s), (x + .6 * s, y - .5 * s), (x - .02 * s, y - .2 * s)], fill=col)
def brush(d, x, y, s, col):
    d.line([(x - s, y + s), (x + .55 * s, y - .55 * s)], fill=(200, 150, 90, 255), width=int(.2 * s)); circ(d, x + .7 * s, y - .7 * s, .3 * s, col)
def book(d, x, y, s, col):
    d.polygon([(x - s, y - .6 * s), (x, y - .4 * s), (x, y + .7 * s), (x - s, y + .5 * s)], fill=col); d.polygon([(x + s, y - .6 * s), (x, y - .4 * s), (x, y + .7 * s), (x + s, y + .5 * s)], fill=al(col, 200))
def car(d, x, y, s, col):
    d.rounded_rectangle([x - s, y - .1 * s, x + s, y + .45 * s], int(.2 * s), fill=col); d.rounded_rectangle([x - .55 * s, y - .5 * s, x + .5 * s, y], int(.2 * s), fill=col)
    for dx in (-.55, .55): circ(d, x + dx * s, y + .5 * s, .22 * s, (20, 25, 40, 255))
def house(d, x, y, s, col):
    d.polygon([(x - s, y), (x, y - .8 * s), (x + s, y)], fill=col); d.rectangle([x - .75 * s, y, x + .75 * s, y + .7 * s], fill=al(col, 215))
def medal(d, x, y, s, col):
    d.polygon([(x - .5 * s, y - s), (x - .1 * s, y - s), (x + .3 * s, y), (x - .1 * s, y)], fill=(200, 60, 60, 255)); circ(d, x, y + .35 * s, .55 * s, col); circ(d, x, y + .35 * s, .35 * s, al((255, 255, 255), 90))
ICON = {"heart": heart, "star": star, "note": note, "brush": brush, "book": book, "car": car, "house": house, "medal": medal}

def person(d, x, y, s, col, skin=SKIN, arm=None, hair=(40, 28, 24), sil=False, arm_len=120):
    """x,y = feet. returns hand position."""
    s_ = s; c = col if not sil else col; sk = c if sil else skin
    for dx in (-.55, .55): d.rounded_rectangle([x + dx * 30 * s_ - 15 * s_, y - 110 * s_, x + dx * 30 * s_ + 15 * s_, y], int(8 * s_), fill=c)
    d.rounded_rectangle([x - 44 * s_, y - 215 * s_, x + 44 * s_, y - 90 * s_], int(32 * s_), fill=c)
    hand = None
    if arm is not None:
        sh = (x + 36 * s_, y - 185 * s_); hand = (sh[0] + arm_len * s_ * math.cos(arm), sh[1] + arm_len * s_ * math.sin(arm))
        d.line([sh, hand], fill=c, width=int(24 * s_)); circ(d, hand[0], hand[1], 14 * s_, sk)
    circ(d, x, y - 260 * s_, 44 * s_, sk)
    if not sil: d.pieslice([x - 46 * s_, y - 306 * s_, x + 46 * s_, y - 214 * s_], 180, 360, fill=hair)
    return hand

def ring_poly(cx, cy, r0, r1, a0, a1, n=10):
    o = [(cx + r1 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r1 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    i_ = [(cx + r0 * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r0 * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n, -1, -1)]
    return o + i_

def wheel(d, cx, cy, rot, hi, hcol, dim, pulse, R0=120, R1=280):
    f = FONT(46)
    for i in range(12):
        a0 = -90 + i * 30 + rot; on = i == hi
        col = al(hcol, 215 + 40 * pulse) if on else al(dim, 70)
        r1 = R1 + (36 * pulse if on else 0)
        d.polygon(ring_poly(cx, cy, R0, r1, a0 + 1, a0 + 29), fill=col)
        m = math.radians(a0 + 15); rr = (R0 + R1) / 2
        d.text((cx + rr * math.cos(m), cy + rr * math.sin(m)), str(i + 1), font=f, fill=(255, 255, 255, 255 if on else 150), anchor="mm")
    d.ellipse([cx - R0 + 14, cy - R0 + 14, cx + R0 - 14, cy + R0 - 14], outline=al(hcol, 140), width=4)
    d.ellipse([cx - R1 - 60, cy - R1 - 60, cx + R1 + 60, cy + R1 + 60], outline=al(dim, 60), width=3)

class R:
    def __init__(s, st, scenes):
        s.st = st; s.sz = st["safe_zone"]; s.scenes = scenes; s.total = sum(x["duration"] for x in scenes)
        s.th = {k: {kk: hexc(vv) for kk, vv in v.items()} for k, v in st["themes"].items()}
        s.bgs = {k: s.grad(v["bg1"], v["bg2"]) for k, v in s.th.items()}
        rng = np.random.default_rng(3); s.grain = [rng.integers(-7, 8, (H, W, 1)).astype(np.int16) for _ in range(5)]
        y, x = np.mgrid[0:H, 0:W].astype(np.float32); s.u = (x / W * 0.55 + y / H * 0.45)
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H * .45) / (H * .6)) ** 2); s.vig = (1 - 0.42 * np.clip(r - 0.45, 0, 1) ** 1.4)[..., None].astype(np.float32)
        s.gcache = {}; s.build_text(scenes); s.prev = None

    def grad(s, a, b):
        c = Image.new("RGB", (1, H))
        for y in range(H): c.putpixel((0, y), mix(a, b, y / (H - 1)))
        return c.resize((W, H))

    def build_text(s, scenes):
        f = s.st["font"]; items = {}; gold = s.st["palette"]["caption_hl"]; white = s.st["palette"]["text"]
        for sc in scenes:
            th = s.th[sc["theme"]]
            for i, ln in enumerate(sc["headline"].split("\n")):
                items[("h", sc["id"], i)] = (ln, "#%02X%02X%02X" % th["accent" if i % 2 else "text"][:3], f["headline_size"])
            if sc.get("sub"): items[("sub", sc["id"])] = (sc["sub"], "#FFE9B8", int(f["footer_size"] * 1.35))
            if sc.get("footer"): items[("f", sc["id"])] = (sc["footer"], "#FFFFFF", f["footer_size"])
            for w in sc["words"]:
                for c in (gold, white): items[("w", w["w"], c)] = (w["w"], c, f["caption_size"])
        s.t = textassets.build(items, f["family"])

    def glow(s, im, col, rad=16, k=.9):
        key = (id(im), col)
        if key not in s.gcache:
            pad = 50; big = Image.new("L", (im.width + 2 * pad, im.height + 2 * pad), 0); big.paste(im.getchannel("A"), (pad, pad))
            a = big.filter(ImageFilter.GaussianBlur(rad)).point(lambda v: min(255, int(v * 1.6 * k)))
            g = Image.new("RGBA", big.size, col[:3] + (0,)); g.putalpha(a); s.gcache[key] = g
        return s.gcache[key]

    # ---------------- layers ----------------
    def bokeh(s, sc, gt):
        th = s.th[sc["theme"]]; rnd = random.Random(sc["id"] * 31 + 5); sm = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0)); d = ImageDraw.Draw(sm)
        warm = sc["theme"] != "cool"
        for i in range(34):
            x0, y0 = rnd.uniform(0, W / 4), rnd.uniform(0, H / 4); r = rnd.uniform(3, 17); v = rnd.uniform(5, 22) * (1 if warm else -.5) * (r / 17 + .4)
            x = x0 + 8 * math.sin(gt * .7 + i); y = (y0 - v * gt) % (H / 4)
            circ(d, x, y, r, al(th["accent"] if i % 3 else th["accent2"], rnd.uniform(35, 95)))
        return sm.filter(ImageFilter.GaussianBlur(1.6)).resize((W, H), Image.BILINEAR)

    def cam(s, art, sc, lt):
        z0, z1 = sc.get("cam", (1.0, 1.1)); p = eio(lt / sc["duration"]); z = z0 + (z1 - z0) * p; a = 1 / z; dy = sc.get('dy', DY.get(sc['visual'], 0))
        px = (sc["id"] % 2 * 2 - 1) * 26 * p
        return art.transform((W, H), Image.AFFINE, (a, 0, W / 2 * (1 - a) + px, 0, a, H / 2 * (1 - a) - 14 * p - dy), Image.BILINEAR)

    def bloom(s, art, k=1.0):
        sm = art.resize((W // 6, H // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
        base = Image.new("RGBA", (W, H), (0, 0, 0, 255)); base.alpha_composite(sm)
        return base.convert("RGB")

    # ---------------- scene art ----------------
    def art(s, d, sc, lt, gt):
        getattr(s, "a_" + sc["visual"])(d, sc, lt, gt)

    def a_canvas(s, d, sc, lt, gt):
        dur = sc["duration"]; gray = eio((lt - 2.7) / 2.4); th = s.th["warm"]; cx, cy = CX + 90, CY + 20
        for i, rr in enumerate((330, 250, 180)): circ(d, cx - 90, cy, rr, al(th["accent"], (40 - i * 8) * (1 - gray)))
        d.polygon([(cx - 110, cy + 300), (cx - 150, cy + 560), (cx - 120, cy + 560), (cx - 80, cy + 300)], fill=(110, 78, 50, 255)); d.polygon([(cx + 110, cy + 300), (cx + 150, cy + 560), (cx + 120, cy + 560), (cx + 80, cy + 300)], fill=(110, 78, 50, 255))
        d.rounded_rectangle([cx - 250, cy - 290, cx + 250, cy + 300], 18, fill=(250, 246, 238, 255))
        cols = [(255, 120, 80), (255, 201, 60), (79, 209, 197), (160, 120, 255), (255, 150, 200), (90, 170, 255)]
        for i in range(10):
            st0 = i * .26; k = eo((lt - st0) / .5)
            if k <= 0: continue
            a = i * 2.1; x = cx - 160 + (i % 3) * 160; y = cy - 190 + (i // 3) * 150; r = 78 * k
            col = mix(cols[i % 6], (118, 124, 136), gray); d.pieslice([x - r, y - r, x + r, y + r], math.degrees(a), math.degrees(a) + 250, fill=al(col, 240))
        arm = -.9 + .5 * math.sin(lt * 6) if lt < 2.7 else -.2; hx = person(d, cx - 360, cy + 540, 1.15, mix((255, 160, 70), (110, 120, 140), gray), arm=arm, arm_len=170)
        if hx: brush(d, hx[0] + 10, hx[1] - 10, 36, al(cols[int(lt * 3) % 6], 255))
        for i in range(9):
            t0 = 2.5 + i * .17; k = eo((lt - t0) / .6)
            if k <= 0: continue
            x = 70 + i * 120; yy = cy + 640 + (1 - k) * 260 + 14 * math.sin(lt * 3 + i); person(d, x, yy, .62, (66, 80, 108, 255), sil=True)
            f = FONT(64); d.text((x, yy - 190 - 20 * math.sin(lt * 4 + i)), "?" if i % 2 else "!", font=f, fill=(190, 205, 230, int(220 * k)), anchor="mm")

    def a_glow(s, d, sc, lt, gt):
        th = s.th["warm"]; rot = -135 - 190 * (1 - eo(lt / 1.5)); pulse = .5 + .5 * math.sin(lt * 4)
        for i in range(16):
            a = i * math.pi / 8 + lt * .25; L = 700 + 80 * math.sin(lt * 2 + i); d.polygon([(CX, CY), (CX + L * math.cos(a - .05), CY + L * math.sin(a - .05)), (CX + L * math.cos(a + .05), CY + L * math.sin(a + .05))], fill=al(th["accent"], 38))
        wheel(d, CX, CY, rot, 4, th["accent"], (255, 230, 190), pulse)
        hb = 1 + .1 * max(0, math.sin(lt * 7)) ** 3; heart(d, CX, CY + 8, 150 * hb, al((255, 244, 214), 255)); heart(d, CX, CY + 8, 100 * hb, al(th["accent2"], 255))
        names = ["brush", "note", "book", "heart"]
        for i, n in enumerate(names):
            k = eo((lt - 1.6 - i * .25) / .8)
            if k <= 0: continue
            a = lt * .7 + i * math.pi / 2; r = 175 + (450 - 175) * k; x, y = CX + r * math.cos(a), CY + r * math.sin(a) * .8 + 40 * (1 - k)
            circ(d, x, y, 78 * k, al(th["accent2"], 90)); circ(d, x, y, 78 * k, None, outline=al(th["accent"], 220), width=4); ICON[n](d, x, y, 46 * k, al((255, 232, 170), 255))
        rnd = random.Random(7)
        for i in range(30):
            a = rnd.uniform(0, 6.28); r0 = rnd.uniform(180, 520); y = CY - ((lt * rnd.uniform(60, 150) + r0) % 700) + 340; circ(d, CX + r0 * math.cos(a) * .85, y, rnd.uniform(4, 10), al(th["accent"], 200))

    def a_crowd(s, d, sc, lt, gt):
        th = s.th["cool"]; rot = -135 - 180 * eio(lt / 1.3) + 0 ; pulse = .5 + .5 * math.sin(lt * 4)
        wheel(d, CX, CY - 40, rot, 10, th["accent"], (170, 190, 220), pulse, R0=105, R1=230)
        nodes = []
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5 + math.sin(lt * .6 + i) * .08; r = 360 + 12 * math.sin(lt * 2 + i); nodes.append((CX + r * math.cos(a), CY - 40 + r * math.sin(a) * .85))
        k0 = eo((lt - .9) / .7); mixc = eio((lt - 1.5) / 3.8)
        names = ["car", "house", "star", "medal", "car"]
        for i, (x, y) in enumerate(nodes):
            if k0 <= 0: break
            d.line([(x, y), (CX, CY - 40)], fill=al(th["accent"], 90 * k0), width=3)
            circ(d, x, y, 62 * k0, al((60, 78, 112), 255)); circ(d, x, y, 62 * k0, None, outline=al(th["accent"], 230), width=4); person(d, x, y + 56 * k0, .32 * k0, (170, 190, 225, 255), sil=True)
            pk = ((lt * .55 + i * .2) % 1); px_, py_ = x + (CX - x) * pk, y + (CY - 40 - y) * pk
            ICON[names[i]](d, px_, py_, 34 * k0, al(mix((255, 201, 60), (157, 185, 230), pk), 255))
        circ(d, CX, CY - 40, 92, al(mix((255, 201, 60), (130, 160, 215), mixc), 255)); circ(d, CX, CY - 40, 92 + 14 * pulse, None, outline=al((255, 255, 255), 120), width=3)
        person(d, CX, CY - 40 + 62, .42, (40, 54, 84, 255), sil=True)

    def a_stage(s, d, sc, lt, gt):
        th = s.th["warm"]; p = lt / sc["duration"]; sw = math.sin(lt * 2.2) * 70
        for sgn in (-1, 1):
            x0 = CX + sgn * 600
            for i in range(6): d.polygon([(x0 - sgn * i * 74, CY - 640), (x0 - sgn * (i * 74 + 52), CY - 640), (x0 - sgn * (i * 74 + 80 + 20 * math.sin(lt * 1.5 + i)), CY + 230), (x0 - sgn * (i * 74 + 22), CY + 230)], fill=(150 - i * 8, 38, 40, 255) if i % 2 else (120, 28, 34, 255))
        d.polygon([(CX + sw - 70, CY - 620), (CX + sw + 70, CY - 620), (CX + 440 + sw * .5, CY + 220), (CX - 440 + sw * .5, CY + 220)], fill=al((255, 214, 120), 62))
        d.polygon([(CX - sw - 40, CY - 620), (CX - sw + 40, CY - 620), (CX - 300, CY + 220), (CX + 300, CY + 220)], fill=al((255, 240, 200), 34))
        d.rectangle([CX - 520, CY + 220, CX + 520, CY + 270], fill=(130, 78, 36, 255))
        col = mix((255, 205, 90), (125, 150, 205), eio((p - .25) / .6)); pose = math.sin(lt * 5) * (1 - p * .6)
        person(d, CX + sw * .5, CY + 220, 1.05, col, arm=-1.2 + pose, arm_len=130)
        for i in range(8):
            x = 70 + i * 134; bob = 16 * abs(math.sin(lt * 4 + i)); person(d, x, CY + 520 + bob, .75, (58, 72, 104, 255), sil=True)
        rnd = random.Random(11)
        for i in range(9):
            t = (lt * .6 + i / 9) % 1; x = 100 + rnd.uniform(0, 880); y = CY + 400 - t * 520; (heart if i % 2 else star)(d, x, y, 30, al(mix((255, 150, 190), (157, 185, 230), p), 230 * (1 - t)))

    def a_pulse(s, d, sc, lt, gt):
        th = s.th["cool"]; gold = (255, 201, 60)
        for i in range(5 if sc.get('medals', True) else 0):
            k = eo((lt - .2 - i * .3) / .5); fade = 1 - eio((lt - 1.2 - i * .35) / .8)
            if k * fade <= 0: continue
            x = 160 + i * 190; y = CY - 330 + 60 * math.sin(lt * 2 + i); circ(d, x, y, 66, al(gold, 70 * fade)); medal(d, x, y - 10, 44 * k, al(gold, 255 * fade)); 
        pts = []; xs = np.linspace(0, W, 120); head = (lt * 900) % (W + 400)
        for x in xs:
            u = (x - W / 2 + 0) / 60; y = CY + 70
            ph = ((x - head) % (W + 400))
            if x < head and head - x < 700: 
                base = (x % 270) / 270; y += -230 * math.exp(-((base - .5) * 18) ** 2) + 120 * math.exp(-((base - .56) * 22) ** 2) - 40 * math.exp(-((base - .3) * 14) ** 2)
                pts.append((x, y, 1 - (head - x) / 700))
        for i in range(len(pts) - 1):
            a = pts[i][2]; d.line([pts[i][:2], pts[i + 1][:2]], fill=al(gold, 255 * a), width=10)
        hb = 1 + .14 * max(0, math.sin(lt * 7)) ** 3
        for i in range(4):
            ph = (lt * .6 + i / 4) % 1; r = 80 + ph * 460; d.ellipse([CX - r, CY + 450 - r * .0 - r * .0 - r, CX + r, CY + 450 + r], outline=al(gold, 150 * (1 - ph)), width=6) if False else None
        heart(d, CX, CY + 520, 120 * hb, al(gold, 255)); circ(d, CX, CY + 500, 190 * hb, al(gold, 28))

    def a_dawn(s, d, sc, lt, gt):
        th = s.th["dawn"]; p = eo(lt / 2.2); cx, base = CX, CY + 330
        r = 130 + 220 * p; sy = base - 70 - 260 * p
        for i in range(18):
            a = i * math.pi / 9 + lt * .2; L = 380 + 820 * p; d.polygon([(cx, sy), (cx + L * math.cos(a - .05), sy + L * math.sin(a - .05)), (cx + L * math.cos(a + .05), sy + L * math.sin(a + .05))], fill=al(th["accent"], 55))
        circ(d, cx, sy, r * 1.4, al(th["accent"], 55)); circ(d, cx, sy, r, al((255, 226, 130), 255))
        for j, (col, amp, yy, ph) in enumerate([((255, 120, 90), 70, base + 40, 0), ((255, 180, 70), 90, base + 120, 1), ((79, 209, 197), 110, base + 210, 2)]):
            pts = [(x, yy - amp * (1 + .2 * math.sin(lt)) * (.5 + .5 * math.sin(x / 170 + ph))) for x in range(0, W + 40, 40)]; d.polygon(pts + [(W, H), (0, H)], fill=al(mix(col, (30, 20, 40), .15 * j), 255))
        for i in range(22):
            rnd = random.Random(i); x = rnd.uniform(0, W) + 30 * math.sin(lt * 1.5 + i); y = ((lt * rnd.uniform(60, 140) + rnd.uniform(0, 900)) % 900) + 180; k = eo(lt / 1.5)
            circ(d, x, y, rnd.uniform(5, 11), al(rnd.choice([(255, 201, 60), (255, 150, 200), (79, 209, 197)]), 220 * k))
        # crowd fades, child gives painting to adult
        fade = 1 - eio((lt - .2) / 1.4)
        if fade > .02:
            for i in range(10): person(d, 60 + i * 110, base + 340, .6, al((66, 80, 108), 255 * fade)[:3] + (int(255 * fade),), sil=True)
        ax, cxk = CX - 190, CX + 190; give = eio((lt - 1.1) / 1.2)
        person(d, ax, base + 330, 1.35, (60, 70, 100, 255), arm=-.5 + .35 * give * 0, arm_len=130); hx = person(d, cxk, base + 330, .85, (255, 160, 70, 255), arm=math.pi + .5 - .55 * give, arm_len=125)
        px = hx[0] - 90 * give if hx else cxk; py = (hx[1] - 40) if hx else base
        d.rounded_rectangle([px - 70, py - 90, px + 70, py + 20], 8, fill=(250, 246, 238, 255)); [circ(d, px - 40 + i * 38, py - 55 + 20 * (i % 2), 18, al(c, 255)) for i, c in enumerate([(255, 120, 80), (255, 201, 60), (79, 209, 197)])]

    # ---------------- text ----------------
    def paste(s, im, x, y, a=255, sc=1.0, layer=None):
        if sc != 1: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        if a < 255: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: v * a // 255))
        (layer or s.cv).alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

    def headline(s, sc, lt, layer):
        lines = sc["headline"].split("\n"); y = s.sz["top"] + 105; gold = (255, 201, 60)
        for i in range(len(lines)):
            im = s.t[("h", sc["id"], i)]; k = eo((lt - .12 * i - .05) / .6); 
            if k <= 0: continue
            ly = y + im.height / 2 + i * im.height * .86 + (1 - k) * 70; scl = .9 + .1 * k
            if i % 2: g = s.glow(im, gold); s.paste(g, CX, ly, int(150 * k), scl, layer)
            s.paste(im, CX, ly, int(255 * k), scl, layer)
        if sc.get("sub"):
            im = s.t[("sub", sc["id"])]; h0 = s.t[("h", sc["id"], 0)].height; k = eo((lt - .7) / .5)
            s.paste(im, CX, y + len(lines) * h0 * .86 + h0 * .2 + im.height / 2 + 14 + (1 - k) * 24, int(235 * k), 1, layer)
        if sc.get("footer"):
            im = s.t[("f", sc["id"])]; s.paste(im, CX, H - s.sz["bottom"] + 120, int(255 * cl((lt - .9) / .5)), 1, layer)

    def captions(s, sc, lt, layer):
        words = sc["words"]; n = s.st["captions"]["words_per_line"]; gold = sc.get("gold", []); G, Wt = s.st["palette"]["caption_hl"], s.st["palette"]["text"]
        idx = max([i for i, w in enumerate(words) if w["s"] <= lt] or [0]); g = idx // n; grp = words[g * n:(g + 1) * n]
        if not grp: return
        def wi(w): return s.t[("w", w["w"], G if norm(w["w"]) in gold else Wt)]
        sp = s.st["font"]["caption_size"] * .28; maxw = W - 2 * s.sz["side"]; tot = sum(wi(w).width for w in grp) + sp * (len(grp) - 1); lines = [grp]
        if tot > maxw: h = (len(grp) + 1) // 2; lines = [grp[:h], grp[h:]]
        lh = max(wi(w).height for w in grp) * .85; y0 = H - s.sz["bottom"] - lh * len(lines) - 40
        for li, l in enumerate(lines):
            lw = sum(wi(w).width for w in l) + sp * (len(l) - 1); x = (W - lw) / 2
            for w in l:
                im = wi(w); on = w["s"] <= lt; cur = w is words[idx]; pop = back((lt - w["s"]) / .22) if cur else 1
                sc_ = (.85 + .27 * pop) if cur else 1.0; yy = y0 + li * lh + im.height / 2
                if cur and on: s.paste(s.glow(im, (255, 201, 60) if im is s.t[("w", w["w"], G)] else (255, 255, 255), 12, .6), x + im.width / 2, yy, 150, sc_, layer)
                s.paste(im, x + im.width / 2, yy - (6 * pop if cur else 0), 255 if on else 70, sc_, layer); x += im.width + sp

    # ---------------- frame ----------------
    def frame(s, sc, lt, gt):
        th = s.th[sc["theme"]]
        bg = Image.blend(s.bgs["warm"], s.bgs["cool"], eio(lt / sc["duration"])) if sc["visual"] == "canvas" else s.bgs[sc["theme"]]
        rgb = bg.copy().convert("RGBA"); rgb.alpha_composite(s.bokeh(sc, gt))
        art = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.art(ImageDraw.Draw(art), sc, lt, gt); art = s.cam(art, sc, lt)
        rgb.alpha_composite(art); out = rgb.convert("RGB"); out = ImageChops.screen(out, s.bloom(art).point(lambda v: int(v * .85)))
        s.cv = out.convert("RGBA"); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); s.headline(sc, lt, lay); s.captions(sc, lt, lay); s.cv.alpha_composite(lay)
        a = np.asarray(s.cv.convert("RGB")).astype(np.float32)
        pos = ((gt * .28) % 1.6) - .3; band = np.exp(-((s.u - pos) / .07) ** 2)[..., None] * 18; a += band * np.array([1, .85, .55], np.float32)
        a = a * s.vig + s.grain[int(gt * 30) % 5]
        fr = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(fr, "RGBA"); d.rounded_rectangle([90, 96, 990, 102], 3, fill=(255, 255, 255, 40)); d.rounded_rectangle([90, 96, 90 + 900 * gt / s.total, 102], 3, fill=(255, 201, 60, 230))
        return fr

    def transition(s, img, sc, lt, tr):
        if s.prev is None or lt >= tr or sc["id"] == 0: return img
        kind = sc.get("trans") or ["none", "flash", "wipe", "iris", "zoom", "iris"][sc["id"] % 6]; k = eio(lt / tr); prev = s.prev
        if kind == "iris":
            m = Image.new("L", (W, H), 0); r = 60 + 1500 * k; ImageDraw.Draw(m).ellipse([CX - r, CY - r, CX + r, CY + r], fill=255); m = m.filter(ImageFilter.GaussianBlur(6))
            o = Image.composite(img, prev, m); ImageDraw.Draw(o, "RGBA").ellipse([CX - r, CY - r, CX + r, CY + r], outline=(255, 214, 120, int(220 * (1 - k))), width=10); return o
        if kind == "wipe":
            x = int(-300 + (W + 700) * k); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (x + 250, 0), (x - 250, H), (0, H)], fill=255); m = m.filter(ImageFilter.GaussianBlur(4))
            o = Image.composite(img, prev, m); ImageDraw.Draw(o, "RGBA").line([(x + 250, 0), (x - 250, H)], fill=(255, 235, 170, int(230 * (1 - k * .6))), width=12); return o
        if kind in ("flash", "zoom"):
            z = 1 + .35 * k; pz = prev.resize((int(W * z), int(H * z)), Image.BILINEAR).crop((int(W * (z - 1) / 2), int(H * (z - 1) / 2), int(W * (z - 1) / 2) + W, int(H * (z - 1) / 2) + H))
            o = Image.blend(pz, img, k); fl = math.sin(math.pi * lt / tr) * (.55 if kind == "flash" else .25); return Image.blend(o, Image.new("RGB", (W, H), (255, 235, 190)), fl)
        return img

import scenes_night; scenes_night.install(R)

def seg(args):
    dr, i = args; dr = pathlib.Path(dr); st = json.loads((SK / "references/style.json").read_text(encoding="utf-8"))
    scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8")); r = R(st, scenes); fps = st["canvas"]["fps"]; tr = .55
    sc = scenes[i]; g = sum(x["duration"] for x in scenes[:i])
    if i > 0:
        pv = scenes[i - 1]; r.prev = r.frame(pv, pv["duration"] - .02, g - .02)
    (dr / "seg").mkdir(exist_ok=True); out = dr / "seg" / f"seg{i}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
                           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "fast", "-crf", "17", str(out)], stdin=subprocess.PIPE)
    for f in range(round(sc["duration"] * fps)):
        lt = f / fps; ff.stdin.write(r.transition(r.frame(sc, lt, g + lt), sc, lt, tr).tobytes())
    ff.stdin.close(); ff.wait(); return i

def main(dr):
    dr = pathlib.Path(dr); scenes = json.loads((dr / "scenes.json").read_text(encoding="utf-8"))
    if "--stills" in sys.argv:
        st = json.loads((SK / "references/style.json").read_text(encoding="utf-8")); r = R(st, scenes); (dr / "stills").mkdir(exist_ok=True); g = 0
        for sc in scenes:
            for t in (.3, sc["duration"] * .5, sc["duration"] * .9):
                r.frame(sc, t, g + t).resize((360, 640)).save(dr / "stills" / f"s{sc['id']}_{int(t*10)}.png")
            g += sc["duration"]
        return
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=6) as ex:
        for i in ex.map(seg, [(str(dr), i) for i in range(len(scenes))]): print("segment", i, "done", flush=True)
    (dr / "seg" / "list.txt").write_text("".join(f"file 'seg{i}.mp4'\n" for i in range(len(scenes))))
    audio = dr / "audio" / ("mix.wav" if (dr / "audio/mix.wav").exists() else "voice.wav"); out = dr / "reel.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(dr / "seg/list.txt"), "-i", str(audio), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", str(out)], check=True)
    print("->", out)

if __name__ == "__main__":
    main(sys.argv[1])

