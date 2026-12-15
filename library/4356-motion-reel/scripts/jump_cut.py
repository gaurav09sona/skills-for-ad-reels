#!/usr/bin/env python3
"""Level 1 jump cut: remove the breath between sentences, tighten long pauses, master the voice.

    python3 jump_cut.py PROJECT_DIR [--remove 12.4-13.1 ...] [--lufs -14] [--language en]

Reads PROJECT_DIR/source/* (the one video there). Writes PROJECT_DIR/cut/:
  words_src.json  word timestamps on the source timeline (made once, reused on re-runs)
  cuts.json       kept segments: [{src_t0, src_t1, prog_t0}]
  words.json      words on the program (cut) timeline
  voice.wav       cut voice, mastered to --lufs
  roughcut.mp4    cut video + mastered voice
and copies roughcut.mp4 + voice.wav to remotion/public/ and words.json to remotion/src/.

How a cut is placed: speech is measured from the audio (10 ms frames). Between two words, the longest
quiet run is the pause. Sentence end (. ? !): cut it, keeping TAIL after and LEAD before. Mid-sentence
pause longer than MID_MIN: trim it to MID_KEEP. Cuts only ever happen inside measured silence.
"""
import argparse, glob, json, os, re, shutil, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
QUIET_DB = 12            # quiet = this far under typical speech level (75th percentile of frames)
TAIL, LEAD = 0.04, 0.03  # kept around a sentence break
MID_MIN, MID_KEEP = 0.22, 0.14
HEAD, END = 0.10, 0.30   # kept before the first word / after the last
MIN_CUT, MIN_SEG = 0.06, 0.05


def ff(*a, **k):
    return subprocess.run(['ffmpeg', '-hide_banner', '-v', 'error', '-y', *a], check=True, **k)


def envelope(src):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                       capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.float32); hop = 160; n = len(a) // hop
    return 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)


def longest_run(mask, lo, hi):
    best, i = None, lo
    while i < hi:
        if mask[i]:
            j = i
            while j < hi and mask[j]:
                j += 1
            if not best or j - i > best[1] - best[0]:
                best = (i, j)
            i = j
        else:
            i += 1
    return best


def quiet_mask(db):
    return db < np.percentile(db, 75) - QUIET_DB


def plan_cuts(words, db, dur, removes):
    quiet = quiet_mask(db)
    n = len(quiet)
    cuts = [(0.0, max(0.0, words[0]['s'] - HEAD)), (min(dur, words[-1]['e'] + END), dur)]
    for w, nx in zip(words, words[1:]):
        lo = int((w['s'] + 0.5 * (w['e'] - w['s'])) * 100)
        # whisper often folds the pause into the next word's timing, so search up to that word's end
        hi = min(n, int(min(nx['e'], nx['s'] + 0.6) * 100))
        run = longest_run(quiet, max(0, lo), hi) if hi > lo else None
        if not run:
            continue
        q0, q1 = run[0] / 100, run[1] / 100
        if re.search(r'[.?!]["”’)]*$', w['w'].strip()):
            g0, g1 = q0 + TAIL, q1 - LEAD
        elif q1 - q0 > MID_MIN:
            g0, g1 = q0 + MID_KEEP / 2, q1 - MID_KEEP / 2
        else:
            continue
        if g1 - g0 >= MIN_CUT:
            cuts.append((g0, g1))
    cuts += removes
    cuts = sorted((a, b) for a, b in cuts if b - a > 1e-3)
    merged = []
    for a, b in cuts:
        if merged and a <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
        else:
            merged.append((a, b))
    keep, t = [], 0.0
    for a, b in merged + [(dur, dur)]:
        if a - t >= MIN_SEG:
            keep.append((round(t, 3), round(a, 3)))
        t = max(t, b)
    segs, p = [], 0.0
    for a, b in keep:
        segs.append({'src_t0': a, 'src_t1': b, 'prog_t0': round(p, 3)}); p += b - a
    return segs


def to_program(words, segs, removes=()):
    """Words on the cut timeline. Whisper often stretches a word over the pause before it, so a word whose middle
    lands in an automatic cut is snapped to the start of the next kept segment. Words in a --remove range or in the
    trimmed head/tail are dropped."""
    out = []
    for w in words:
        mid = (w['s'] + w['e']) / 2
        if any(a <= mid < b for a, b in removes):
            continue
        c = next((c for c in segs if c['src_t0'] <= mid < c['src_t1']), None)
        if c is None:
            c = next((c for c in segs if c['src_t0'] > mid), None)
            if c is None or c is segs[0]:
                continue
        f = lambda x: round(c['prog_t0'] + min(max(x, c['src_t0']), c['src_t1']) - c['src_t0'], 3)
        s, e = f(w['s']), f(w['e'])
        out.append({'w': w['w'], 's': s, 'e': max(e, round(s + 0.08, 3))})
    return out


def master(src, dst, lufs, tp=-1.5):
    pre = 'highpass=f=70,lowpass=f=16000,'
    def measure(p, chain):
        err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', chain + 'loudnorm=print_format=json',
                              '-f', 'null', '-'], capture_output=True, text=True).stderr
        return json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', err, re.S).group(0))
    m = measure(src, pre)
    ff('-i', src, '-af', pre + 'loudnorm=I=%s:TP=%s:LRA=9:measured_I=%s:measured_TP=%s:measured_LRA=%s:measured_thresh=%s:offset=%s:linear=true'
       % (lufs, tp, m['input_i'], m['input_tp'], m['input_lra'], m['input_thresh'], m['target_offset']), '-ar', '48000', '-c:a', 'pcm_s24le', dst)
    miss = lufs - float(measure(dst, '')['input_i'])
    if abs(miss) > 0.3:   # peaks held loudnorm back: add the gain, catch peaks with a soft limiter
        tmp = dst + '.tmp.wav'; os.replace(dst, tmp)
        ff('-i', tmp, '-af', 'volume=%.2fdB,alimiter=limit=%.4f:attack=3:release=60:level=disabled' % (miss, 10 ** (tp / 20)),
           '-ar', '48000', '-c:a', 'pcm_s24le', dst)
        os.remove(tmp)
    return float(m['input_i']), float(measure(dst, '')['input_i'])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project'); ap.add_argument('--remove', action='append', default=[])
    ap.add_argument('--lufs', type=float, default=-14.0); ap.add_argument('--language', default='en')
    a = ap.parse_args()
    P = os.path.abspath(a.project); C = os.path.join(P, 'cut'); os.makedirs(C, exist_ok=True)
    src = next(iter(sorted(glob.glob(os.path.join(P, 'source', '*')))), None) or sys.exit('no video in source/')
    removes = [tuple(map(float, r.split('-'))) for r in a.remove]

    wsrc = os.path.join(C, 'words_src.json')
    if not os.path.exists(wsrc):
        subprocess.run([sys.executable, os.path.join(HERE, 'transcribe.py'), src, wsrc, '--language', a.language], check=True)
    words = json.load(open(wsrc))
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src],
                               capture_output=True, text=True, check=True).stdout)
    db = envelope(src)
    segs = plan_cuts(words, db, dur, removes)
    json.dump(segs, open(os.path.join(C, 'cuts.json'), 'w'), indent=1)
    pw = to_program(words, segs, removes)
    json.dump(pw, open(os.path.join(C, 'words.json'), 'w'), indent=0)

    for i, c in enumerate(segs):   # the list to read against the script
        p1 = c['prog_t0'] + c['src_t1'] - c['src_t0']
        said = ''.join(w['w'] for w in pw if c['prog_t0'] - 1e-3 <= w['s'] < p1 - 1e-3).strip()
        print(f"{i:3d}  src {c['src_t0']:7.2f}-{c['src_t1']:7.2f}  prog {c['prog_t0']:6.2f}  {said}")
    prog = segs[-1]['prog_t0'] + segs[-1]['src_t1'] - segs[-1]['src_t0']

    # cut video + raw voice in one pass (5 ms fades at every join so cuts never click), then master the voice
    parts, fc = [], []
    for i, c in enumerate(segs):
        d = c['src_t1'] - c['src_t0']
        fc.append(f"[0:v]trim={c['src_t0']}:{c['src_t1']},setpts=PTS-STARTPTS[v{i}];"
                  f"[0:a]atrim={c['src_t0']}:{c['src_t1']},asetpts=PTS-STARTPTS,afade=in:d=0.005,afade=out:st={max(0, d - 0.005):.3f}:d=0.005[a{i}]")
        parts.append(f'[v{i}][a{i}]')
    fc.append(''.join(parts) + f'concat=n={len(segs)}:v=1:a=1[v][a]')
    script = os.path.join(C, 'cut_filter.txt'); open(script, 'w').write(';\n'.join(fc))
    raw, cutv = os.path.join(C, 'voice_raw.wav'), os.path.join(C, 'cut_video.mp4')
    ff('-i', src, '-filter_complex_script', script, '-map', '[v]', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium',
       '-pix_fmt', 'yuv420p', '-an', cutv, '-map', '[a]', '-ar', '48000', '-c:a', 'pcm_s24le', raw)
    before, after = master(raw, os.path.join(C, 'voice.wav'), a.lufs)
    rc = os.path.join(C, 'roughcut.mp4')
    ff('-i', cutv, '-i', os.path.join(C, 'voice.wav'), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k',
       '-shortest', '-movflags', '+faststart', rc)
    os.remove(raw); os.remove(cutv)

    R = os.path.join(P, 'remotion')
    if os.path.isdir(R):
        os.makedirs(os.path.join(R, 'public'), exist_ok=True)
        shutil.copy(rc, os.path.join(R, 'public', 'roughcut.mp4'))
        shutil.copy(os.path.join(C, 'voice.wav'), os.path.join(R, 'public', 'voice.wav'))
        shutil.copy(os.path.join(C, 'words.json'), os.path.join(R, 'src', 'words.json'))
        vj = os.path.join(R, 'src', 'video.json')
        v = json.load(open(vj)) if os.path.exists(vj) else {}
        wh = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                             '-of', 'csv=p=0', rc], capture_output=True, text=True).stdout.strip().split(',')
        v.update({'src': 'roughcut.mp4', 'w': int(wh[0]), 'h': int(wh[1]), 'dur': round(prog, 3)})
        v.setdefault('faceX', 0.5); v.setdefault('faceY', 0.35)
        json.dump(v, open(vj, 'w'), indent=1)
    print(f'\n{dur:.1f} s -> {prog:.1f} s ({len(segs)} segments). Voice {before:.1f} -> {after:.1f} LUFS. {rc}')


def _check():
    words = [{'w': ' Hello.', 's': 0.5, 'e': 0.9}, {'w': ' Next', 's': 1.6, 'e': 1.9}, {'w': ' one.', 's': 2.0, 'e': 2.3}]
    db = np.full(300, -20.0); db[:50] = db[90:160] = db[230:] = -60   # speech 0.5-0.9, 1.6-2.3
    segs = plan_cuts(words, db, 3.0, [])
    assert segs[0]['src_t0'] == 0.4 and abs(segs[0]['src_t1'] - 0.94) < 1e-6 and abs(segs[1]['src_t0'] - 1.57) < 1e-6, segs
    assert to_program(words, segs)[1]['s'] == round(0.54 + 0.03, 3)
    late = [{'w': ' And', 's': 0.92, 'e': 1.8}]   # stretched back over the pause: snaps to the next segment
    assert to_program(late, segs)[0]['s'] == 0.54, to_program(late, segs)


if __name__ == '__main__':
    _check()
    main()
