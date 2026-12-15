"""Character voice effects for TTS lines: python tts/voice_fx.py lines.json raw_dir out_dir [--preset villain]
Reads raw_dir/<id>.wav (from tts.py / tts_edge.py, any sample rate) and writes out_dir/<id>.wav (48 kHz stereo,
RMS-normalised to 0.1, room tail included) and out_dir/dur.json (seconds of speech, without the tail).
A line in lines.json may carry "fx": a preset name for that line, or "psst" (a whispered "psst" made from shaped noise:
TTS reads it as a word, so no raw file is needed for it).

Presets
  villain  deep and rough: down 4.3 semitones (formants too: a bigger body; the line gets 1.28x longer), a saturated
           growl layer with a wandering 30-46 Hz flutter, breath rasp in the voice's envelope, a second voice 5.2
           semitones down 14 ms behind, a presence lift (2-6 kHz) so the consonants survive, a short dark room.
           Start from the deepest voice you have (Kokoro am_onyx measured median F0 88 Hz; the other English male
           voices 113-151 Hz). Generate at speed ~1.08 (1.25 for lines that must be quick) to offset the slow-down.
  whisper  the same voice, breathy and far: rasp-led, little body, a wetter room.
  giant    deeper and slower (-6 semitones), no rasp: a calm, huge presence.

Check every processed line with   PY tts/asr_check.py lines.json out_dir --lang en --model small.en
(base.en mishears pitched voices that people understand). What we learned getting villain lines to pass:
- Stacking every layer at full strength kills the consonants ("scrolling" -> "grown", "check" -> "ten"); each layer
  alone was fine. The preset is the roughest set that still passed; raise growl/rasp only with the check running.
- Very short lines ("see?") are unreliable in TTS and in Whisper: rewrite them ("told you.") rather than fight them.
- If Kokoro misreads a phrase ("just check" -> "just track"), change what is said ("Go on, just check.") and keep the
  on-screen text; put the spoken words in "asr".

Library use: from tts.voice_fx import process, psst, PRESETS   (process(x, sr, **PRESETS['villain']) -> (stereo, secs))
"""
import sys, os, json
from fractions import Fraction
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly

SR = 48000
PRESETS = {
    'villain': dict(semis=-4.3, growl=0.35, rasp=0.1, dub=0.3, dub_semis=-5.2, wet=0.08, sat=0.9, flutter=0.6, low=0.5, pres=1.0, room=1.0),
    'whisper': dict(semis=-2.0, growl=0.1, rasp=0.9, dub=0.0, dub_semis=-5.2, wet=0.35, sat=0.6, flutter=0.3, low=0.2, pres=1.2, room=1.4),
    'giant':   dict(semis=-6.0, growl=0.2, rasp=0.0, dub=0.4, dub_semis=-12.0, wet=0.15, sat=0.6, flutter=0.3, low=0.8, pres=0.9, room=1.6),
}

def _sos(kind, f, o=2): return butter(o, f, kind, fs=SR, output='sos')
def lp(x, f, o=2): return sosfilt(_sos('low', f, o), x)
def hp(x, f, o=2): return sosfilt(_sos('high', f, o), x)
def bp(x, lo, hi, o=2): return sosfilt(_sos('band', [lo, hi], o), x)
def rmsn(x, r=0.1): return x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * r
def env_follow(x, ms=12):
    k = max(1, int(ms / 1000 * SR)); return np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode='same'))

def repitch(x, sr, semis):
    """to 48 kHz and `semis` semitones lower/higher by resampling (length changes by the same ratio, formants move too)"""
    ratio = Fraction(SR, sr) / Fraction(2 ** (semis / 12)).limit_denominator(400)
    return resample_poly(x, ratio.numerator, ratio.denominator)

def room_ir(rng, secs=1.0):
    tt = np.arange(int(secs * SR)) / SR; ir = rng.standard_normal(len(tt)) * np.exp(-tt / (secs / 5.5))
    ir = lp(ir, 2600); k = int(0.012 * SR); ir[:k] *= np.linspace(0, 1, k); return ir / np.sqrt((ir ** 2).sum())

def stereo_room(L, R, wet, rng, secs=1.0):
    k = int(secs * SR); L = np.pad(L, (0, k)); R = np.pad(R, (0, k))
    Lw = fftconvolve(L, room_ir(rng, secs))[: len(L)]; Rw = fftconvolve(R, room_ir(rng, secs))[: len(R)]
    out = np.stack([L * (1 - wet) + Lw * wet * 1.8, R * (1 - wet) + Rw * wet * 1.8], 1)
    nz = np.nonzero(np.abs(out).max(1) > 1e-4)[0]; return out[: nz[-1] + 1] if len(nz) else out

def process(x, sr, semis=-4.3, growl=0.4, rasp=0.12, dub=0.3, dub_semis=-5.2, wet=0.08, sat=0.9, flutter=0.6, low=0.5, pres=1.0,
            room=1.0, seed=0):
    """mono TTS line -> (stereo 48 kHz voice, seconds of speech). Deterministic for a given seed."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, dtype=np.float64); x = x.mean(1) if x.ndim > 1 else x; x = x / (np.max(np.abs(x)) + 1e-9)
    y = repitch(x, sr, semis); n = len(y); tt = np.arange(n) / SR
    body = hp(y, 60) + lp(y, 220) * low + bp(y, 2000, 6000) * pres                       # chest weight, clear consonants
    fl = 38 + 8 * np.sin(2 * np.pi * 0.7 * tt + rng.random() * 6)                          # a rough, wandering flutter
    flut = 1 - flutter * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * np.cumsum(fl) / SR)))
    gr = bp(np.tanh(y * 6.0), 180, 2400) * flut
    ra = bp(rng.standard_normal(n), 1800, 6500) * env_follow(y) * 1.6
    dry = body + gr * growl + ra * rasp
    if sat: dry = np.tanh(dry / (np.max(np.abs(dry)) + 1e-9) * sat)
    dry = rmsn(dry - lp(dry, 40))
    if dub:
        y2 = repitch(x, sr, dub_semis); y2 = np.concatenate([np.zeros(int(0.014 * SR)), y2])[:n]; y2 = np.pad(y2, (0, n - len(y2)))
        d2 = rmsn(lp(y2, 1400), 0.045) * dub
    else: d2 = np.zeros(n)
    out = stereo_room(dry + d2, dry + np.concatenate([np.zeros(int(0.009 * SR)), d2])[:n], wet, rng, room)
    f = int(0.004 * SR); out[:f] *= np.linspace(0, 1, f)[:, None]
    return out / (np.sqrt(np.mean(out[:n] ** 2)) + 1e-9) * 0.1, n / SR

def psst(seed=0):
    """a whispered "psst": p (a soft burst), a long sss, a t (a short click), in a wet room -> (stereo, secs)"""
    rng = np.random.default_rng(seed)
    def seg(d, lo, hi, a, r):
        tt = np.arange(int(d * SR)) / SR; e = np.minimum(1, tt / a) * np.minimum(1, (d - tt) / r)
        return bp(rng.standard_normal(len(tt)), lo, hi) * e
    x = np.concatenate([seg(0.03, 300, 2500, 0.002, 0.02) * 0.8, np.zeros(int(0.03 * SR)), seg(0.42, 4200, 9500, 0.06, 0.12) * 0.55,
                        np.zeros(int(0.05 * SR)), seg(0.025, 2500, 7000, 0.001, 0.015) * 0.9])
    x = x + bp(x, 3000, 6000) * 0.4
    out = stereo_room(rmsn(x), rmsn(x), 0.5, rng, 1.2)
    return out / (np.sqrt(np.mean(out[: len(x)] ** 2)) + 1e-9) * 0.1, len(x) / SR

def main():
    a = [s for s in sys.argv[1:] if not s.startswith('--')]
    if len(a) < 3 or '-h' in sys.argv or '--help' in sys.argv:
        print(__doc__); sys.exit(0 if ('-h' in sys.argv or '--help' in sys.argv) else 2)
    preset = 'villain'
    if '--preset' in sys.argv: preset = sys.argv[sys.argv.index('--preset') + 1]
    if preset not in PRESETS: sys.exit(f'voice_fx.py: unknown preset {preset!r}; one of {", ".join(PRESETS)}')
    import soundfile as sf
    lines, raw, out = json.load(open(a[0], encoding='utf-8')), a[1], a[2]
    os.makedirs(out, exist_ok=True); dur = {}
    for i, L in enumerate(lines):
        fx = L.get('fx', preset)
        if fx == 'psst': w, d = psst(seed=100 + i)
        else:
            if fx not in PRESETS: sys.exit(f"voice_fx.py: line {L['id']}: unknown fx {fx!r}")
            x, sr = sf.read(os.path.join(raw, L['id'] + '.wav'))
            w, d = process(x, sr, seed=100 + i, **PRESETS[fx])      # seeded per line: one line's change never reshuffles another
        sf.write(os.path.join(out, L['id'] + '.wav'), w.astype(np.float32), SR); dur[L['id']] = round(d, 3)
        print(f"{L['id']} {fx:8s} {d:5.2f}s  {L.get('text', '')}")
    json.dump(dur, open(os.path.join(out, 'dur.json'), 'w'), indent=1)

if __name__ == '__main__':
    main()
