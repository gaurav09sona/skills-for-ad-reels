#!/usr/bin/env python3
"""Timing sheet for the Text Animation Skill (CapCut). Usage:
python plan_animation.py "*Brands* to motion // Motion Designer // Freelance" --w 1080 --h 1920 --fps 30 [--ay 0.58]
Pin a phrase start with ' :2.5' at the end. Widths are estimates (Inter) - verify in CapCut."""
import argparse, re

R = dict(ax=.50, ay=.58, maxW=.84, fSingle=.36, fTwo=.54, fLong=.84, emMin=.05, emMax=.105, trk=-.03,
         popS=1.40, popSd=.27, pop=1.06, popD=.17, rise=.54, riseD=.37, fade0=.13, stag=.233,
         zoom0=.49, zoomD=.40, wipeDelay=.067, wipeD=.33, padX=.20, boxH=.92, tailGap=.13, alone=.64,
         rcDelay=.07, rcD=.57, tailStart=.10, typ=.035, dwell=.067, dwellTail=.085, slow=.25,
         sweepGap=.03, clear=.13, skip=4, beatGap=.10, phraseGap=.30, t0=.4)

def w_em(t, wt=800):
    k = .60 if wt >= 800 else .57
    s = 0
    for c in t:
        s += .26 if c == ' ' else .70 if c.isupper() else .30 if c in "ilj.,'!:;" else .88 if c in 'mwMW' else k
    return s + R['trk'] * len(t)

def em_px(total_em, fill, W):
    return max(R['emMin'] * W, min(R['emMax'] * W, fill * W / total_em))

def hops(n, start, type_end=None, dwell=None):
    dwell = dwell or R['dwell']; out = []; t = start
    for _ in range(n):
        out.append(round(t, 3)); t += R['slow'] if (type_end is not None and t >= type_end) else dwell
    return out, t

def pick(n, first_skip):
    idx = list(range(n))[1 if first_skip else 0:]
    return [i for j, i in enumerate(idx) if j % R['skip'] != R['skip'] - 1 or j == len(idx) - 1]

def split(s):
    w = s.split(); ki = next((i for i, x in enumerate(w) if x.startswith('*')), -1); b = []
    clean = lambda l: [x.replace('*', '') for x in l]
    if ki < 0: return [('single' if len(w) == 1 else 'accumulate', clean(w))]
    if ki > 0: b.append(('single' if ki == 1 else 'accumulate', clean(w[:ki])))
    b.append(('keyword', clean(w[ki:])))
    return b

def plan_beat(kind, words, W, H):
    cx, cy = R['ax'] * W, R['ay'] * H; o = dict(type=kind, text=' '.join(words))
    if kind == 'single':
        w = words[0]; em = em_px(w_em(w), R['fSingle'], W); short = len(w) <= 2
        o.update(font='Inter ExtraBold 800', px=round(em), width_pct=round(w_em(w) * em / W * 100), center=(round(cx), round(cy)),
                 scale_kf=[(0, R['popS'] if short else R['pop']), (R['popSd'] if short else R['popD'], 1)], ease='out', dur=R['popSd'] if short else R['popD'])
    elif kind == 'accumulate':
        tot = w_em(' '.join(words)); n = len(words)
        em = em_px(tot, min(R['maxW'], R['fTwo'] + .15 * max(0, n - 2)), W)
        letters = [i for i, c in enumerate(' '.join(words)) if c != ' ']
        t = (n - 1) * R['stag'] + R['riseD'] + R['sweepGap']; sel = pick(len(letters), True)
        hs, end = hops(len(sel), t)
        o.update(font='Inter ExtraBold 800', px=round(em), center=(round(cx), round(cy)), line_height_px=round(1.05 * em),
                 words=[dict(word=w, start=round(i * R['stag'], 3), rise_from_px=round(R['rise'] * em), alpha=(R['fade0'], 1), anim_dur=R['riseD']) for i, w in enumerate(words)],
                 hop_letter_indexes=[letters[i] for i in sel], hop_times=hs, dur=round(end + R['clear'], 3))
    else:
        kw, tail = words[0], ' '.join(words[1:]); kwE = w_em(kw); tE = w_em(tail, 700) if tail else 0; boxE = kwE + 2 * R['padX']
        total = boxE + (R['tailGap'] + tE if tail else 0); em = em_px(total, R['fLong'] if tail else R['alone'], W)
        A = min((R['alone'] * W / boxE) / em, 2) if tail else 1
        zEnd = R['zoomD']; w0 = zEnd + R['wipeDelay']; w1 = w0 + R['wipeD']; r0 = w1 + R['rcDelay']; r1 = r0 + R['rcD']
        left = cx - total * em / 2; o.update(font='Inter ExtraBold 800 (tail: Inter Bold 700)', px=round(em),
            keyword_zoom=(R['zoom0'], 1, zEnd), box=dict(w_px=round(boxE * em), h_px=round(R['boxH'] * em), bar_px=3, wipe_start=round(w0, 3), wipe_end=round(w1, 3)),
            center_y=round(cy), alone_center_x=round(cx))
        if tail:
            tT0 = w1 + R['tailStart']; tT1 = tT0 + R['typ'] * len(tail); idx = [i for i, c in enumerate(tail) if c != ' ']; sel = pick(len(idx), False)
            hs, end = hops(len(sel), tT0, tT1, R['dwellTail'])
            o.update(rescale=dict(start=round(r0, 3), end=round(r1, 3), from_scale=round(A, 2), keyword_final_left_px=round(left), box_final_center_x=round(left + boxE * em / 2)),
                     tail=dict(x_left_px=round(left + (boxE + R['tailGap']) * em), type_start=round(tT0, 3), type_end=round(tT1, 3),
                              typewriter_ms_per_char=round(R['typ'] * 1000), hop_letter_indexes=[idx[i] for i in sel], hop_times=hs), dur=round(end + R['clear'], 3))
        else: o['dur'] = round(w1, 3)
    return o

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('text'); ap.add_argument('--w', type=int, default=1080)
    ap.add_argument('--h', type=int, default=1920); ap.add_argument('--fps', type=int, default=30); ap.add_argument('--ay', type=float, default=R['ay'])
    a = ap.parse_args(); R['ay'] = a.ay; t = R['t0']
    print(f"Canvas {a.w}x{a.h} @ {a.fps}fps | anchor y={R['ay']:.2f} | amber #FEB101 | ink #000 (light) / #FFF (dark)")
    for p in [s.strip() for s in re.split(r'\s*//\s*|\n', a.text) if s.strip()]:
        m = re.search(r'\s:(\d+(?:\.\d+)?)\s*$', p)
        if m: t = float(m.group(1)); p = p[:m.start()].strip()
        print(f"\n=== Phrase: {p}  (start {t:.2f}s = f{round(t * a.fps)})")
        for kind, words in split(p):
            b = plan_beat(kind, words, a.w, a.h); print(f"-- {kind.upper()} '{b['text']}'  abs start {t:.3f}s (f{round(t * a.fps)})  dur {b['dur']}s (end f{round((t + b['dur']) * a.fps)})")
            for k, v in b.items():
                if k in ('type', 'text', 'dur'): continue
                print(f"   {k}: {v}")
            print(f"   frame hints: hop times in frames = {[round(x * a.fps) for x in (b.get('hop_times') or b.get('tail', {}).get('hop_times', []))]}")
            t += b['dur'] + R['beatGap']
        t += R['phraseGap'] - R['beatGap']

if __name__ == '__main__': main()
