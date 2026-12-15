#!/usr/bin/env python3
"""Prepare one reel: cut the audio, remap the words, extract the video layers it needs.

usage: python3 prep.py REEL [--project .] [--no-frames]

Project config (PROJECT/shorts.json, all paths relative to the project):
  {"wav": "src/long.wav", "words": "work/words.json", "clips": "media/clips/clips.json", "fps": 30, "lufs": -14}
  wav    the long video's audio (48 kHz), the clock every time below refers to
  words  [{w, s, e}] word times in that clock (work/words.json from transcribe.py utterances)
  clips  optional: stream-copied ranges of the source video (fetch.py clips) or {"file": "src/long.mp4"}

REEL/spec.json:
  segs   [{id, a, b, fi?, fo?, exact?}]  source seconds. a/b are moved up to 60 ms to the quietest point unless exact.
  layers {name: {crop: [x, y, w, h], size: [w, h], segs: [ids], ranges: [[a, b]], q: 2, src: "media/other.mp4"}}
         JPEG frame sequences named by SOURCE frame number (media/<name>/NNNNNN.jpg); ranges = b-roll only
  stills {name: {t, crop, size}}  one PNG
  fix    {"wrong": "right"} single-word caption fixes; fixSeq [["two words", "fixed words"]]; drop [[seg, word]];
         dedupe ["word", …] removes Whisper's doubled words; insert [{w, s, e}] adds words Whisper missed
  tail   seconds of silence after the last segment (default 0.6)
  air    [pre, post] seconds of the recording's own pause kept around each cut (e.g. [0.1, 0.3]); per segment too
  pause  minimum quiet between two pieces (e.g. 0.45): room tone is inserted where the recording has less;
         a segment's own "pause" sets the quiet before that piece (a longer beat after a chapter's last line)
Writes REEL/audio.wav (LUFS target, −1 dBTP), REEL/timeline.json {end, fps, segs:[{id,a,b,o0,o1}], words, speechEnd}
"""
import argparse
import json
import os
import re
import subprocess
import wave

import numpy as np

SR = 48000


def load_wav(p):
    with wave.open(p) as w:
        n, ch = w.getnframes(), w.getnchannels()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).reshape(-1, ch).astype(np.float32) / 32768.0
    return x


def env_db(x, t0, t1, win=0.010, hop=0.0025):
    m = x.mean(axis=1)
    a, b = int(max(0, t0) * SR), int(t1 * SR)
    W, H = int(win * SR), int(hop * SR)
    ts, ds = [], []
    for i in range(a, b - W, H):
        r = np.sqrt(np.mean(m[i:i + W] ** 2) + 1e-12)
        ts.append((i + W / 2) / SR); ds.append(20 * np.log10(r))
    return np.array(ts), np.array(ds)


def snap(x, t, lo, hi):
    """quietest 10 ms window near t (ties go to the closest one)"""
    ts, ds = env_db(x, t + lo, t + hi)
    if len(ts) == 0:
        return t, -99
    k = np.argmin(ds + np.abs(ts - t) * 2.0)
    return float(ts[k]), float(ds[k])


def quiet_run(x, t, direction, maxd, thr=-50.0, win=0.010):
    """how far the signal stays below thr (dB RMS, 10 ms) from t in one direction, capped at maxd, minus 20 ms margin"""
    m = x.mean(axis=1); W = int(win * SR); d = 0.0
    while d < maxd:
        i = int((t + direction * (d + win)) * SR) if direction > 0 else int((t - d - win) * SR)
        seg = m[max(0, i):max(0, i) + W]
        if len(seg) < W or 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12) > thr:
            break
        d += win
    return max(0.0, d - 0.02)


def _db(m, t, win=0.010):
    i = int(t * SR); seg = m[max(0, i):max(0, i) + int(win * SR)]
    return 20 * np.log10(np.sqrt(np.mean(seg ** 2)) + 1e-12) if len(seg) else -120.0


def lead_quiet(x, a, b, thr=-42.0):
    m = x.mean(axis=1); t = a
    while t < b and _db(m, t) < thr:
        t += 0.01
    return t - a


def trail_quiet(x, a, b, thr=-42.0):
    m = x.mean(axis=1); t = b - 0.01
    while t > a and _db(m, t) < thr:
        t -= 0.01
    return max(0.0, b - (t + 0.01))


def room_tone(x, look=900.0, length=1.2):
    """the recording's own quiet: the `length` s window whose LOUDEST 10 ms is the quietest (not digital silence).
    2026-11-25: picking the window with the lowest average let a breath/lip click at its start through, and that
    click then played at every inserted pause ("kesme yerlerinde ımlama gibi sesler")."""
    m = x.mean(axis=1); H = int(0.01 * SR); K = int(length / 0.01)
    n = min(len(m), int(look * SR)) // H
    f = np.array([np.sqrt(np.mean(m[i * H:(i + 1) * H] ** 2)) for i in range(n)]) + 1e-12
    db = 20 * np.log10(f)
    best, bi = 1e9, 0
    for i in range(0, max(1, n - K), 5):
        w = db[i:i + K]
        if w.min() < -95:            # digital silence (an edit gap), not the room
            continue
        sc = w.max() + 0.25 * (w.max() - np.median(w))   # quiet everywhere and steady
        if sc < best:
            best, bi = sc, i
    return x[bi * H:bi * H + K * H].copy()


def speech_end(wav_path, t_hi, thr=-38.0, win=0.010):
    """real end of the last word, from energy (the end card lands here: no dead stare)"""
    with wave.open(wav_path) as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch).mean(1)
    n = int(win * sr); i = min(len(x), int(t_hi * sr)) - n
    while i > 0:
        if 20 * np.log10(np.sqrt(np.mean(x[i:i + n] ** 2)) + 1e-9) > thr:
            return round((i + n) / sr, 3)
        i -= n // 2
    return None


def merge_tokens(ws):
    out = []
    for w in ws:
        tok = w['w']
        if out and re.match(r"^(['’,]|\.\d)", tok):
            out[-1]['w'] += tok; out[-1]['e'] = w['e']; continue
        out.append(dict(w=tok, s=w['s'], e=w['e']))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reel')
    ap.add_argument('--project', default='.')
    ap.add_argument('--no-frames', action='store_true')
    a = ap.parse_args()
    P = os.path.abspath(a.project)
    cfg = json.load(open(os.path.join(P, 'shorts.json')))
    FPS = cfg.get('fps', 30)
    D = os.path.join(P, a.reel)
    spec = json.load(open(os.path.join(D, 'spec.json')))
    # a reel can bring its own voice track (e.g. a generated voice-over): spec "wav" / "words" override the project's
    x = load_wav(os.path.join(P, spec.get('wav', cfg['wav'])))
    words = json.load(open(os.path.join(P, spec.get('words', cfg['words']))))['words']

    # pause: every join gets at least this much quiet between the last sound of one piece and the first of the next.
    # Where the recording has no pause there (words run on), room tone from the recording itself is inserted.
    PAUSE = spec.get('pause', 0)
    tone = room_tone(x) if PAUSE or any('pause' in s for s in spec['segs']) else None
    segs, o, pieces = [], 0.0, []
    for s in spec['segs']:
        if s.get('exact'):
            sa, da, sb, db = s['a'], 0, s['b'], 0
        else:
            sa, da = snap(x, s['a'], -0.06, 0.03)
            sb, db = snap(x, s['b'], -0.03, 0.06)
        # air [pre, post]: keep up to this much of the recording's own quiet before/after a segment. Joins made on
        # the quietest point are clean but breathless: the next sentence starts before the last one has landed.
        air = s.get('air', spec.get('air'))
        if air:
            sa -= quiet_run(x, sa, -1, air[0])
            sb += quiet_run(x, sb, +1, air[1])
        # pause: insert room tone before this piece when the join would be shorter than PAUSE
        gap = 0.0
        PS = s.get('pause', PAUSE)
        if PS and segs:
            have = segs[-1]['_trail'] + lead_quiet(x, sa, sb)
            if PS - have > 0.02:
                gap = round(PS - have, 3)
                g = np.resize(tone, (int(gap * SR), x.shape[1])).astype(np.float32)
                f = min(len(g) // 3, int(0.03 * SR))
                if f:
                    g[:f] *= np.linspace(0, 1, f)[:, None]; g[-f:] *= np.linspace(1, 0, f)[:, None]
                pieces.append(g)
                segs[-1]['gapAfter'] = gap
                o += gap
        o0, o1 = o, o + (sb - sa)
        segs.append(dict(id=s['id'], a=round(sa, 4), b=round(sb, 4), o0=round(o0, 4), o1=round(o1, 4),
                         _trail=trail_quiet(x, sa, sb) if tone is not None else 0))
        print(f"{s['id']:>6}: {sa:8.3f}-{sb:8.3f} ({sb - sa:5.2f} s) → {o0:6.2f}-{o1:6.2f}   cut level {da:6.1f} / {db:6.1f} dB" + (f"   +{gap:.2f} s pause before" if gap else ''))
        seg = x[int(sa * SR):int(sb * SR)].copy()
        fi, fo = int(s.get('fi', 0.006) * SR), int(s.get('fo', 0.006) * SR)
        seg[:fi] *= np.linspace(0, 1, fi)[:, None]
        seg[-fo:] *= (np.linspace(1, 0, fo)[:, None] ** 1.5)
        pieces.append(seg)
        o = o1
    for sg in segs:
        sg.pop('_trail', None)
    tail = spec.get('tail', 0.6)
    pieces.append(np.zeros((int(tail * SR), x.shape[1]), dtype=np.float32))
    end = o + tail
    y = np.concatenate(pieces)
    raw = os.path.join(D, 'audio_raw.wav')
    with wave.open(raw, 'w') as w:
        w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
    L = cfg.get('lufs', -14)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', raw, '-af', f'loudnorm=I={L}:TP=-1.0:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rfind('{'):r.rfind('}') + 1])
    af = (f"loudnorm=I={L}:TP=-1.0:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
          f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', af, '-ar', str(SR), os.path.join(D, 'audio.wav')], check=True)
    os.remove(raw)
    print(f"audio: {m['input_i']} LUFS → {L}")
    # voice envelope for scenes that visualise the voice (level meters, rings): 60 values per second, dB RMS
    y2 = load_wav(os.path.join(D, 'audio.wav')).mean(axis=1)
    hop = SR // 60
    env = [round(float(20 * np.log10(np.sqrt(np.mean(y2[i:i + hop] ** 2)) + 1e-9)), 1) for i in range(0, len(y2) - hop, hop)]
    json.dump({'fps': 60, 'db': env}, open(os.path.join(D, 'env.json'), 'w'))

    # caption words in reel time (a word counts when ≥ half of it, or ≥ 0.12 s of it, is inside the cut)
    fix = spec.get('fix', {})
    # insert: words Whisper missed (often the very first word of a video), in source time [{w, s, e}]
    words = sorted(words + spec.get('insert', []), key=lambda w: w['s'])
    W = []
    for sg in segs:
        def inside(w):
            ov = min(w['e'], sg['b']) - max(w['s'], sg['a'])
            return ov > 0 and (ov >= 0.5 * (w['e'] - w['s']) or (w['s'] < sg['a'] and ov >= 0.12))
        for w in merge_tokens([w for w in words if inside(w)]):
            t = w['w']; key = t.strip('.,!?')
            if key in fix:
                t = t.replace(key, fix[key])
            W.append(dict(w=t, s=round(max(sg['o0'], w['s'] - sg['a'] + sg['o0']), 3),
                          e=round(min(sg['o1'], w['e'] - sg['a'] + sg['o0']), 3), seg=sg['id']))
    low = lambda t: t.strip('.,!?').lower()
    for src, dst in spec.get('fixSeq', []):
        sw, dw = src.split(), dst.split()
        i = 0
        while i <= len(W) - len(sw):
            if all(low(W[i + k]['w']) == low(sw[k]) for k in range(len(sw))):
                last = W[i + len(sw) - 1]['w']; punct = last[len(last.rstrip('.,!?')):]
                if len(dw) == len(sw):
                    for k in range(len(sw)):
                        W[i + k]['w'] = dw[k] + (punct if k == len(sw) - 1 else '')
                else:
                    W[i]['w'] = dst + punct; W[i]['e'] = W[i + len(sw) - 1]['e']
                    del W[i + 1:i + len(sw)]
            i += 1
    # dedupe: Whisper sometimes doubles a word ("eğitici eğitici" 0.2 s apart, shorter than the word itself).
    # Listed words lose the second copy when the two start < 0.3 s apart. Real idioms ("tek tek") are not listed.
    dd = {d.lower() for d in spec.get('dedupe', [])}
    W = [w for i, w in enumerate(W) if not (i and low(w['w']) in dd and low(W[i - 1]['w']) == low(w['w']) and w['s'] - W[i - 1]['s'] < 0.3)]
    for d in spec.get('drop', []):   # [seg, word] drops the last match; [seg, word, n] the n-th (1-based)
        sid, word = d[0], d[1]
        idx = [i for i, w in enumerate(W) if w['seg'] == sid and w['w'].strip('.,') == word]
        if idx:
            W.pop(idx[d[2] - 1] if len(d) > 2 and len(idx) >= d[2] else idx[-1])
    se = speech_end(os.path.join(D, 'audio.wav'), segs[-1]['o1'] + 0.05)
    json.dump(dict(end=round(end, 3), fps=FPS, segs=segs, words=W, speechEnd=se),
              open(os.path.join(D, 'timeline.json'), 'w'), ensure_ascii=False, indent=1)
    print(f"length {end:.2f} s · {len(W)} words · speech ends {se}")
    print('script: ' + ' '.join(w['w'] for w in W))

    if a.no_frames:
        return
    md = os.path.join(D, 'media'); os.makedirs(md, exist_ok=True)
    clips = cfg.get('clips')
    cj = json.load(open(os.path.join(P, clips))) if clips and clips.endswith('.json') else None
    cdir = os.path.dirname(os.path.join(P, clips)) if cj else None

    def source_for(t0, t1):
        if cj is None:
            return os.path.join(P, cfg['video']), 0.0
        c = next((c for c in cj if c['a'] <= t0 and t1 <= c['b']), None)
        if c is None:
            raise SystemExit(f'{t0:.2f}-{t1:.2f} is in no clip: fetch it first (fetch.py clips URL {t0:.1f}-{t1:.1f})')
        return os.path.join(cdir, c['file']), c['a']

    def vf_for(L, crop=None):
        x0, y0, w0, h0 = crop or L['crop']
        vf = f'crop={w0}:{h0}:{x0}:{y0}'
        if 'size' in L:
            vf += f",scale={L['size'][0]}:{L['size'][1]}:flags=lanczos"
        return vf

    byid = {s['id']: s for s in segs}
    for name, L in spec.get('layers', {}).items():
        od = os.path.join(md, name); os.makedirs(od, exist_ok=True)
        pad = L.get('pad', 0.25)
        # cropBySeg: {seg: [x, y, w, h]} when the source element moved between segments (a camera bubble, a window)
        jobs = [(byid[sid]['a'], byid[sid]['b'], L.get('cropBySeg', {}).get(sid)) for sid in L.get('segs', [])] + \
               [(r[0], r[1], None) for r in L.get('ranges', [])]
        # cropRuns [[t0, t1, crop], …] in source seconds: the element moved inside one segment (a camera bubble that
        # changes corner between recordings). Each job is split at the run edges and every piece gets its crop.
        if L.get('cropRuns'):
            split = []
            for ja, jb, jc in jobs:
                for r0, r1, rc in L['cropRuns']:
                    lo, hi = max(ja, r0), min(jb, r1)
                    if hi > lo:
                        split.append((lo, hi, rc))
            jobs = split
        for sa, sb, crop in jobs:
            n0 = max(0, int(np.floor((sa - pad) * FPS))); n1 = int(np.ceil((sb + pad) * FPS))
            # every frame of the range must exist: checking only a few points skipped the gap between an old and a new
            # segment after a re-cut (the face card went black for 2 s)
            if not L.get('cropRuns') and all(os.path.exists(os.path.join(od, f'{n:06d}.jpg')) for n in range(n0, n1)):
                continue
            # a layer can read another video of the same timeline (e.g. the clean program without graphics)
            src, off = (os.path.join(P, L['src']), 0.0) if L.get('src') else source_for(n0 / FPS, n1 / FPS)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, n0 / FPS - off):.6f}', '-i', src, '-frames:v', str(n1 - n0),
                            '-vf', vf_for(L, crop), '-q:v', str(L.get('q', 2)), '-start_number', str(n0), os.path.join(od, '%06d.jpg')], check=True)
            print(f'frames {name}: {n0}-{n1}')
    for name, st in spec.get('stills', {}).items():
        src, off = source_for(st['t'], st['t'])
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f"{st['t'] - off:.3f}", '-i', src, '-frames:v', '1', '-vf', vf_for(st),
                        os.path.join(md, name + '.png')], check=True)
        print('still', name)


if __name__ == '__main__':
    main()
