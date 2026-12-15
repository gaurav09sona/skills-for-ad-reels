"""Mithqal Studio — the world behind the scenes, drawn from the identity.
world(ID) → dict(sky=<defs>, far=<svg>, mid=<svg>) ; ground line at y = GY (the caption plate's top edge).
The world spans x = -400 … 2600 so the camera can travel; keep the hero action around x 300–1800.
Kinds: courtyard (arches + tiles), desert (dunes + palms), rooftops (old city + minarets), garden (fountain + hedges)."""
import random

GY = 1150
X0, X1 = -400, 2600


def _p(ID):
    P = ID["palette"]; return P["ink"], P["blocks"], P


def zband(x0, x1, y, s, blocks, ink, off=0):
    return "".join(f'<path d="M{x} {y} l {s/2} {-s/2} l {s/2} {s/2} l {-s/2} {s/2} Z" fill="{blocks[(k + off) % len(blocks)]}" stroke="{ink}" stroke-width="1.6"/>'
                   for k, x in enumerate(range(int(x0), int(x1) - s, s + 4)))


def parch(x0, x1, top, y=GY):
    w = x1 - x0; m = (x0 + x1) / 2
    return f"M{x0} {y} L{x0} {top + w * .55:.0f} Q {x0} {top + w * .1:.0f} {m} {top} Q {x1} {top + w * .1:.0f} {x1} {top + w * .55:.0f} L{x1} {y} Z"


def tiles(ink, blocks, base, op=.55):
    return (f'<rect x="{X0}" y="{GY}" width="{X1 - X0}" height="1400" fill="{base}"/><line x1="{X0}" y1="{GY}" x2="{X1}" y2="{GY}" stroke="{ink}" stroke-width="4"/>'
            + "".join(f'<path d="M{x} {y} l 34 -34 l 34 34 l -34 34 Z" fill="{blocks[(i + j) % len(blocks)]}" stroke="{ink}" stroke-width="2" opacity="{op}"/>'
                      for j, y in enumerate(range(GY + 70, GY + 1100, 68)) for i, x in enumerate(range(X0 + 40 + (j % 2) * 34, X1, 68))))


def dome(x, base, w, col, ink, gold="#f2b230"):
    return (f'<path d="M{x - w/2} {base} L{x - w/2} {base - w*.5} Q {x - w/2} {base - w*1.0} {x} {base - w*1.12} Q {x + w/2} {base - w*1.0} {x + w/2} {base - w*.5} L{x + w/2} {base} Z" fill="{col}" stroke="{ink}" stroke-width="3.4"/>'
            f'<path d="M{x} {base - w*1.12} L{x} {base - w*1.3}" stroke="{ink}" stroke-width="4"/><circle cx="{x}" cy="{base - w*1.33}" r="8" fill="{gold}" stroke="{ink}" stroke-width="2.4"/>')


def minaret(x, base, h, col, top, ink, blocks):
    return (f'<rect x="{x - 32}" y="{base - h}" width="64" height="{h}" fill="{col}" stroke="{ink}" stroke-width="3.4"/>'
            f'<rect x="{x - 44}" y="{base - h*.62}" width="88" height="16" rx="5" fill="{top}" stroke="{ink}" stroke-width="3"/>'
            f'<path d="M{x - 40} {base - h} L {x + 40} {base - h} L {x} {base - h - 70} Z" fill="{top}" stroke="{ink}" stroke-width="3.4"/>'
            + zband(x - 28, x + 30, base - h + 30, 12, blocks, ink, 1))


def palm(x, base, s=1.0, ink="#233047"):
    leaves = "".join(f'<path d="M0 0 Q {dx*.5:.0f} {-40 + dy*.3:.0f} {dx} {dy}" stroke="#4f9a6a" stroke-width="16" fill="none" stroke-linecap="round"/>'
                     f'<path d="M0 0 Q {dx*.5:.0f} {-40 + dy*.3:.0f} {dx} {dy}" stroke="{ink}" stroke-width="2.4" fill="none" opacity=".6"/>'
                     for dx, dy in [(-130, 40), (-90, -40), (0, -70), (90, -40), (130, 40), (-50, 70), (60, 70)])
    return (f'<g transform="translate({x} {base}) scale({s})"><path d="M0 0 C 10 -120, -10 -240, 6 -380" stroke="#a7744f" stroke-width="22" fill="none" stroke-linecap="round"/>'
            f'<path d="M0 0 C 10 -120, -10 -240, 6 -380" stroke="{ink}" stroke-width="3" fill="none" opacity=".5"/><g transform="translate(6 -380)">{leaves}</g></g>')


def world(ID, seed=3):
    R = random.Random(seed)
    ink, B, P = _p(ID)
    kind = ID.get("world", "courtyard")
    night = ID.get("feeling") == "night"
    sky = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{P["bg_top"]}"/>'
           f'<stop offset=".6" stop-color="{P["bg_mid"]}"/><stop offset="1" stop-color="{P["bg_bottom"]}"/></linearGradient>')
    sun = (f'<g id="sun" transform="translate(860 260)"><circle r="150" fill="#fff3b0" opacity=".45"/>'
           f'<circle r="82" fill="#fff3b0" stroke="#f2b230" stroke-width="6"/></g>')
    if night:   # a crescent moon instead of the sun
        sun = (f'<g id="sun" transform="translate(860 260)"><circle r="140" fill="#fff6d6" opacity=".12"/>'
               f'<path d="M30 -78 A 82 82 0 1 0 30 78 A 64 64 0 1 1 30 -78 Z" fill="#fff6d6" stroke="#f2c14e" stroke-width="5"/></g>')
    clouds = "".join(f'<g class="cloud" data-dx="{R.choice([-1, 1]) * R.uniform(50, 110):.0f}"><g transform="translate({x} {y}) scale({s})">'
                     f'<path d="M-160 30 C -170 -20, -110 -50, -60 -30 C -40 -90, 60 -90, 80 -30 C 130 -50, 180 -10, 170 30 Z" fill="#ffffff" stroke="{ink}" stroke-width="3" opacity="{.35 if night else .95}"/></g></g>'
                     for x, y, s in [(160, 320, .8), (700, 140, .95), (1300, 260, .8), (1900, 160, .9), (-200, 120, .7)])
    stars = "".join(f'<circle class="star" cx="{R.uniform(-300, 2400):.0f}" cy="{R.uniform(-200, 700):.0f}" r="{R.uniform(1.5, 3.4):.1f}" fill="#fff6d6"/>' for _ in range(70)) if night else ""
    far = stars + sun + clouds
    top = GY - 330
    if kind == "courtyard":
        cols = [B[2], B[4], B[0], B[3], B[5], B[1]]
        mid = (dome(250, top, 230, B[2], ink) + minaret(1500, top, 330, B[4], B[1], ink, B) + dome(2150, top, 200, B[3], ink)
               + f'<rect x="{X0}" y="{top}" width="{X1 - X0}" height="{GY - top}" fill="{P["bg_bottom"]}" stroke="{ink}" stroke-width="3.6"/>'
               + zband(X0 + 6, X1 - 6, top + 20, 22, B, ink, 2)
               + "".join(f'<path d="{parch(x - 95, x + 95, top + 70)}" fill="{cols[i % 6]}" stroke="{ink}" stroke-width="3.4"/>'
                         f'<path d="{parch(x - 78, x + 78, top + 88)}" fill="#ffffff" opacity=".3"/>' for i, x in enumerate(range(X0 + 180, X1, 370)))
               + zband(X0 + 6, X1 - 6, GY - 50, 20, B, ink, 4))
        floor = tiles(ink, B, P["bg_bottom"])
    elif kind == "desert":
        dunes = "".join(f'<path d="M{X0} {GY - h} Q {X0 + 500 + k*130} {GY - h - 90} {X0 + 1100 + k*90} {GY - h - 20} T {X1} {GY - h - 40} L {X1} {GY} L {X0} {GY} Z" fill="{c}" stroke="{ink}" stroke-width="3"/>'
                        for k, (h, c) in enumerate([(230, B[4]), (140, B[1]), (60, B[0])]))
        mid = (dome(1700, GY - 210, 150, B[3], ink) + minaret(1860, GY - 210, 230, B[5], B[1], ink, B) + dunes
               + palm(150, GY, 1.05, ink) + palm(380, GY, .8, ink) + palm(2250, GY, 1.0, ink)
               + f'<path d="M900 {GY} L 980 {GY - 120} L 1060 {GY} Z" fill="{B[0]}" stroke="{ink}" stroke-width="3.4"/>')
        floor = (f'<rect x="{X0}" y="{GY}" width="{X1 - X0}" height="1400" fill="{P["bg_bottom"]}"/><line x1="{X0}" y1="{GY}" x2="{X1}" y2="{GY}" stroke="{ink}" stroke-width="4"/>'
                 + "".join(f'<path d="M{x} {y} q 40 -14 80 0 t 80 0" fill="none" stroke="{ink}" stroke-width="2.4" opacity=".22"/>' for y in range(GY + 60, GY + 1100, 70) for x in range(X0 + (y % 140), X1, 260)))
    elif kind == "rooftops":
        houses, x = "", X0
        while x < X1:
            w = R.choice([170, 220, 260]); h = R.choice([200, 260, 320]); c = R.choice(B)
            houses += (f'<rect x="{x}" y="{GY - h}" width="{w}" height="{h}" fill="{c}" stroke="{ink}" stroke-width="3.4"/>'
                       + "".join(f'<path d="{parch(x + 30 + k * 70, x + 70 + k * 70, GY - h + 50, GY - h + 130)}" fill="#fff6d6" stroke="{ink}" stroke-width="2.6"/>' for k in range(max(1, (w - 40) // 70))))
            x += w + R.choice([0, 20])
        mid = (dome(600, GY - 300, 210, B[2], ink) + minaret(1250, GY - 260, 420, B[4], B[1], ink, B) + dome(2000, GY - 280, 180, B[3], ink) + houses
               + f'<path d="M{X0} {GY - 360} Q 300 {GY - 300} 700 {GY - 350} T 1500 {GY - 340} T 2600 {GY - 350}" fill="none" stroke="{ink}" stroke-width="2.4"/>'
               + "".join(f'<circle cx="{x}" cy="{GY - 334 + 10 * ((x // 100) % 2)}" r="10" fill="{B[1]}" stroke="{ink}" stroke-width="2"/>' for x in range(X0 + 50, X1, 100)))
        floor = tiles(ink, B, P["bg_bottom"], .4)
    else:  # garden
        mid = (f'<rect x="{X0}" y="{GY - 170}" width="{X1 - X0}" height="170" rx="60" fill="#7fbf8f" stroke="{ink}" stroke-width="3.4"/>'
               + "".join(f'<path d="{parch(x - 110, x + 110, GY - 520, GY - 160)}" fill="none" stroke="{ink}" stroke-width="10"/>'
                         f'<path d="{parch(x - 110, x + 110, GY - 520, GY - 160)}" fill="none" stroke="{B[i % len(B)]}" stroke-width="5"/>' for i, x in enumerate(range(X0 + 300, X1, 600)))
               + f'<g transform="translate(1000 {GY})"><ellipse cx="0" cy="-30" rx="170" ry="40" fill="{B[2]}" stroke="{ink}" stroke-width="3.4"/>'
               f'<rect x="-22" y="-170" width="44" height="140" fill="{B[3]}" stroke="{ink}" stroke-width="3.4"/><ellipse cx="0" cy="-170" rx="80" ry="18" fill="{B[2]}" stroke="{ink}" stroke-width="3"/>'
               f'<path id="water" d="M0 -190 Q -60 -260 -110 -40 M0 -190 Q 60 -260 110 -40" fill="none" stroke="#9fd8ef" stroke-width="7" stroke-linecap="round"/></g>'
               + "".join(f'<circle cx="{R.uniform(X0, X1):.0f}" cy="{GY - R.uniform(60, 150):.0f}" r="9" fill="{R.choice(B)}" stroke="{ink}" stroke-width="2"/>' for _ in range(40)))
        floor = tiles(ink, B, P["bg_bottom"], .45)
    birds = "".join(f'<g class="bird" data-y="{R.uniform(250, 600):.0f}" data-x="{R.uniform(0, 600):.0f}"><path class="bw" d="M-22 0 Q -10 -14, 0 0 Q 10 -14, 22 0" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round"/></g>'
                    for _ in range(0 if night else 4))
    return {"sky": sky, "far": far, "mid": mid + floor + birds}
