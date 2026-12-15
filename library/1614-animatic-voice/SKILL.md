---
name: "animatic-voice"
description: "Make an animatic-style explainer video with synthetic voiceover from a paper, essay or concept: rough-ink boards, captions, unhurried pacing. Use for 'animatic', 'animatic + voice', or a narrated sketch video."
---

# Animatic + Voice

Turns a source (a paper, an essay, a concept the user describes) into a narrated video in animatic style: rough ink drawings on paper that draw themselves on, one idea per board, a caption under the board, and a synthetic voice reading the captions with room to look.

The output is one MP4 (1920x1080, 30 fps, with audio).

## What "animatic style" means here

This is a look, not a production document. A real animatic carries reference furniture for the team that will turn it into finished animation. Leave all of that out, because nobody is converting this into anything:

- no timecode or running clock
- no scene numbers or scene codes ("SC 07"), no board counter or progress ticks
- no camera notes ("PUSH IN", "HOLD"), no "V.O." label
- no slates, no "rough boards" or "end of boards" cards

What is on screen: the paper, one framed board, the drawing, and the caption below it. Open with a plain title card and close with a plain credit card naming the source.

A useful side effect: with no clock on screen, boards are independent files. Changing one board never forces a re-render of the others.

## Pacing: the part that goes wrong

The drawings are dense, and a viewer needs time to take each one in. The natural instinct when timing animation in code is about twice too fast, and narration timed to speech alone is too fast as well. So:

- Write scene timings at instinctive speed ("nominal" time). `build.py` plays every board at half that speed (`SLOW = 2.0`).
- The picture sets the pace and the voice is laid into it, one sentence at a time.
- Every sentence is followed by silence: at least `PAUSE` (2 s), and usually more, because each caption's spare time is shared equally after its sentences.
- If a caption's sentences do not fit its window with those pauses, the board holds longer. Never speed up the voice or the drawing to make things fit.

Expect roughly half the running time to be silence. That is the intended result, not slack to trim.

## Workflow

If a video-making skill is listed in the session, load it first; its rendering rules apply. Aim for one full render.

1. **Read the whole source.** Note its one central claim, its worked example if it has one, and what it argues against.
2. **Storyboard** (see "Writing the boards"). Usually 8 to 16 boards.
3. **Set up.** Work in a new directory of its own, not inside the user's repository: the build writes `vo/` and `out/` beside the scripts. Check that `ffmpeg` and `curl` are on the PATH, then `pip install skia-python kokoro-onnx soundfile` (in a virtual environment if the system Python refuses the install) and run `python3 -c "import skia"`. On headless Linux that import fails for want of `libEGL.so.1` until the system package `libegl1` is installed. Say what is missing and stop if a dependency cannot be installed. Write `kit.py` and `build.py` exactly as given below, then write `scenes.py` for this source.
4. **Proof before rendering.** For every board, draw its busiest moment at full size and look at it: `python3 build.py proof <scene#> <nominal_t> proof.png`. Fix collisions now (labels sitting on lines, text crossing a border, two labels overlapping). This costs seconds; a re-render costs minutes.
5. **Voice.** `python3 build.py voice` synthesizes one clip per sentence and prints each caption's window. Lines marked "held longer to fit" are boards that grew to make room for their sentences; that is fine. If one window is far longer than its neighbours, split that caption in two and give each half its own reveals.
6. **Render.** `python3 build.py scenes` renders every board, several at a time, then `python3 build.py finish <name>.mp4`. (`python3 build.py scene <scene#>` renders one board.)
7. **Check the finished file.** Pull four to six frames from the MP4 at varied times and look at them. Confirm video and audio durations match. Note the minimum and median silence that `finish` prints.
8. **Deliver** the MP4 and report: running time, number of boards, the pause figures, and that the voice is synthetic and has not been listened to, so pronunciation is unverified.

## Writing the boards

- **One idea per board.** If a board needs two different drawings, it is two boards.
- **Give the worked example the most time.** Most sources have one passage with real motion in it (an algorithm running, a process unfolding). Animate it for real: compute the trace in code, assert the final result, and drive the drawing from the computed steps. Everything else is mostly static structure appearing piece by piece.
- **Captions are the narration.** Two or three captions per board, one or two short sentences each, at most about 30 words (three lines). Write them in your own words; do not quote the source at length. A caption starts at a nominal time `t0` and lasts until the next one. Each board's first caption starts at 0, because the board's clock begins at its first caption.
- **Nominal timing.** Allow 4 to 6 nominal seconds per caption. Reveal one element at a time with `ramp`, about 0.5 to 0.8 nominal seconds apart.
- **Reveal each element inside the caption that talks about it.** Each caption's stretch of nominal time is stretched as a unit to fill its window, so anything timed between a caption's `t0` and the next caption's `t0` stays in step with that caption's voice. An element that appears during the wrong caption will be seen before or after it is mentioned.
- **Fixed colour meanings.** Ink for the neutral drawing, plus two accents that mean the same thing on every board (for example blue for what is public or offered, red for what is hidden, wrong or changing). Never use an accent decoratively.
- **Check every on-screen claim against the source.** Anything that comes from outside the source (a date the document does not state, what happened afterwards) is either labelled on screen as an added note or left out.
- **Text sizes** in panel coordinates (1700 x 740): small notes 22 to 26, labels 28 to 34, key terms 38 to 56, title 92. Leave 40 px clear of the panel edge.
- **`SAY`** maps whole written words or phrases to spoken forms for anything the voice would mangle: identifiers with underscores, acronyms, version numbers (`'Polish_gen': 'Polish gen'`, `'SIMULA 67': 'Simula sixty-seven'`).

## Voice notes

- The voice is Kokoro, run locally through `kokoro-onnx`. `build.py voice` downloads the two model files (about 350 MB) from the project's GitHub release into `~/tts_model` on first use. Tell the user before that first download, and where the files go.
- Default voice `af_heart` at speed 0.92. Others worth offering: `am_michael`, `bm_george`, `bf_emma`. Changing voice or speed changes sentence lengths, so rerun `voice` and re-render.
- If the model cannot be downloaded, say so plainly and ask whether a silent cut is wanted. `python3 build.py voice --silent` plans the same windows from reading time without the model, and `finish` then writes the picture with no sound track. Do not substitute a different voice engine without saying.
- The session cannot hear the track. Sync is verified by measurement only. Say this when delivering.

## Changing a finished video

- Caption wording or `SAY` changed: rerun `voice`, re-render the boards it lists under "boards to re-render", then `finish`.
- One board's drawing changed: re-render that board, then `finish`.
- Slower overall: raise `PAUSE` (more silence) or `SLOW` (slower drawing), rerun `voice`, re-render.

## kit.py

```python
"""kit.py: rough-ink drawing on paper. Scenes draw in panel coordinates (PW x PH)."""
import math, os, random, subprocess
import numpy as np, skia

W, H, FPS = 1920, 1080, 30
PX, PY, PW, PH = 110, 70, 1700, 740
PAPER, BOARD, INK = (236, 230, 216), (247, 243, 233), (27, 26, 23)
GRAPH, PALE, RED, BLUE = (112, 106, 95), (198, 190, 172), (196, 62, 40), (40, 88, 140)


def _tf(name, pattern):
    p = '/usr/share/texmf/fonts/opentype/public/lm/' + name
    if not os.path.exists(p):
        try:
            p = subprocess.run(['fc-match', '-f', '%{file}', pattern], capture_output=True, text=True).stdout
        except FileNotFoundError:     # no fontconfig (usual on macOS and Windows)
            p = ''
    if p and os.path.exists(p):
        return skia.Typeface.MakeFromFile(p)
    family, _, weight = pattern.partition(':')
    style = {'bold': skia.FontStyle.Bold(), 'italic': skia.FontStyle.Italic()}.get(weight, skia.FontStyle.Normal())
    return skia.Typeface.MakeFromName({'serif': 'Times New Roman', 'monospace': 'Courier New'}[family], style)


T_MONO, T_MONOB = _tf('lmmono10-regular.otf', 'monospace'), _tf('lmmonolt10-bold.otf', 'monospace:bold')
T_ROM, T_ROMI = _tf('lmroman10-regular.otf', 'serif'), _tf('lmroman10-italic.otf', 'serif:italic')
T_ROMB, T_CAPS = _tf('lmroman10-bold.otf', 'serif:bold'), _tf('lmromancaps10-regular.otf', 'serif')
_fc = {}


def F(tf, size):
    k = (id(tf), round(size, 1))
    if k not in _fc:
        _fc[k] = skia.Font(tf, size)
        _fc[k].setSubpixel(True)
    return _fc[k]


def col(c, a=1.0):
    return skia.Color(c[0], c[1], c[2], int(max(0.0, min(1.0, a)) * 255))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ramp(t, a, b):
    """0 before a, 1 after b, smooth between. The basic timing tool: alpha or draw-on progress."""
    x = clamp((t - a) / (b - a)) if b > a else float(t >= a)
    return x * x * (3 - 2 * x)


def lerp(a, b, u):
    return a + (b - a) * u


def rr_pts(x, y, w, h, r, step=30):
    r, pts = min(r, w / 2, h / 2), []

    def seg(x0, y0, x1, y1):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        pts.extend((x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n))

    def arc(cx, cy, a0):
        pts.extend((cx + r * math.cos(a0 + math.pi / 8 * i), cy + r * math.sin(a0 + math.pi / 8 * i)) for i in range(4))
    seg(x + r, y, x + w - r, y); arc(x + w - r, y + r, -math.pi / 2)
    seg(x + w, y + r, x + w, y + h - r); arc(x + w - r, y + h - r, 0)
    seg(x + w - r, y + h, x + r, y + h); arc(x + r, y + h - r, math.pi / 2)
    seg(x, y + h - r, x, y + r); arc(x + r, y + r, math.pi)
    return pts


def ell_pts(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi):
    n = max(10, int((rx + ry) * abs(a1 - a0) / 52))
    m = n if abs(a1 - a0) >= 2 * math.pi - 1e-6 else n + 1
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / n), cy + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(m)]


def mkpath(pts, closed=False, smooth=True):
    p, n = skia.Path(), len(pts)
    p.moveTo(*pts[0])
    if not smooth or n < 3:
        for q in pts[1:]:
            p.lineTo(*q)
    else:
        P = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
        for i in range(n if closed else n - 1):
            a, b, c, d = P(i - 1), P(i), P(i + 1), P(i + 2)
            p.cubicTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1])
    if closed:
        p.close()
    return p


class G:
    """One frame's drawing context. Every stroke wobbles, and the wobble re-seeds every 6 frames (line boil).
    Common arguments: p = draw-on progress 0..1, a = opacity 0..1."""

    def __init__(s, c, si, fr):
        s.c, s.si, s.boil, s.n = c, si, fr // 6, 0

    def _r(s):
        s.n += 1
        return random.Random((s.si * 1000003) ^ (s.n * 7919) ^ (s.boil * 104729))

    def stroke(s, color, w, a=1.0, dash=None):
        p = skia.Paint(AntiAlias=True, Color=col(color, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                       StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
        return p

    def fillp(s, color, a=1.0):
        return skia.Paint(AntiAlias=True, Color=col(color, a), Style=skia.Paint.kFill_Style)

    def poly(s, pts, color=INK, w=3.2, closed=False, p=1.0, a=1.0, fill=None, amp=1.3, smooth=True, dash=None):
        r = s._r()
        if p <= 0 or a <= 0:
            return
        jp = [(x + r.uniform(-amp, amp), y + r.uniform(-amp, amp)) for x, y in pts]
        if fill is not None:
            s.c.drawPath(mkpath(jp, True, smooth), s.fillp(fill, a))
        if p < 1:
            seq = jp + [jp[0]] if closed else jp
            k = p * (len(seq) - 1)
            i = int(k)
            sub = seq[:i + 1]
            if i + 1 < len(seq):
                sub.append((lerp(seq[i][0], seq[i + 1][0], k - i), lerp(seq[i][1], seq[i + 1][1], k - i)))
            if len(sub) > 1:
                s.c.drawPath(mkpath(sub, False, smooth), s.stroke(color, w, a, dash))
        else:
            s.c.drawPath(mkpath(jp, closed, smooth), s.stroke(color, w, a, dash))

    def line(s, x0, y0, x1, y1, color=INK, w=3.2, p=1.0, a=1.0, amp=1.3, dash=None):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 70) + 1)
        s.poly([(lerp(x0, x1, i / n), lerp(y0, y1, i / n)) for i in range(n + 1)], color, w, False, p, a, amp=amp, dash=dash)

    def box(s, x, y, w, h, color=INK, lw=3.2, p=1.0, a=1.0, fill=None, over=6, dash=None):
        """Four separate strokes that overshoot the corners, as a hand would."""
        if fill is not None and a > 0 and p > 0:
            s.c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), s.fillp(fill, a * clamp(p * 2)))
        o = over
        for i, q in enumerate([(x - o, y, x + w + o, y), (x + w, y - o, x + w, y + h + o),
                               (x + w + o, y + h, x - o, y + h), (x, y + h + o, x, y - o)]):
            s.line(*q, color, lw, clamp(p * 4 - i), a, dash=dash)

    def ellipse(s, cx, cy, rx, ry, color=INK, w=3.2, p=1.0, a=1.0, fill=None):
        s.poly(ell_pts(cx, cy, rx, ry), color, w, True, p, a, fill=fill)

    def arrow(s, x0, y0, x1, y1, color=INK, w=3.2, p=1.0, a=1.0, head=18):
        s.line(x0, y0, x1, y1, color, w, p, a)
        ang = math.atan2(y1 - y0, x1 - x0)
        for d in (0.45, -0.45):
            s.line(x1, y1, x1 - head * math.cos(ang + d), y1 - head * math.sin(ang + d), color, w, 1, a if p >= .98 else 0, amp=.6)

    def check(s, x, y, size=26, color=BLUE, p=1.0, a=1.0):
        s.poly([(x - size * .5, y), (x - size * .12, y + size * .42), (x + size * .6, y - size * .5)], color, 4.5, False, p, a, smooth=False, amp=.8)

    def cross(s, x, y, size=26, color=RED, a=1.0, w=4.5):
        s.line(x - size / 2, y - size / 2, x + size / 2, y + size / 2, color, w, 1, a, amp=.8)
        s.line(x + size / 2, y - size / 2, x - size / 2, y + size / 2, color, w, 1, a, amp=.8)

    def text(s, txt, x, y, size=28, tf=T_MONO, color=INK, align='l', a=1.0, p=1.0):
        """y is the baseline. p < 1 types the text on; alignment uses the full string so it does not drift."""
        if a <= 0 or not txt:
            return
        f = F(tf, size)
        wd = f.measureText(txt)
        x -= wd / 2 if align == 'c' else wd if align == 'r' else 0
        k = int(clamp(p) * len(txt) + 1e-6)
        if k:
            s.c.drawString(txt[:k], x, y, f, s.fillp(color, a))

    def hatch(s, path, color=PALE, sp=13, w=1.5, a=1.0):
        b = path.getBounds()
        s.c.save()
        s.c.clipPath(path, doAntiAlias=True)
        x = b.left() - b.height()
        while a > 0 and x < b.right():
            s.c.drawLine(x, b.bottom(), x + b.height(), b.top(), s.stroke(color, w, a))
            x += sp
        s.c.restore()

    def capsule(s, cx, cy, w, h, name='', color=INK, a=1.0, p=1.0, size=30, r=None, hatch=True, dash=None):
        """A sealed thing: hatched rounded body, name on a plaque. Use for anything whose inside is hidden."""
        pts = rr_pts(cx - w / 2, cy - h / 2, w, h, min(h / 2, 34) if r is None else r)
        if a > 0 and p > 0:
            clean = mkpath(pts, True)
            s.c.drawPath(clean, s.fillp(BOARD, a * clamp(p * 2)))
            if hatch:
                s.hatch(clean, a=a * clamp(p * 2 - .6))
        s.poly(pts, color, 3.4, True, p, a, dash=dash)
        if name and a > 0 and p > .5:
            wd, aa = F(T_MONO, size).measureText(name), a * clamp(p * 2 - 1)
            s.c.drawRect(skia.Rect.MakeXYWH(cx - wd / 2 - 10, cy - size * .62, wd + 20, size * 1.2), s.fillp(BOARD, aa))
            s.text(name, cx, cy + size * .3, size, T_MONO, color, 'c', aa)


def make_paper():
    n = np.random.default_rng(7).normal(0, 3.2, (H, W, 1))
    yy, xx = np.mgrid[0:H, 0:W]
    v = ((xx / W - .5) ** 2 + (yy / H - .5) ** 2)[..., None] * 26
    rgb = np.clip(np.array(PAPER)[None, None, :] + n - v, 0, 255).astype(np.uint8)
    return skia.Image.fromarray(np.ascontiguousarray(np.dstack([rgb, np.full((H, W), 255, np.uint8)])), colorType=skia.kRGBA_8888_ColorType)


def wrap(txt, font, maxw):
    lines, cur = [], ''
    for word in txt.split():
        trial = (cur + ' ' + word).strip()
        if font.measureText(trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    return lines + [cur] if cur else lines
```

## build.py

```python
#!/usr/bin/env python3
"""build.py proof <scene#> <nominal_t> <out.png> | voice [--silent] | scenes | scene <scene#> | finish <out.mp4>"""
import json, os, re, subprocess, sys
import numpy as np, skia, soundfile as sf
from kit import *
from scenes import SCENES, SAY

SLOW = 2.0     # picture runs at 1/SLOW of the nominal timings written in scenes.py
LEAD = 0.5     # seconds between a caption appearing and its first sentence
PAUSE = 2.0    # minimum silence after every sentence
WPS = 2.5      # words per second assumed when planning a silent cut
ABBR = {'dr', 'mr', 'mrs', 'ms', 'prof', 'st', 'vs', 'etc', 'e.g', 'i.e', 'cf', 'fig', 'vol', 'u.s', 'u.k'}
VOICE, SPEED, SR = 'af_heart', 0.92, 24000
MODEL = os.path.expanduser('~/tts_model')
URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
ENC = ['-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-video_track_timescale', '15360']


def sentences(text):
    """Split after . ! ? but not after an abbreviation (Dr., U.S.) or a single initial (A. Author)."""
    out, cur = [], ''
    for part in re.split(r'(?<=[.!?])\s+', text.strip()):
        cur = (cur + ' ' + part).strip()
        last = cur.split()[-1][:-1].lower() if cur.endswith('.') else ''
        if last in ABBR or (len(last) == 1 and last.isalpha()):
            continue
        out.append(cur)
        cur = ''
    return out + ([cur] if cur else [])


def spoken(sent):
    """Apply SAY to whole words only, so 'ADT' does not rewrite 'BADTASTE'."""
    for a, b in SAY.items():
        sent = re.sub(r'(?<![A-Za-z0-9_])' + re.escape(a) + r'(?![A-Za-z0-9_])', lambda m: b, sent)
    return sent


def voice(silent=False):
    """One clip per sentence, then a window per caption: long enough for the picture at 1/SLOW AND for
    its sentences with PAUSE after each. Spare time is shared equally after the sentences.
    With --silent no model is loaded and no sound is made: each sentence is given its reading time."""
    os.makedirs('vo', exist_ok=True)
    if not silent:
        os.makedirs(MODEL, exist_ok=True)
        for f in ('kokoro-v1.0.onnx', 'voices-v1.0.bin'):
            dst = os.path.join(MODEL, f)
            if not os.path.exists(dst):     # download under another name, so a cut-off download is not taken for the model
                subprocess.run(['curl', '-sfL', '-o', dst + '.part', URL + f], check=True)
                os.replace(dst + '.part', dst)
        from kokoro_onnx import Kokoro
        k = Kokoro(os.path.join(MODEL, 'kokoro-v1.0.onnx'), os.path.join(MODEL, 'voices-v1.0.bin'))
    try:
        old = json.load(open('vo/plan.json'))['scenes']
    except (OSError, ValueError, KeyError):
        old = []
    plan, start = [], 0
    for si, sc in enumerate(SCENES):
        assert sc['caps'][0][0] == 0, 'scene %d: the first caption must start at 0' % (si + 1)
        segs = []
        for ci, (t0, text) in enumerate(sc['caps']):
            t1 = sc['caps'][ci + 1][0] if ci + 1 < len(sc['caps']) else sc['dur']
            clips = []
            for j, sent in enumerate(sentences(text)):
                if silent:
                    clips.append([None, len(sent.split()) / WPS])
                    continue
                x, sr = k.create(spoken(sent), voice=VOICE, speed=SPEED, lang='en-us')
                assert sr == SR
                nz = np.nonzero(np.abs(x) > .004)[0]
                x = x[max(0, nz[0] - 240): nz[-1] + 480]
                fn = 'vo/%02d_%d_%d.wav' % (si + 1, ci, j)
                sf.write(fn, x, SR)
                clips.append([fn, len(x) / SR])
            speech = sum(d for _, d in clips)
            frames = int(round(max(SLOW * (t1 - t0), LEAD + speech + PAUSE * len(clips)) * FPS))
            gap = (frames / FPS - LEAD - speech) / max(1, len(clips))
            segs.append(dict(t0=t0, t1=t1, frames=frames, gap=gap, clips=clips))
            print('scene %d caption %d: window %.1fs, %d sentence(s), %.1fs after each%s' % (
                si + 1, ci, frames / FPS, len(clips), gap, '  (held longer to fit)' if frames / FPS > SLOW * (t1 - t0) + .05 else ''))
        n = sum(g['frames'] for g in segs)
        plan.append(dict(start=start, frames=n, segs=segs, caps=[list(c) for c in sc['caps']]))
        start += n
    json.dump(dict(total=start, silent=silent, scenes=plan), open('vo/plan.json', 'w'))
    print('running time %.1fs%s' % (start / FPS, '  (silent cut)' if silent else ''))
    # a board's picture depends on its caption text and its windows: list the boards this run has made stale
    look = lambda p: (p.get('caps'), [g['frames'] for g in p['segs']])
    stale = [i + 1 for i, p in enumerate(plan) if i >= len(old) or look(old[i]) != look(p)]
    print('boards to re-render: %s' % (' '.join(map(str, stale)) or 'none'))


def scene_time(segs, fr):
    """Real frame -> nominal scene time. Each caption's stretch of animation fills its window."""
    f0 = 0
    for g in segs:
        if fr < f0 + g['frames'] or g is segs[-1]:
            return lerp(g['t0'], g['t1'], min(1.0, (fr - f0) / g['frames']))
        f0 += g['frames']


def draw(surface, paper, si, fr, t):
    c, sc = surface.getCanvas(), SCENES[si]
    c.drawImage(paper, 0, 0)
    c.drawRect(skia.Rect.MakeXYWH(PX, PY, PW, PH), skia.Paint(Color=col(BOARD)))
    c.save()
    c.clipRect(skia.Rect.MakeXYWH(PX, PY, PW, PH), True)
    c.translate(PX, PY)
    scale, dx, dy = sc.get('cam', lambda u: (1.0, 0.0, 0.0))(t / sc['dur'])
    c.translate(PW / 2 + dx, PH / 2 + dy)
    c.scale(scale, scale)
    c.translate(-PW / 2, -PH / 2)
    sc['fn'](G(c, si + 1, fr), t, sc['dur'])
    c.restore()
    g = G(c, 900 + si, fr)
    g.box(PX, PY, PW, PH, INK, 4.2, over=10)
    g.box(PX - 7, PY - 7, PW + 14, PH + 14, GRAPH, 1.6, over=14)
    cap, ct = '', 0
    for t0, s in sc['caps']:
        if t >= t0:
            cap, ct = s, t0
    f = F(T_ROM, 42)
    for i, ln in enumerate(wrap(cap, f, PW - 120)):
        g.text(ln, PX + 60, PY + PH + 76 + i * 52, 42, T_ROM, INK, 'l', ramp(t, ct, ct + .3))


def main():
    cmd = sys.argv[1]
    if cmd == 'voice':
        return voice('--silent' in sys.argv)
    if cmd == 'scenes':     # every board, one process each, as many at a time as there are cores
        from concurrent.futures import ThreadPoolExecutor
        run = lambda i: subprocess.run([sys.executable, sys.argv[0], 'scene', str(i + 1)]).returncode
        with ThreadPoolExecutor(os.cpu_count() or 2) as pool:
            sys.exit(1 if any(pool.map(run, range(len(SCENES)))) else 0)
    surface, paper = skia.Surface(W, H), make_paper()
    if cmd == 'proof':
        si, t = int(sys.argv[2]) - 1, float(sys.argv[3])
        draw(surface, paper, si, int(t * FPS * SLOW), t)
        return surface.makeImageSnapshot().save(sys.argv[4], skia.kPNG)
    plan = json.load(open('vo/plan.json'))
    os.makedirs('out', exist_ok=True)
    if cmd == 'scene':
        si = int(sys.argv[2]) - 1
        sp = plan['scenes'][si]
        tmp, fin = 'out/s%02d.tmp.mp4' % (si + 1), 'out/s%02d.mp4' % (si + 1)
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', '%dx%d' % (W, H),
                               '-r', str(FPS), '-i', '-'] + ENC + [tmp], stdin=subprocess.PIPE)
        for fr in range(sp['frames']):
            draw(surface, paper, si, fr, scene_time(sp['segs'], fr))
            ff.stdin.write(surface.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
        ff.stdin.close()
        if ff.wait():
            sys.exit(1)
        os.replace(tmp, fin)     # a stopped render leaves only the .tmp name
        print('ok', fin)
    elif cmd == 'finish':
        open('out/list.txt', 'w').write(''.join("file 's%02d.mp4'\n" % (i + 1) for i in range(len(SCENES))))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/list.txt', '-c', 'copy', 'out/picture.mp4'], check=True)
        if plan.get('silent'):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'out/picture.mp4', '-c', 'copy', '-movflags', '+faststart', sys.argv[2]], check=True)
            return print('%s: %.1fs, silent cut, no sound track' % (sys.argv[2], plan['total'] / FPS))
        spf = SR // FPS
        track, gaps = np.zeros(plan['total'] * spf, np.float32), []
        for sp in plan['scenes']:
            f = sp['start']
            for g in sp['segs']:
                t = f / FPS + LEAD
                for fn, d in g['clips']:
                    x, _ = sf.read(fn, dtype='float32')
                    a = int(round(t * SR))
                    track[a:a + len(x)] += x
                    t += d + g['gap']
                    gaps.append(g['gap'])
                f += g['frames']
        sf.write('vo/track.wav', track * (.89 / float(np.abs(track).max())), SR, subtype='PCM_16')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', 'out/picture.mp4', '-i', 'vo/track.wav', '-map', '0:v', '-map', '1:a',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', sys.argv[2]], check=True)
        print('%s: %.1fs, %d sentences, silence after a sentence min %.2fs median %.2fs' % (
            sys.argv[2], plan['total'] / FPS, len(gaps), min(gaps), sorted(gaps)[len(gaps) // 2]))


if __name__ == '__main__':
    main()
```

## scenes.py (the shape to follow)

Each scene is a function `fn(g, t, d)` that draws the whole board for nominal time `t` (`d` is the board's nominal length). It is called once per frame, so everything is a function of `t`: use `ramp(t, start, end)` as draw-on progress (`p=`) or opacity (`a=`). `SCENES` lists the boards in order; `cam` is optional and returns `(scale, dx, dy)` for a slow push or pan.

```python
"""scenes.py: the boards. Timings here are NOMINAL (brisk); build.py plays them at half speed or slower."""
from kit import *

SAY = {'ADT': 'A D T'}     # written form -> spoken form, for identifiers and acronyms the voice would mangle


def title(g, t, d):
    g.text('WHAT A STACK HIDES', PW / 2, 330, 92, T_CAPS, INK, 'c', p=ramp(t, .3, 1.6))
    g.line(380, 372, 1320, 372, INK, 3.4, ramp(t, 1.4, 2.2))
    g.text('after a paper by A. Author, 1974', PW / 2, 440, 40, T_ROM, GRAPH, 'c', ramp(t, 2.0, 2.6))


def sealed(g, t, d):
    g.capsule(850, 330, 440, 220, 'stack', INK, 1, ramp(t, .2, 1.6), size=56)       # outline draws on
    for i, (nm, x) in enumerate([('push', 700), ('pop', 850), ('top', 1000)]):
        t0 = 2.0 + i * .8                                                            # one reveal at a time
        g.line(x, 220, x, 140, BLUE, 3.6, ramp(t, t0, t0 + .45))
        g.text(nm, x, 118, 38, T_MONO, BLUE, 'c', ramp(t, t0 + .3, t0 + .6))
    g.text('tp = 2', 850, 560, 36, T_MONO, RED, 'c', ramp(t, 5.4, 5.9))              # arrives with caption 2
    g.cross(850, 548, 150, RED, ramp(t, 6.4, 6.7), 7)


SCENES = [
    dict(dur=4.0, fn=title, caps=[(0, 'A stack, and what it keeps to itself.')]),
    dict(dur=8.0, fn=sealed, cam=lambda u: (lerp(1.0, 1.05, u), 0, 0),
         caps=[(0, 'From outside there are three operations. Nothing else is visible.'),
               (5.0, 'The index inside is not yours to touch.')]),
]
```

Notes on drawing:

- Draw order is paint order. Draw connecting lines before the shapes they join, so the shapes cover the line ends.
- For a moving object, compute its position from `t` with `lerp` and `ramp`, and draw it last.
- For a stepped process, derive the step index and the fraction within the step from `t`, show the state before the step for the first half and after it for the second, and move one highlighted item between them.
- `capsule` is for sealed things, `box` for open ones. A filled ink `box` with paper-coloured text reads as a black box.
- Keep camera moves small (scale within 1.0 to 1.07, pans within about 25 px). They exist to keep a still board alive, not to direct attention.