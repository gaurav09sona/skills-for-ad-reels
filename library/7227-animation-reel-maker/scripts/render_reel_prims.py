import math, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
CX, CY = W / 2, 900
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

