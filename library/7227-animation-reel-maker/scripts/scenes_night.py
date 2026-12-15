"""Night / remembrance visuals (diya, together, care, soul, stars, lamps). install(R) attaches them as R.a_<name>."""
import math, random
import numpy as np
from render_reel_prims import *

def install(R):
    def flame(s, d, x, y, sz, t, ph=0, col=(255, 160, 50)):
        fl = 1 + .08 * math.sin(t * 9 + ph) + .05 * math.sin(t * 15 + ph * 2); sw = 10 * sz / 60 * math.sin(t * 4 + ph)
        for m, c in [(1.0, col), (.68, (255, 205, 90)), (.38, (255, 245, 210))]:
            pts = [(x + m * sz * .5 * math.sin(u) * math.sin(u / 2) + sw * (1 + math.cos(u)) / 2 * m, y - m * sz * fl * math.cos(u) + (1 - m) * sz * .35) for u in np.linspace(0, 6.2832, 40)]
            d.polygon(pts, fill=al(c, 255))
    def bowl(s, d, x, y, sz):
        d.pieslice([x - sz, y - sz * .45, x + sz, y + sz * .75], 0, 180, fill=(176, 92, 40, 255)); d.ellipse([x - sz, y - sz * .55, x + sz, y - sz * .2], fill=(214, 128, 60, 255)); d.ellipse([x - sz * .7, y - sz * .5, x + sz * .7, y - sz * .26], fill=(110, 56, 24, 255))
    def sky(s, d, lt, n=50, seed=2):
        rnd = random.Random(seed)
        for i in range(n):
            x, y, r = rnd.uniform(40, W - 40), rnd.uniform(240, CY + 300), rnd.uniform(2, 5); circ(d, x, y, r, al((255, 245, 220), 120 + 120 * abs(math.sin(lt * 1.5 + i))))
    def ground(d, y0, y1):
        d.polygon([(0, y0), (360, y0 - 60), (760, y0 - 20), (W, y1), (W, H), (0, H)], fill=(10, 13, 26, 255))
    def a_diya(s, d, sc, lt, gt):
        cx, cy = CX, CY + 60; k = eo(lt / 1.2)
        for i, r in enumerate((460, 340, 230)): circ(d, cx, cy - 120, r * (.9 + .1 * math.sin(lt * 6 + i)), al((255, 170, 70), 22 + i * 10))
        if lt > 1.6: person(d, cx, cy + 420, 2.3, al((255, 225, 170), 38 * eo((lt - 1.6) / 1.5)), sil=True)
        s.bowl(d, cx, cy, 190); s.flame(d, cx, cy - 80, 150 * k, lt)
        rnd = random.Random(5)
        for i in range(24):
            t = (lt * rnd.uniform(.25, .6) + rnd.random()) % 1; x = cx + rnd.uniform(-130, 130) + 40 * math.sin(t * 6 + i); y = cy - 160 - t * 620; circ(d, x, y, rnd.uniform(3, 8), al((255, 200, 110), 220 * (1 - t)))
    def a_together(s, d, sc, lt, gt):
        s.sky(d, lt); circ(d, CX, CY - 100, 210, al((240, 236, 255), 40)); circ(d, CX, CY - 100, 150, al((248, 244, 255), 235)); ground(d, CY + 420, CY + 330)
        k = eo((lt - .8) / 1.4); pu = .5 + .5 * math.sin(lt * 3)
        for i, r in enumerate((300, 220, 150)): circ(d, CX + 170, CY + 190, r * k, al((255, 200, 120), 18 + 8 * i + 10 * pu))
        person(d, CX - 150, CY + 390, 1.25, (30, 40, 68, 255), sil=True, arm=.25, arm_len=135)
        if k > 0: person(d, CX + 170, CY + 390, 1.25, al((255, 222, 165), 150 * k), sil=True, arm=math.pi - .25, arm_len=135)
        for i in range(10):
            t = (lt * .35 + i / 10) % 1; heart(d, CX + 20 + 90 * math.sin(t * 7 + i), CY + 150 - t * 520, 22, al((255, 190, 120), 230 * (1 - t) * k))
    def a_care(s, d, sc, lt, gt):
        s.sky(d, lt, 36, 9); ground(d, CY + 440, CY + 400); pu = .5 + .5 * math.sin(lt * 3)
        circ(d, CX, CY + 40, 330 + 20 * pu, al((255, 170, 90), 26)); circ(d, CX, CY + 40, 210, al((255, 190, 110), 34))
        person(d, CX - 130, CY + 420, 1.4, (255, 176, 90, 255), arm=.3, arm_len=150); person(d, CX + 120, CY + 420, .85, (255, 215, 150, 255), arm=math.pi - .1, arm_len=120)
        for i in range(12):
            t = (lt * .3 + i / 12) % 1; x = CX - 260 + (i * 97) % 520 + 30 * math.sin(t * 6 + i); heart(d, x, CY + 280 - t * 620, 20 + 14 * (i % 3), al((255, 150, 120) if i % 2 else (255, 210, 130), 235 * (1 - t) * eo(lt / .8)))
        k = eo((lt - 1.2) / 1.5)
        for i in range(5):
            a = i * 1.26 + lt * .4; x = CX + 380 * math.cos(a) * k; y = CY - 250 + 130 * math.sin(a) * k; circ(d, x, y, 32 * k, al((255, 200, 120), 200)); heart(d, x, y, 18 * k, al((255, 120, 110), 255))
    def a_soul(s, d, sc, lt, gt):
        cx, cy = CX, CY + 20; pu = .5 + .5 * math.sin(lt * 3); gold = (255, 215, 120)
        for i, r in enumerate((470, 360, 270)): circ(d, cx, cy, r + 14 * pu, al(gold, 14 + 10 * i))
        circ(d, cx, cy, 120 + 8 * pu, al((255, 248, 225), 255)); circ(d, cx, cy, 78, al((255, 215, 140), 255))
        for i in range(12):
            a = lt * .6 + i * math.pi / 6; d.arc([cx - 250, cy - 250, cx + 250, cy + 250], math.degrees(a), math.degrees(a) + 16, fill=al(gold, 230), width=8)
        for i, kind in enumerate(("blade", "flame", "water", "wind")):
            u = (lt * .42 + i * .25) % 1; ang = [math.pi, -math.pi / 2, 0, math.pi / 2][i]
            if u < .55: r = 760 - (760 - 285) * eio(u / .55); a_ = 255
            else: v = (u - .55) / .45; r = 285 + 260 * eo(v); a_ = 255 * (1 - v)
            x, y = cx + r * math.cos(ang), cy + r * math.sin(ang); dx, dy = -math.cos(ang), -math.sin(ang)
            if kind == "blade": d.polygon([(x + dx * 70, y + dy * 70), (x - dy * 14 - dx * 60, y + dx * 14 - dy * 60), (x + dy * 14 - dx * 60, y - dx * 14 - dy * 60)], fill=al((200, 210, 225), a_))
            elif kind == "flame": s.flame(d, x, y + 40, 70, lt, i, (255, 110, 40))
            elif kind == "water":
                for j in range(3): d.ellipse([x - 14 + (j - 1) * 34, y - 20 - j % 2 * 24, x + 14 + (j - 1) * 34, y + 20 - j % 2 * 24], fill=al((110, 180, 255), a_))
            else:
                for j in range(3): d.arc([x - 70 + j * 10, y - 68 + j * 28, x + 50, y - 20 + j * 28], 200, 350, fill=al((190, 230, 235), a_), width=7)
            if .55 <= u < .75:
                rr = 30 + (u - .55) * 900; px, py = cx + 270 * math.cos(ang), cy + 270 * math.sin(ang); d.ellipse([px - rr, py - rr, px + rr, py + rr], outline=al(gold, 220 * (1 - (u - .55) / .2)), width=5)
    def a_stars(s, d, sc, lt, gt):
        s.sky(d, lt, 70, 4); cx, cy = CX, CY - 20; sz = 330
        pts = [(cx + sz * math.sin(t) ** 3, cy - sz * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in np.linspace(0, 6.2832, 15)[:-1]]; n = len(pts)
        for i in range(n):
            b = pts[(i + 1) % n]; k = eo((lt - .3 - (i + 1) * .22 + .3) / .5)
            if k > 0: d.line([pts[i], (pts[i][0] + (b[0] - pts[i][0]) * k, pts[i][1] + (b[1] - pts[i][1]) * k)], fill=al((255, 225, 160), 150), width=4)
        for i, (x, y) in enumerate(pts):
            a = eo((lt - .3 - i * .22) / .5)
            if a > 0: circ(d, x, y, 46 * a, al((255, 215, 130), 55)); star(d, x, y, 24 * a * (1 + .15 * math.sin(lt * 4 + i)), al((255, 245, 215), 255))
        gl = eio((lt - 3.3) / 2.5)
        if gl > 0: heart(d, cx, cy + 20, sz * 1.0, al((255, 190, 110), 95 * gl))
        ground(d, CY + 460, CY + 390); person(d, CX - 260, CY + 450, .95, (22, 28, 48, 255), sil=True)
    def a_lamps(s, d, sc, lt, gt):
        s.sky(d, lt, 30, 6)
        for r in range(3):
            for c in range(4):
                x = 170 + c * 247 + (r % 2) * 62; y = CY - 20 + r * 215; tl = math.hypot(x - CX, y - (CY + 20)) * .0028 + .2
                s.bowl(d, x, y, 66); k = eo((lt - tl) / .5)
                if k > 0: circ(d, x, y - 60, 150 * k, al((255, 170, 70), 30)); s.flame(d, x, y - 24, 52 * k, lt, c + r * 3)
        pu = .5 + .5 * math.sin(lt * 3); k = eo((lt - 2.5) / 1.5)
        if k > 0: circ(d, CX, CY + 195, 330 * k * (1 + .03 * pu), al((255, 190, 100), 26))
    for f in (flame, bowl, sky, a_diya, a_together, a_care, a_soul, a_stars, a_lamps): setattr(R, f.__name__, f)
