"""Synthesise a starter sound-design kit into assets/sfx/ (no downloads, no API keys).
Names match the cue names the engine emits: whoosh, whoosh_in, swish, impact, sub, tick, pop, riser.
Replace any file with a better recorded sample of the same name whenever you have one.
usage: python tools/sfx.py"""
import numpy as np, wave, pathlib

SR = 48000
out = pathlib.Path("assets/sfx"); out.mkdir(parents=True, exist_ok=True)
rs = np.random.RandomState(7)

def env(n, a, r, curve=2.0):
    t = np.linspace(0, 1, n); peak = a
    e = np.where(t < peak, (t / max(peak, 1e-6)) ** curve, ((1 - t) / max(1 - peak, 1e-6)) ** r)
    return e

def lowpass_sweep(x, f0, f1, q=0.8):
    # one-pole pair swept in frequency (state-variable filter), gives the "air moving" whoosh colour
    n = len(x); f = np.geomspace(f0, f1, n); lp = bp = 0.0; y = np.zeros(n)
    for i in range(n):
        k = 2 * np.sin(np.pi * min(f[i], SR * 0.24) / SR)
        lp += k * bp; hp = x[i] - lp - q * bp; bp += k * hp; y[i] = bp
    return y

def save(name, x, gain=0.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * gain
    st = np.stack([x, np.roll(x, 37)], axis=1)            # tiny offset = cheap stereo width
    with wave.open(str(out / f"{name}.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())
    print("wrote", out / f"{name}.wav", f"{len(x) / SR:.2f}s")

def noise(n): return rs.randn(n)

# whoosh: band-passed noise sweeping up then down, peak in the middle (sits on the seam of a cut)
n = int(SR * 0.6); x = lowpass_sweep(noise(n), 300, 5000, 0.5) * env(n, 0.55, 2.2, 2.5)
save("whoosh", x, 0.8)
# whoosh_in: rising, peak late (push-in / dive), with a low body underneath
n = int(SR * 0.75); t = np.arange(n) / SR
x = lowpass_sweep(noise(n), 200, 7000, 0.45) * env(n, 0.78, 3.0, 3.0)
x += 0.5 * np.sin(2 * np.pi * np.cumsum(np.geomspace(50, 110, n)) / SR) * env(n, 0.8, 4, 2)
save("whoosh_in", x, 0.85)
# swish: short, bright (strike-through, small moves)
n = int(SR * 0.22); x = lowpass_sweep(noise(n), 1500, 9000, 0.6) * env(n, 0.4, 2.5, 2)
save("swish", x, 0.5)
# impact: pitch-dropping sine thump + short noise crack (lands on a keyword)
n = int(SR * 0.7); t = np.arange(n) / SR
f = 46 + 110 * np.exp(-t * 28); body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6.5)
crack = lowpass_sweep(noise(n), 4000, 600, 0.9) * np.exp(-t * 45) * 0.5
save("impact", np.tanh((body + crack) * 1.6), 0.9)
# sub: softer, longer low drop (logo / final line)
n = int(SR * 1.4); t = np.arange(n) / SR
f = 38 + 50 * np.exp(-t * 9); save("sub", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.0), 0.9)
# tick: UI click (typing, counters)
n = int(SR * 0.05); t = np.arange(n) / SR
save("tick", (np.sin(2 * np.pi * 2400 * t) + 0.4 * noise(n)) * np.exp(-t * 160), 0.35)
# pop: rounded blip (cards, pills, small reveals)
n = int(SR * 0.14); t = np.arange(n) / SR
f = 320 + 500 * np.exp(-t * 40); save("pop", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 32), 0.5)
# riser: 1.5 s noise + tone build (put it BEFORE a reveal; cut it dead on the hit)
n = int(SR * 1.5); t = np.arange(n) / SR
x = lowpass_sweep(noise(n), 250, 9000, 0.4) * (t / t[-1]) ** 2.2
x += 0.3 * np.sin(2 * np.pi * np.cumsum(np.geomspace(110, 440, n)) / SR) * (t / t[-1]) ** 2
x[-int(SR * 0.01):] *= np.linspace(1, 0, int(SR * 0.01)); save("riser", x, 0.6)
