"""Mithqal Studio — the faceless line character, coloured by the user's identity.
figure(p, ID, extra="", hand_extra="", back_extra="") → SVG <g id=p> standing at (0,0) = between the feet, facing RIGHT.
Joints (rotate with svgOrigin "0 0"): #p-ulegF #p-llegF #p-ulegB #p-llegB #p-uarmF #p-larmF #p-uarmB #p-larmB
#p-torsoR / #p-torsoBr (bend at the hip; front / back half), #p-head (at the neck), #p-skirt.
Height ≈ 320 units; scale it in the scene (1.0–1.5 for a hero, .6–.8 in the distance). Mirror with scale(-s s).
defs(ID) must be placed once in the page's <defs> (gradients, the shemagh pattern, the glow filter)."""


def _c(ID):
    ch = ID.get("character", {})
    return (ID["palette"]["ink"], ch.get("robe", "#ffffff"), ch.get("headwear", "kufi"), bool(ch.get("beard", False)),
            ID["palette"].get("blocks", ["#f4978e", "#7cc6e8", "#f6bd60", "#9ed9c3"]))


def _shade(hexc, k=.9):
    h = hexc.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * k), int(g * k), int(b * k))


def defs(ID):
    INK, ROBE, _, _, _ = _c(ID)
    sh = _shade(ROBE, .9)
    return (f'<linearGradient id="robeG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{sh}"/><stop offset=".45" stop-color="{ROBE}"/>'
            f'<stop offset="1" stop-color="{ROBE}"/></linearGradient>'
            f'<linearGradient id="robeS" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{sh}"/><stop offset="1" stop-color="{ROBE}"/></linearGradient>'
            f'<pattern id="shm" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="10" height="10" fill="#fff"/>'
            f'<rect width="10" height="3.4" fill="#c8323c"/><rect width="3.4" height="10" fill="#c8323c"/></pattern>'
            f'<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="0" stdDeviation="3" flood-color="#ffffff" flood-opacity=".5"/></filter>')


def figure(p, ID, extra="", hand_extra="", back_extra="", scale_head=1.0):
    INK, ROBE, HW, BEARD, EMB = _c(ID)
    SKIN = "#ffffff"                          # faceless, white like the line drawing
    sh = _shade(ROBE, .9)
    ow = 3.4

    def tube(x1, y1, x2, y2, w, col=ROBE):
        return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="{w + 2 * ow}"/>'
                f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{w}"/>'
                f'<line x1="{x1 - w * .22:.1f}" y1="{y1}" x2="{x2 - w * .22:.1f}" y2="{y2}" stroke="{_shade(col, .9)}" stroke-width="{w * .38:.1f}"/>')

    def limb(name, x, y, l1, l2, w, end, op=1.0, inner="", cuff=False, col=ROBE):
        c = (f'<rect x="{-w * .62:.1f}" y="{l2 - 12}" width="{w * 1.24:.1f}" height="9" rx="3" fill="{ROBE}" stroke="{INK}" stroke-width="2.6"/>' if cuff else "")
        return (f'<g transform="translate({x} {y})" opacity="{op}"><g id="{p}-u{name}">'
                f'<g transform="translate(0 {l1})"><g id="{p}-l{name}">{inner}{tube(0, 0, 0, l2, w * .9, col)}{c}{end}</g></g>'
                f'{tube(0, 0, 0, l1, w, col)}</g></g>')
    hand = (f'<path d="M-8 52 C -11 60, -7 68, 0 68 C 8 68, 11 60, 8 52 Z" fill="{SKIN}" stroke="{INK}" stroke-width="{ow * 1.3}" stroke-linejoin="round"/>'
            f'<path d="M7 55 q 6 2 5 8" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>')
    sandal = (f'<path d="M-9 70 C -9 76, -6 80, 2 80 L 24 80 C 28 80, 28 75, 22 73 L 4 69 Z" fill="#c98b6b" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
              f'<path d="M-6 80 L 26 80" stroke="#9c6448" stroke-width="4" stroke-linecap="round"/>')
    skirt = (f'<g id="{p}-skirt"><path d="M-24 -154 C -27 -110, -30 -70, -35 -36 C -12 -32, 12 -32, 35 -36 C 31 -80, 28 -120, 24 -154 Z" '
             f'fill="url(#robeG)" stroke="{INK}" stroke-width="{ow * 2}" stroke-linejoin="round"/>'
             f'<path d="M4 -150 C 5 -120, 6 -90, 8 -40 M-12 -120 C -14 -95, -17 -70, -20 -42" stroke="{INK}" stroke-width="2" opacity=".28" fill="none"/></g>')
    upper = (f'<path d="M-17 -246 C -27 -244, -29 -230, -28 -210 C -28 -185, -27 -165, -26 -146 L 26 -146 C 26 -170, 28 -195, 25 -222 C 23 -238, 18 -246, 10 -247 Z" '
             f'fill="url(#robeG)" stroke="{INK}" stroke-width="{ow * 2}" stroke-linejoin="round"/>'
             f'<path d="M-8 -246 C -3 -240, 9 -240, 13 -246" fill="none" stroke="{INK}" stroke-width="2.6"/>'
             + "".join(f'<circle cx="{21.2 + k * .3:.1f}" cy="{-230 + k * 11}" r="2.3" fill="{INK}" opacity=".7"/>' for k in range(3)))
    if HW == "kufi":
        head_w = (f'<path d="M-14 -306 C -12 -322, 24 -324, 27 -306 Z" fill="#ffffff" stroke="{INK}" stroke-width="3"/>'
                  + "".join(f'<circle class="{p}-emb" cx="{-9 + k * 5.6:.1f}" cy="{-308.5 + abs(k - 3.5) * .25:.1f}" r="1.9" fill="{EMB[k % len(EMB)]}"/>' for k in range(7))
                  + f'<path d="M-13 -306 L 26 -306" stroke="{INK}" stroke-width="2.4"/>')
        back_w = ""
    else:                                     # ghutra (white) / shemagh (red check): cloth over the head, draping behind, agal on top
        fill = "url(#shm)" if HW == "shemagh" else "#ffffff"
        back_w = (f'<path d="M-24 -300 C -26 -280, -34 -252, -44 -226 L -18 -222 C -14 -240, -10 -262, -6 -282 Z" fill="{fill}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>')
        head_w = (f'<path d="M-24 -296 C -24 -322, 32 -330, 36 -298 L 36 -290 C 22 -298, 2 -300, -12 -292 Z" fill="{fill}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
                  f'<path d="M-20 -306 C -4 -316, 20 -316, 33 -306" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
                  f'<path d="M-21 -299 C -4 -309, 20 -309, 34 -299" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>')
    beard_s = (f'<path d="M14 -276 C 26 -268, 33 -252, 26 -240 C 16 -230, 4 -238, 0 -262 Z" fill="#ffffff" stroke="{INK}" stroke-width="3"/>' if BEARD else "")
    hs = scale_head
    head = (f'<g transform="translate(3 -250)"><g id="{p}-head"><g transform="scale({hs}) translate(-3 250)">{back_w}{tube(2, -246, 4, -262, 16, SKIN)}'
            f'<path d="M6 -315 C 22 -315, 33 -304, 33 -292 L 37.5 -284 L 33 -280.5 C 33 -270, 26 -262, 12 -261 C -6 -261, -21 -272, -21 -288 C -21 -304, -9 -315, 6 -315 Z" '
            f'fill="{SKIN}" stroke="{INK}" stroke-width="{ow * 2}" stroke-linejoin="round"/>'
            f'<path d="M-13 -279 C -10 -270, -2 -265, 6 -264" fill="none" stroke="#e3eaf2" stroke-width="6" stroke-linecap="round"/>'
            f'{beard_s}{head_w}</g></g></g>')
    return f'''<g id="{p}"><g id="{p}-body" fill="none" stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">
      <g transform="translate(0 -150)"><g id="{p}-torsoBr"><g transform="translate(0 150)"><g id="{p}-torsoB">{back_extra}{limb("armB", 0, -232, 58, 56, 15, hand, .72, cuff=True)}</g></g></g></g>
      {limb("legB", 0, -150, 76, 74, 17, sandal, .72)}
      {limb("legF", 0, -150, 76, 74, 17, sandal)}
      {skirt}
      <g transform="translate(0 -150)"><g id="{p}-torsoR"><g transform="translate(0 150)"><g id="{p}-torso">
        {upper}{extra}{head}
        {limb("armF", 0, -232, 58, 56, 15, hand, 1.0, hand_extra, cuff=True)}
      </g></g></g></g>
    </g></g>'''


def character(p, ID, x, y, s=1.0, mirror=False, **kw):
    """Place a character (or nothing if the identity has no characters). Boys are smaller with a bigger head."""
    t = ID.get("character", {}).get("type", "man")
    if t == "none": return ""
    hs = 1.0
    if t == "boy": s *= .74; hs = 1.18
    sx = -s if mirror else s
    return (f'<g transform="translate({x} {y}) scale({sx} {s})"><ellipse rx="46" ry="8" fill="{ID["palette"]["ink"]}" opacity=".13"/>'
            + figure(p, ID, scale_head=hs, **kw) + '</g>')


# reference poses (degrees) — set with tl.to("#p-joint",{rotation:v,svgOrigin:"0 0"})
POSES = {
    "stand": {"uarmF": 0, "larmF": -8, "uarmB": 4, "larmB": -8},
    "dua": {"uarmF": -40, "larmF": -112, "uarmB": -36, "larmB": -106, "head": 14},     # back arm lags 3 frames
    "raise": {"uarmF": -150, "larmF": -10},
    "worry": {"torsoR": 6, "torsoBr": 6, "head": 12},
    "bow": {"torsoR": 12, "torsoBr": 12, "head": 24, "uarmF": -22, "larmF": -122},
    "point": {"uarmF": -105, "larmF": -14, "head": -8},
}
