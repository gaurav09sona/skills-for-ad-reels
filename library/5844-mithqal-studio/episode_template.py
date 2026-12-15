#!/usr/bin/env python3
"""Mithqal Studio — episode generator TEMPLATE.  Copy to work/gen.py, edit the parts marked ✎, run:
    python3 work/gen.py mithqal-identity.json work/phrases.json proj/ --voice work/voice.wav
Writes proj/index.html (the episode), proj_cover/index.html (the cover) and proj/beats.txt (times to snapshot).

Already wired (don't rebuild): identity colours/fonts, the world, the moving camera (keyframes + drift + voice zoom + hit-stops),
foreground blur layer, light layer, lighting by meaning (day/dawn/sunset/night/dark), hand-drawn boil + paper grain + vignette,
word-by-word captions (Arabic + English) on their own plate, the hook (title + red command capsule) that leaves when the voice
starts and returns at the end, and the loop (last frame = first frame).

The example scenes below run for ANY clip (a man walks in, stops, a light rises on every key word, du'a with breathing light,
walks on) — replace them with scenes that tell THIS clip (references/scene-library.md)."""
import sys, os, json, math, re, random, argparse
HERE = os.path.dirname(os.path.abspath(__file__))
SK = os.environ.get("MS_SKILL", os.path.dirname(HERE))
sys.path.insert(0, os.path.join(SK, "scripts")); sys.path.insert(0, HERE)
from rig import figure, character, defs as rig_defs, POSES
from worlds import world, GY
from motion import (WordClock, BeatSheet, EASE, F, js, antic, follow, pose, pop, impact, draw_on, word_key, arc_kf, fly,
                    hitstop_warp, loop_period, blur_through, fade_through, leak, voice_env, voice_at, VOICE)

ap = argparse.ArgumentParser()
ap.add_argument("identity"); ap.add_argument("phrases"); ap.add_argument("proj"); ap.add_argument("--voice", default="work/voice.wav")
A = ap.parse_args()
ID = json.load(open(A.identity, encoding="utf-8")); PH = json.load(open(A.phrases, encoding="utf-8"))
P = ID["palette"]; INK, ACC, HI, B = P["ink"], P["accent"], P["highlight"], P["blocks"]
FONT = ID["fonts"]; ENG = ID.get("captions", {}).get("english", True)
import soundfile as sf
T = round(sf.info(A.voice).duration, 3)
R = random.Random(11)
def ease(u): u = min(1, max(0, u)); return .5 - .5 * math.cos(math.pi * u)
def darker(h, k=.78):
    h = h.lstrip("#"); return "#%02x%02x%02x" % tuple(int(int(h[i:i + 2], 16) * k) for i in (0, 2, 4))
KEYCOL = darker(HI, .8)
WC = WordClock(PH)

# ============================================================ ✎ 1. hook, type, key words, lighting
HOOK = {"title": "عنوان قصير في سطر واحد", "key": "واحد", "cta": "ابعتها لحد محتاجها"}   # ✎ title one line; cta = a command
TYPE = "موعظة"                                     # ✎ دعاء / قصة / تفسير / موعظة / أذكار (cover capsule)
KEYWORDS = []                                      # ✎ [("كلمة", nth), ...] — the hit words (2–6)
LIGHTS = [(0, "day")]                              # ✎ [(t, "day"|"dawn"|"sunset"|"night"|"dark"), ...] — change ON the turning word
FS = 1.45                                          # hero size

KW_T = [WC.t(w, n) for w, n in KEYWORDS]
CB = round(T - 1.15, 3)                            # back to the hook (wash), loop from here
first_word = PH[0]["start"]

# ============================================================ ✎ 2. beats (from words) — write before the scene code
BS = BeatSheet("a man walks in, stops; a light rises on every key word; du'a; walks on", T)
X0, V = 700, 70.0                                 # hook walk start, speed (world units / s)
W1E = round(max(1.2, first_word + .4), 3)         # the hook walk ends
MID = PH[len(PH) // 2]["start"]                   # du'a from the middle phrase
W2S = round(PH[-1]["start"], 3)                   # walks on in the last phrase
BS.beat(W1E, "stops, settles", "settle")
for t in KW_T: BS.beat(t, "a light orb pops above him and rises in an arc; caption key word", "impact")
BS.beat(MID, "du'a — hands rise (antic), trembling, palm light breathes with the voice", "anticipation")
BS.beat(W2S, "lowers hands, walks on", "follow")
BS.beat(CB, "wash back to the hook frame (loop)", "loop")
X1 = X0 + V * W1E
def m_x(t):
    if t <= W1E: return X0 + V * t
    if t >= CB: return X0 + V * (t - T)            # re-enters so that x(T) = x(0)
    if t < W2S: return X1
    return X1 + V * (t - W2S)

# ============================================================ ✎ 3. the scene's own SVG (world coordinates; ground = GY)
HERO = f'<g id="hpos">' + character("h", ID, 0, GY, FS) + '</g>'
ORBS = "".join(f'<g id="orb{i}" opacity="0"><circle r="26" fill="#fff6c8" opacity=".9"/><circle r="12" fill="{HI}" stroke="{INK}" stroke-width="2.6"/></g>' for i in range(len(KW_T)))
SCENE_SVG = ORBS + HERO                           # drawn inside the world (moves with the camera)
LIGHT_SVG = f'<circle id="palm" cx="0" cy="0" r="170" fill="url(#glowS)" opacity="0"/>'   # screen-blended light layer
LEAF = lambda x, y, r, c: f'<ellipse cx="{x}" cy="{y}" rx="74" ry="30" fill="{c}" stroke="{INK}" stroke-width="3" transform="rotate({r} {x} {y})"/>'
FRONT_SVG = "".join(LEAF(x + dx, 1760 + dy, r, "#6fa77f") for x in (620, 1500, 2350)   # leaves near the bottom edge, in front of the camera (blurred)
                    for dx, dy, r in ((0, 0, -30), (70, 60, 20), (-40, -70, -60), (110, 120, -10)))

# ============================================================ ✎ 4. camera keyframes (t, cx, cy, s) — always moving, first = last
HOOKCAM = (X0 + 120, 720, .9)
CAM = [(0, *HOOKCAM), (W1E, X1 + 110, 700, .92)]
for t in KW_T: CAM += [(t - .02, m_x(t) + 80, 640, .9), (t + .5, m_x(t) + 70, 600, .86)]
CAM += [(MID + .4, X1 + 60, 680, 1.02), (W2S, X1 + 80, 690, .98), (CB - .01, m_x(CB - .01) + 100, 700, .94), (CB, m_x(CB) + 120, 720, .9), (T, *HOOKCAM)]
CAM = sorted({round(c[0], 3): c for c in CAM}.values())
SHAKE = [(t, .25, 4) for t in KW_T]

# ============================================================ ✎ 5. scene JS (motion.py helpers; times from WC / BS)
J = []
J.append(pose("h", W1E, .35, {"uarmF": 0, "larmF": -8, "uarmB": 4, "larmB": -8, "ulegF": 0, "ulegB": 0, "llegF": 2, "llegB": 2}, EASE["soft"]))
J.append(antic("#h-head", "rotation", 0, -10, W1E + .3, .55, .2))
for i, t in enumerate(KW_T):
    x = m_x(t); J.append(f'tl.set("#orb{i}",{{x:{x + 30:.0f},y:{GY - 520}}},0);')
    J.append(pop(f"#orb{i}", t, 1.0, svg_origin="0 0"))
    J.append(fly(f"#orb{i}", t + .3, x + 30, GY - 520, x + 30 + R.choice([-1, 1]) * 260, GY - 1250, 1.6, 160, 1, .5))
    J.append(f'tl.to("#orb{i}",{{opacity:0,duration:.4}},{t + 1.6:.3f});')
J.append(f'tl.set("#palm",{{attr:{{cx:{X1 + 40},cy:{GY - 330}}}}},0);')
J.append(f'tl.to("#h-uarmF",{{rotation:-5,svgOrigin:"0 0",duration:.15,ease:"{EASE["antic"]}"}},{MID - .15:.3f});')
J.append(pose("h", MID, .55, POSES["dua"]))
J.append(f'tl.to("#palm",{{opacity:.45,duration:.5}},{MID + .2:.3f});')
TREM = [[round(k / 20, 3), round(-112 + 1.6 * math.sin(2 * math.pi * k / 4), 2)] for k in range(int((MID + .7) * 20), int((W2S - .2) * 20))]
J.append(f'{js(TREM)}.forEach(([t,a])=>{{tl.set("#h-larmF",{{rotation:a,svgOrigin:"0 0"}},t);tl.set("#h-larmB",{{rotation:a+6,svgOrigin:"0 0"}},t);}});')
J.append(pose("h", W2S - .2, .4, {"uarmF": -30, "larmF": -20, "uarmB": 4, "larmB": -10, "head": 0}, EASE["soft"]))
J.append(f'tl.to("#palm",{{opacity:0,duration:.4}},{W2S - .2:.3f});')
# loop resets under the wash
J.append(f'tl.set("#palm",{{opacity:0}},{CB + .3:.3f});')

# walking (per frame): hook walk, last walk, re-entry for the loop
def walk(ph, amp=1.0):
    s, c = math.sin(2 * math.pi * ph), math.cos(2 * math.pi * ph)
    return [-20 * s * amp, 20 * s * amp, 4 + 26 * max(0, c) * amp, 4 + 26 * max(0, -c) * amp, -14 * s * amp, 14 * s * amp, -4 * abs(c) * amp]
WALK = []
for k in range(int(T * 30) + 1):
    t = k / 30
    if t <= W1E or t >= CB or t >= W2S: WALK.append([round(t, 4), round(m_x(t), 1)] + [round(v, 2) for v in walk(t)])
STILL = [[round(W1E + .02, 3), round(X1, 1)]]

# ============================================================ wiring (normally no edits below)
os.makedirs(A.proj, exist_ok=True)
MSH = os.environ.get("MS_HOME", "")
for d in (A.proj, A.proj.rstrip("/") + "_cover"):
    os.makedirs(d, exist_ok=True)
    if MSH and not os.path.exists(os.path.join(d, "assets")):       # a real copy — the renderer does not follow symlinks
        import shutil; shutil.copytree(os.path.join(MSH, "assets"), os.path.join(d, "assets"))
W = world(ID)
ENV = voice_env(A.voice, T)
STOPS = KW_T[:4]
warp, HS = hitstop_warp(STOPS)
PER = loop_period(T, 7.0)
def cam_at(t):
    for (a, *X), (b, *Y) in zip(CAM, CAM[1:]):
        if a <= t <= b:
            if b - a <= .03: return list(Y)
            u = (t - a) / (b - a)
            u = u if (b <= W1E + .01 or a >= CB) else ease(u)
            return [X[i] + (Y[i] - X[i]) * u for i in range(3)]
    return list(CAM[-1][1:])
def row(cx, cy, s):
    mcx, mcy, ms = 540 + (cx - 540) * .45, 700 + (cy - 700) * .45, 1 + (s - 1) * .4
    return [round(540 - cx * s, 2), round(700 - cy * s, 2), round(s, 4), round(540 - mcx * ms, 2), round(700 - mcy * ms, 2), round(ms, 4),
            round(540 - cx * 1.38 * s * 1.1, 2), round(700 - cy * s * 1.1, 2), round(s * 1.1, 4)]
def cam_full(t):
    tw = warp(t); cx, cy, s = cam_at(tw); k_ = math.sin(math.pi * min(1, tw / T))
    s *= 1 + VOICE["zoom"] * voice_at(ENV, tw) + .012 * (1 - math.cos(2 * math.pi * tw / PER))
    cx += 8 * math.sin(tw * 1.1) * k_; cy += 6 * math.sin(tw * 1.6 + 1) * k_
    for a0, d0, amp in SHAKE:
        if a0 < tw < a0 + d0:
            a = math.sin(math.pi * (tw - a0) / d0); cx += amp * a * math.sin(tw * 61); cy += amp * .7 * a * math.sin(tw * 47 + 2)
    return row(cx, cy, s)
fine = lambda t: any(a - .05 <= t <= b + .05 for a, b in HS) or any(a0 <= t <= a0 + d0 for a0, d0, _ in SHAKE)
cam_s, t = [], 0.0
while t <= T + 1e-6:
    cam_s.append([round(t, 3)] + cam_full(t)); t = round(t + (F if fine(t) else .05), 4)
cam_s[0] = [0.0] + row(*HOOKCAM); cam_s[-1] = [T] + row(*HOOKCAM)

# lighting by meaning
LCOL = {"day": None, "dawn": "rgba(255,170,160,.22)", "sunset": "rgba(255,130,70,.30)", "night": "rgba(25,32,80,.58)", "dark": "rgba(55,62,92,.48)"}
LJ = []
cur = LIGHTS[0][1]
for i, (t0, nm) in enumerate(LIGHTS):
    for k, col in LCOL.items():
        if col is None: continue
        LJ.append(f'tl.to("#L_{k}",{{opacity:{1 if k == nm else 0},duration:{0.01 if i == 0 else 1.2},ease:"sine.inOut"}},{t0:.3f});')
    LJ.append(f'if (document.querySelector(".star")) tl.to(".star",{{opacity:{1 if nm == "night" else 0},duration:{0.01 if i == 0 else 1.2}}},{t0:.3f});')
if LIGHTS[-1][1] != LIGHTS[0][1]:               # come back to the first light before the loop
    for k, col in LCOL.items():
        if col: LJ.append(f'tl.set("#L_{k}",{{opacity:{1 if k == LIGHTS[0][1] else 0}}},{CB + .3:.3f});')
LIGHTDIVS = "".join(f'<div id="L_{k}" class="layer" style="background:{c};mix-blend-mode:multiply;opacity:0"></div>' for k, c in LCOL.items() if c)

# captions
strip = lambda w: re.sub(r"[ً-ْٰ…؟:،«»!“”.,﴿﴾]", "", w)
KEYSET = {}
for w, n in KEYWORDS: KEYSET.setdefault(strip(w), []).append(n)
CAPEND = PH[-1]["end"] + .6
caps, capdata, seen, KWS = [], [], {}, []
for i, ph in enumerate(PH):
    ws = [(w, t) for w, t, k in WC.words if k == i]
    a, b = ph["start"], ph["end"]
    nxt = PH[i + 1]["start"] if i + 1 < len(PH) else CAPEND
    out = min(nxt - .05, b + 1.0) if nxt - b > .8 else nxt - .05
    if i == len(PH) - 1: out = min(CAPEND, CB - .05)
    hw = []
    for w, t in ws:
        k = strip(w); seen[k] = seen.get(k, 0) + 1; wid = ""
        if k in KEYSET and seen[k] in KEYSET[k]: wid = f' id="kw{len(KWS)}"'; KWS.append(t)
        hw.append(f'<span class="w"{wid} data-t="{t}">{w}</span>')
    quran = "﴿" in ph["text"]
    en = f'<div class="en">{ph.get("en", "")}</div>' if ENG and ph.get("en") else ""
    caps.append(f'<div id="cap{i}" class="cap{" quran" if quran else ""}"><div class="ar">' + " ".join(hw) + f'</div>{en}</div>')
    capdata.append([round(max(0, a - .12), 3), round(out, 3)])
for i, t in enumerate(KWS): J.append(word_key(f"#kw{i}", t, KEYCOL))

hand = ID.get("style", {}).get("hand_drawn", True)
ht = HOOK["title"].replace(HOOK["key"], f'<b>{HOOK["key"]}</b>', 1) if HOOK.get("key") else HOOK["title"]
STYLE = f'''
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {P["bg_mid"]}; }}
#root {{ position: absolute; inset: 0; overflow: hidden; }}
.layer {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
#glowl {{ mix-blend-mode: screen; }}
#fgl {{ filter: blur(7px); opacity: .85; }}
#sunl {{ background: radial-gradient(ellipse at 78% 12%, rgba(255,244,200,.6), rgba(255,244,200,0) 55%); mix-blend-mode: soft-light; }}
#vig {{ background: radial-gradient(ellipse at 50% 42%, rgba(0,0,0,0) 58%, rgba(40,30,30,.26) 100%); }}
#paper {{ mix-blend-mode: multiply; }}
#wash {{ background: radial-gradient(circle at 50% 45%, #fdf6e3 0%, #fdf6e3 35%, rgba(253,246,227,0) 78%); opacity: 0; }}
#leak {{ position: absolute; inset: -16%; opacity: 0; mix-blend-mode: screen; }}
#leak div {{ position: absolute; inset: -20%; }}
.lk-a {{ background: radial-gradient(ellipse 52% 110% at 12% 58%, rgb(255 241 197 / 92%), transparent 45%), radial-gradient(ellipse 72% 120% at 24% 54%, rgb(255 190 90 / 70%), transparent 66%); filter: blur(28px); }}
.lk-b {{ background: radial-gradient(ellipse 58% 105% at 78% 34%, rgb(255 170 150 / 60%), transparent 76%); filter: blur(40px); }}
.star {{ opacity: 0; }}
#plate {{ position: absolute; left: 36px; right: 36px; top: 1150px; height: 236px; border-radius: 36px; background: rgba(255,255,255,.94); border: 3px solid {INK}; box-shadow: 0 8px 0 {INK}40; }}
#caps {{ position: absolute; left: 60px; right: 60px; top: 1160px; height: 216px; direction: rtl; }}
.cap {{ position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center; text-align: center; }}
.cap .ar {{ font: 800 48px/1.36 "{FONT["caption"]}", sans-serif; color: {INK}; }}
.cap .w {{ display: inline-block; }}
.cap .en {{ direction: ltr; margin-top: 6px; font: 600 26px/1.3 "{FONT["caption"]}", "Cairo", sans-serif; color: {darker(INK, 1.0)}b0; }}
.cap.quran .ar {{ font: 700 50px/1.5 "Amiri", serif; }}
#hook {{ position: absolute; left: 0; right: 0; top: 270px; text-align: center; direction: rtl; }}
#hook .h1 {{ font: {FONT.get("hook_weight", 700)} 84px/1.35 "{FONT["hook"]}", sans-serif; color: #fff; -webkit-text-stroke: 4px {INK}; paint-order: stroke fill;
  text-shadow: 0 9px 0 {INK}, 0 0 40px {HI}80; white-space: nowrap; }}
#hook .h1 b {{ color: {HI}; font-weight: inherit; }}
#hook .h2 {{ display: inline-block; margin-top: 16px; padding: 10px 42px; border: 3px solid {INK}; border-radius: 999px; background: {ACC};
  font: 800 42px/1.3 "{FONT["small"]}", sans-serif; color: #fff; box-shadow: 0 7px 0 {INK}; }}
#typecap {{ display: none; position: absolute; left: 0; right: 0; top: 1500px; text-align: center; direction: rtl; }}
#typecap span {{ display: inline-block; padding: 8px 44px; border: 3px solid {INK}; border-radius: 999px; background: {ID.get("type_colors", {}).get(TYPE, B[0])};
  font: 700 40px/1.3 "{FONT["small"]}", sans-serif; color: {INK}; box-shadow: 0 6px 0 {INK}; }}
'''
BOIL = ('<filter id="boil" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence id="boilT" type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="1" result="n"/>'
        '<feDisplacementMap in="SourceGraphic" in2="n" scale="3.2" xChannelSelector="R" yChannelSelector="G"/></filter>') if hand else ""
html = f'''<!doctype html>
<html lang="ar" data-resolution="portrait"><head><meta charset="UTF-8"/><meta name="viewport" content="width=1080, height=1920"/>
<link rel="stylesheet" href="assets/fonts.css"/><script src="assets/gsap.min.js"></script><style>{STYLE}</style></head>
<body><div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1920">
 <svg id="worldsvg" class="layer" viewBox="0 0 1080 1920" overflow="visible"><defs>{rig_defs(ID)}{W["sky"]}{BOIL}</defs>
  <rect x="-400" y="-400" width="1880" height="2720" fill="url(#sky)"/>
  <g id="far">{W["far"]}</g>
  <g id="cam"><g id="world" {'filter="url(#boil)"' if hand else ''}>{W["mid"]}{SCENE_SVG}</g></g></svg>
 <svg id="glowl" class="layer" viewBox="0 0 1080 1920" overflow="visible"><defs><radialGradient id="glowS"><stop offset="0" stop-color="#fff6c8" stop-opacity=".95"/>
   <stop offset=".45" stop-color="{HI}" stop-opacity=".4"/><stop offset="1" stop-color="{HI}" stop-opacity="0"/></radialGradient></defs><g id="cam2">{LIGHT_SVG}</g></svg>
 <svg id="fgl" class="layer" viewBox="0 0 1080 1920" overflow="visible"><g id="cam3">{FRONT_SVG}</g></svg>
 {LIGHTDIVS}
 <div id="sunl" class="layer"></div><div id="vig" class="layer"></div>
 {'<svg id="paper" class="layer" viewBox="0 0 1080 1920"><filter id="pf"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="3" seed="11"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1920" filter="url(#pf)" opacity=".08"/></svg>' if hand else ''}
 <div class="layer" style="overflow:hidden"><div id="leak"><div class="lk-a"></div><div class="lk-b"></div></div></div>
 <div id="wash" class="layer"></div>
 <div id="hook"><div class="h1">{ht}</div><div class="h2">{HOOK["cta"]}</div></div>
 <div id="typecap"><span>{TYPE}</span></div>
 <div id="plate"></div><div id="caps">{"".join(caps)}</div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
const T = {T}, CAM = {json.dumps(cam_s)}, CAPS = {json.dumps(capdata)}, WALK = {json.dumps(WALK)}, ENV = {json.dumps(ENV[::2])};
gsap.set(["#plate", ".cap", ".cap .w", ".cap .en"], {{ opacity: 0 }});
gsap.set(["#cam", "#cam2"], {{ svgOrigin: "0 0", x: CAM[0][1], y: CAM[0][2], scale: CAM[0][3] }});
gsap.set("#far", {{ svgOrigin: "0 0", x: CAM[0][4], y: CAM[0][5], scale: CAM[0][6] }});
gsap.set("#cam3", {{ svgOrigin: "0 0", x: CAM[0][7], y: CAM[0][8], scale: CAM[0][9] }});
for (let i = 1; i < CAM.length; i++) {{
  const [t, x, y, s, mx, my, ms, fx, fy, fs] = CAM[i], d = Math.max(.001, t - CAM[i - 1][0]);
  tl.to(["#cam", "#cam2"], {{ x, y, scale: s, duration: d, ease: "none" }}, CAM[i - 1][0]);
  tl.to("#far", {{ x: mx, y: my, scale: ms, duration: d, ease: "none" }}, CAM[i - 1][0]);
  tl.to("#cam3", {{ x: fx, y: fy, scale: fs, duration: d, ease: "none" }}, CAM[i - 1][0]);
}}
{'for (let k = 0; k * .1 < T; k++) tl.set("#boilT", { attr: { seed: 1 + (k % 4) } }, k * .1);' if hand else ''}
ENV.forEach((v, i) => tl.set("#sunl", {{ opacity: .55 + {VOICE["light"]} * v }}, i * 2 / 30));
document.querySelectorAll(".cloud").forEach((c) => tl.fromTo(c, {{ x: 0 }}, {{ x: +c.dataset.dx, duration: T / 2, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }}, 0));
document.querySelectorAll(".bird").forEach((b, i) => {{ const x0 = +b.dataset.x, y0 = +b.dataset.y;
  tl.fromTo(b, {{ x: -500 + x0, y: y0 }}, {{ x: 2600 + x0, y: y0 - 150, duration: 15, ease: "none", immediateRender: false }}, 1 + i * .4); }});
gsap.set(".bird", {{ x: -3000 }});
tl.fromTo(".bw", {{ scaleY: 1 }}, {{ scaleY: -.6, transformOrigin: "50% 100%", duration: .2, yoyo: true, repeat: {int(T / .2) - 1}, ease: "sine.inOut", immediateRender: false }}, 0);
const JW = ["#h-ulegF", "#h-ulegB", "#h-llegF", "#h-llegB", "#h-uarmF", "#h-uarmB"];
if (document.querySelector("#hpos")) {{
  gsap.set("#hpos", {{ x: WALK.length ? WALK[0][1] : 0 }});
  WALK.forEach(([t, x, ...a]) => {{ tl.set("#hpos", {{ x }}, t); JW.forEach((j, k) => tl.set(j, {{ rotation: a[k], svgOrigin: "0 0" }}, t)); }});
  {js(STILL)}.forEach(([t, x]) => tl.set("#hpos", {{ x }}, t));
}}
{"".join(LJ)}
tl.to("#plate", {{ opacity: 1, duration: .25 }}, {max(0, first_word - .3):.3f});
tl.to("#plate", {{ opacity: 0, duration: .3 }}, {min(CAPEND, CB):.3f});
tl.to("#hook", {{ opacity: 0, y: -30, duration: .3, ease: "power2.in" }}, {max(.05, first_word - .25):.3f});
tl.fromTo("#hook", {{ opacity: 0, y: -30 }}, {{ opacity: 1, y: 0, duration: .4, ease: "power2.out", immediateRender: false }}, {CB + .35:.3f});
tl.to("#wash", {{ opacity: 1, duration: .3, ease: "power2.inOut" }}, {CB - .05:.3f});
tl.to("#wash", {{ opacity: 0, duration: .45, ease: "power2.inOut" }}, {CB + .25:.3f});
{chr(10).join(J)}
CAPS.forEach(([a, out], i) => {{
  const c = document.getElementById("cap" + i);
  tl.fromTo(c, {{ opacity: 0 }}, {{ opacity: 1, duration: .1, immediateRender: false }}, a);
  c.querySelectorAll(".w").forEach((w) => tl.fromTo(w, {{ opacity: 0, y: 10, filter: "blur(6px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: .25, ease: "power2.out", immediateRender: false }}, +w.dataset.t));
  const en = c.querySelector(".en"); if (en) tl.fromTo(en, {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: .3, immediateRender: false }}, a + .1);
  tl.to(c, {{ opacity: 0, duration: .18 }}, out - .18);
}});
tl.set({{}}, {{}}, T);
window.__timelines["main"] = tl;
</script></body></html>'''
open(os.path.join(A.proj, "index.html"), "w", encoding="utf-8").write(html)
cover = html.replace("</style>", "#plate,#caps,#wash,#leak{display:none!important} #hook{opacity:1!important;transform:none!important} #typecap{display:block}</style>", 1)
open(os.path.join(A.proj.rstrip("/") + "_cover", "index.html"), "w", encoding="utf-8").write(cover)
beats = sorted(set([0.0] + [round(b, 2) for b in BS.times()] + [round(T - .02, 2)]))
open(os.path.join(A.proj, "beats.txt"), "w").write(",".join(f"{b:.2f}" for b in beats if 0 <= b < T))
print(BS.md()); print(f"T={T}s  CB={CB}  keywords={KW_T}  → {A.proj}/index.html")
