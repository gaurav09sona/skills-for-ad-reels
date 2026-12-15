"""Mithqal Studio — motion helpers (the rules in references/motion.md, as code).
Every helper returns a GSAP JS string on the timeline `tl`; collect them in a list and paste into the page.

  WordClock      beat times from the speaker's words (never hand-typed seconds)
  EASE           easing tokens
  antic()        anticipation → action → settle
  follow()       overlap / follow-through along a chain of joints
  pop()          appear with squash & stretch (objects and symbols only — never characters)
  impact()       the key word lands: 2-frame punch, settle
  draw_on()      strokes draw themselves (paths need pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1")
  word_key()     caption key word: highlight colour + punch
  arc_kf()/fly() gravity-arc flight for anything that flies
  hitstop_warp() camera freezes 4 frames on a key word, then catches up
  blur_through() / fade_through() / leak()   calm scene transitions
  voice_env()    the speaker's loudness per frame → camera zoom + light breathe with the voice
  BeatSheet      the beat table, written before building
"""
import json, math, re

FPS = 30
F = 1 / FPS
EASE = {"settle": "back.out(1.6)", "soft": "back.out(1.15)", "antic": "power2.inOut", "whip": "expo.inOut",
        "impact": "power4.out", "breath": "sine.inOut", "fall": "power2.in", "rise": "power2.out", "drift": "sine.inOut"}
_strip = lambda w: re.sub(r"[ً-ْٰ…؟:،«»!“”.,﴿﴾]", "", w)
js = lambda v: json.dumps(v, ensure_ascii=False)


class WordClock:
    """PH = [{"start","end","text","en"}, ...] (final video times). Word time = proportional to letters inside the phrase."""
    def __init__(self, PH):
        self.words = []
        for i, ph in enumerate(PH):
            ws = ph["text"].split(); L = [len(_strip(w)) + 1 for w in ws]; tot = sum(L) or 1; acc = ph["start"]
            for w, l in zip(ws, L):
                self.words.append((w, round(acc, 3), i)); acc += (ph["end"] - ph["start"]) * .95 * l / tot

    def t(self, word, nth=1, offset=0.0):
        key, n = _strip(word), 0
        for w, t, _ in self.words:
            if _strip(w) == key or (len(key) > 2 and key in _strip(w)):
                n += 1
                if n == nth: return round(t + offset, 3)
        raise KeyError(f"word not in captions: {word!r} #{nth}")

    def phrase(self, i): return [t for _, t, k in self.words if k == i]


def antic(sel, prop, frm, to, t, dur=.5, amount=.14, ease=None, svg=True):
    wind = frm - (to - frm) * amount; a = t - dur * .3; so = ',svgOrigin:"0 0"' if svg else ""
    return (f'tl.fromTo({js(sel)},{{{prop}:{frm}{so}}},{{{prop}:{wind:.2f},duration:{dur * .3:.3f},ease:"{EASE["antic"]}",immediateRender:false{so}}},{a:.3f});'
            f'tl.to({js(sel)},{{{prop}:{to},duration:{dur * .7:.3f},ease:"{ease or EASE["settle"]}"{so}}},{t:.3f});')


def follow(chain, t, dur=.5, lag=2, svg=True):
    out, so = [], ',svgOrigin:"0 0"' if svg else ""
    for i, (sel, prop, frm, to) in enumerate(chain):
        out.append(f'tl.fromTo({js(sel)},{{{prop}:{frm}{so}}},{{{prop}:{to},duration:{dur + i * lag * F:.3f},ease:"back.out({1.3 + .35 * i:.2f})",immediateRender:false{so}}},{t + i * lag * F:.3f});')
    return "".join(out)


def pose(p, t, d, P, ease=None, lag_back=3):
    """Set a pose on character p: the back arm lags `lag_back` frames (never symmetric)."""
    out = []
    for k, v in P.items():
        lg = lag_back * F if k in ("uarmB", "larmB") else 0
        out.append(f'tl.to("#{p}-{k}",{{rotation:{v},svgOrigin:"0 0",duration:{d:.3f},ease:"{ease or EASE["settle"]}"}},{t + lg:.3f});')
    return "".join(out)


def pop(sel, t, s=1.0, origin="50% 50%", svg_origin=None):
    o = f'svgOrigin:"{svg_origin}",' if svg_origin else f'transformOrigin:"{origin}",'
    return (f'tl.set({js(sel)},{{opacity:1}},{t:.3f});'
            f'tl.fromTo({js(sel)},{{{o}scaleX:0,scaleY:0}},{{{o}scaleX:{.82 * s:.3f},scaleY:{1.22 * s:.3f},duration:{4 * F:.3f},ease:"power2.out",immediateRender:false}},{t:.3f});'
            f'tl.to({js(sel)},{{scaleX:{1.14 * s:.3f},scaleY:{.88 * s:.3f},duration:{3 * F:.3f},ease:"power1.inOut"}},{t + 4 * F:.3f});'
            f'tl.to({js(sel)},{{scaleX:{s},scaleY:{s},duration:.35,ease:"{EASE["settle"]}"}},{t + 7 * F:.3f});')


def impact(sel, t, size=.12, base=1.0, origin="50% 50%", svg_origin=None):
    o = f'svgOrigin:"{svg_origin}",' if svg_origin else f'transformOrigin:"{origin}",'
    return (f'tl.fromTo({js(sel)},{{{o}scaleX:{base},scaleY:{base}}},{{{o}scaleX:{base * (1 + size * 1.3):.3f},scaleY:{base * (1 + size * .6):.3f},duration:{2 * F:.3f},ease:"{EASE["impact"]}",immediateRender:false}},{t:.3f});'
            f'tl.to({js(sel)},{{scaleX:{base},scaleY:{base},duration:.4,ease:"elastic.out(1,.45)"}},{t + 5 * F:.3f});')


def draw_on(sel, t, dur=.6):
    return (f'tl.set({js(sel)},{{opacity:1}},{t:.3f});'
            f'tl.fromTo({js(sel)},{{strokeDashoffset:1.1}},{{strokeDashoffset:0,duration:{dur:.3f},ease:"power2.inOut",immediateRender:false}},{t:.3f});')


def word_key(sel, t, color):
    return (f'tl.to({js(sel)},{{color:"{color}",duration:{2 * F:.3f}}},{t:.3f});'
            f'tl.fromTo({js(sel)},{{scale:1}},{{scale:1.16,duration:{3 * F:.3f},ease:"power3.out",yoyo:true,repeat:1,immediateRender:false}},{t:.3f});')


def arc_kf(x0, y0, x1, y1, lift=180, n=14):
    top = min(y0, y1) - lift; kf = []
    for j in range(n + 1):
        u = j / n; uu = 1 - (1 - u) ** 1.35
        kf.append({"x": round(x0 + (x1 - x0) * uu, 1), "y": round((1 - uu) ** 2 * y0 + 2 * (1 - uu) * uu * (2 * top - (y0 + y1) / 2) + uu ** 2 * y1, 1)})
    return kf


def fly(sel, t, x0, y0, x1, y1, d=.7, lift=180, s0=1.0, s1=1.0):
    """Move along a gravity arc (absolute x/y of the element's transform), scaling s0→s1."""
    kf = arc_kf(x0, y0, x1, y1, lift); seg = d / (len(kf) - 1)
    fr = [{**p, "scale": round(s0 + (s1 - s0) * (j / (len(kf) - 1)) ** 1.6, 3), "duration": round(seg, 4), "ease": "none"} for j, p in enumerate(kf[1:], 1)]
    return f'tl.fromTo({js(sel)},{{x:{x0},y:{y0},scale:{s0}}},{{keyframes:{js(fr)},immediateRender:false}},{t:.3f});'


def hitstop_warp(stops, hold=4, catch=.25):
    h = hold * F
    def warp(t):
        for t0 in stops:
            if t0 <= t < t0 + h: return t0
            if t0 + h <= t < t0 + h + catch: return t0 + (t - t0 - h) * (h + catch) / catch
        return t
    return warp, [(t0, t0 + h + catch) for t0 in stops]


def loop_period(T, p):
    n = max(1, round(T / p)); return T / n


# ---------------------------------------------------------------- calm transitions (HyperFrames catalog recipes)
def blur_through(out_sel, in_sel, t):
    return (f'tl.to({js(out_sel)},{{filter:"blur(30px)",scale:1.08,duration:.5,ease:"power1.in"}},{t:.3f});'
            f'tl.to({js(out_sel)},{{opacity:0,duration:.3,ease:"power1.in"}},{t + .3:.3f});'
            f'tl.fromTo({js(in_sel)},{{opacity:0,filter:"blur(30px)",scale:1.06}},{{opacity:1,duration:.3,ease:"power1.out",immediateRender:false}},{t + .3:.3f});'
            f'tl.to({js(in_sel)},{{filter:"blur(0px)",scale:1,duration:.7,ease:"power1.out"}},{t + .3:.3f});')


def fade_through(out_sel, in_sel, t):
    """Bloom wash (needs the #wash layer from the template)."""
    return (f'tl.to({js(out_sel)},{{opacity:0,duration:.45,ease:"power2.inOut"}},{t:.3f});'
            f'tl.to("#wash",{{opacity:1,duration:.35,ease:"power2.inOut"}},{t:.3f});'
            f'tl.to("#wash",{{opacity:0,duration:.45,ease:"power2.inOut"}},{t + .35:.3f});'
            f'tl.fromTo({js(in_sel)},{{opacity:0}},{{opacity:1,duration:.55,ease:"power2.out",immediateRender:false}},{t + .35:.3f});')


def leak(t, d=1.5):
    """Organic light leak sweeping across (needs the #leak layer from the template)."""
    return (f'tl.fromTo("#leak",{{opacity:0}},{{opacity:.9,duration:{d * .24:.3f},ease:"sine.out",immediateRender:false}},{t + d * .08:.3f});'
            f'tl.to("#leak",{{opacity:.46,duration:{d * .2:.3f},ease:"sine.inOut"}},{t + d * .42:.3f});'
            f'tl.to("#leak",{{opacity:0,duration:{d * .26:.3f},ease:"sine.in"}},{t + d * .68:.3f});'
            f'tl.fromTo(".lk-a",{{xPercent:-20,scale:.92}},{{xPercent:18,scale:1.1,duration:{d:.3f},ease:"sine.inOut",immediateRender:false}},{t:.3f});'
            f'tl.fromTo(".lk-b",{{xPercent:20,yPercent:-8}},{{xPercent:-16,yPercent:8,duration:{d:.3f},ease:"sine.inOut",immediateRender:false}},{t:.3f});')


# ---------------------------------------------------------------- the speaker's voice drives the scene (subtly)
VOICE = {"zoom": .02, "light": .3}


def voice_env(wav, T, fps=FPS):
    import numpy as np
    from scipy.io import wavfile
    sr, x = wavfile.read(wav); x = x.astype(np.float32)
    if x.ndim == 2: x = x.mean(1)
    x /= (np.abs(x).max() + 1e-9)
    n = int(round(T * fps)) + 1; hop = int(sr / fps); env = np.zeros(n)
    for i in range(n):
        seg = x[i * hop:i * hop + 2 * hop]
        if len(seg): env[i] = np.sqrt((seg ** 2).mean())
    db = 20 * np.log10(env + 1e-5)
    lo = np.percentile(db[env > 1e-4], 15) if (env > 1e-4).any() else -60; hi = np.percentile(db, 97)
    e = np.clip((db - lo) / max(1e-6, hi - lo), 0, 1)
    ker = np.hanning(11); ker /= ker.sum(); e = np.convolve(e, ker, mode="same")
    fd = int(.4 * fps); e[:fd] *= np.linspace(0, 1, fd); e[-fd:] *= np.linspace(1, 0, fd)
    return [round(float(v), 3) for v in e]


def voice_at(env, t, fps=FPS):
    i = min(len(env) - 1, max(0, int(t * fps))); return env[i]


class BeatSheet:
    def __init__(self, concept, T): self.concept, self.T, self.beats = concept, T, []
    def beat(self, t, what, rule=""): self.beats.append((round(t, 3), what, rule)); return t
    def times(self): return [t for t, _, _ in sorted(self.beats)]
    def md(self):
        rows = "\n".join(f"| {t:6.2f} | {int(round(t * FPS)):4d} | {w} | {r} |" for t, w, r in sorted(self.beats))
        return f"**{self.concept}** — {self.T:g} s\n\n| t | frame | beat | rule |\n|---|---|---|---|\n{rows}\n"
