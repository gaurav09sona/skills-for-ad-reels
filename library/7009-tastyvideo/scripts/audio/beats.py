"""Drum kit, grooves and the master chain for beat-driven scores (motivational shorts, montages, trailers).
Everything is synthesised (numpy/scipy), mono float arrays at sfx.SR. Use with sfx.add(buf, x, at, gain, pan).

  from audio import beats as BX
  kit = BX.Kit(seed=3)                              # kick, clap, bigsnare, snare, hat, ohat, tom, taiko, crash
  dr = BX.Drums(n_samples, bpm=84)                  # a stereo drum buffer + the log of groove kicks
  dr.groove(beat, 4, 'drive', v=0.9, fill=True)     # one bar from beat `beat`: soft | dark | drive | peak | pound
  dr.hit(t, kit.crash(0.9), g=0.7, pan=-0.2)        # any single hit at time t (seconds)
  DR = dr.bus()                                     # saturate, high-pass 70 Hz, -4 dB under 120 Hz
  M  = BX.pump(M, dr.kicks, depth_db=5)             # the score ducks under every groove kick (the pump)
  mix = BX.glue(mix); mix = BX.master(mix, makeup_db=3.6, ceiling=0.70)   # then render/mux.sh

Grooves (beats inside a 4-beat bar):
  soft   kick 0, 2.5; light clap 1, 3; 8th hats                               (mornings, echoes, quiet builds)
  dark   boom-bap: kick 0, 1.75, 2.5; clap+snare 1, 3; 8th hats              (the bad nights, the villain's scene)
  drive  kick 0, 0.75, 2, 2.5; clap+snare 1, 3; taiko 0; accented 16th hats (the work montage)
  peak   drive + kick 3.5, open hats 1.5/3.5, taiko 2, clap 3.75           (the montage's last phrase, the payoff)
  pound  kick on every 8th, taiko 0/2, snare 1/3, 16th hats                 (the climax temptation)
  fill=True adds a tom run + snare crescendo on beat 3 (use on the last bar of each 4-bar phrase); add a crash on
  every phrase start.

Lessons baked in (FOCUS, Oct 2026):
- A 47 Hz kick gave the mix 10 % energy under 60 Hz and only 44 % in the phone band: the kick here is 56 Hz with a
  180 Hz knock, and bus() high-passes and shelves the drums so the beat reads on phone speakers.
- Kicks drowned in the pad until the score was ducked under each one (pump): kick-band peak over median rose from
  about 5 to 8 dB.
- Dense drums pushed the loudness range to 14 LU; mux.sh's -14 LUFS pass (LRA target 11) then went dynamic and
  overshot to +3 dBTP. glue() (slow 2.5:1 over the 70th-percentile level) brought it to about 9-10 LU, and master()
  hands mux.sh a mix already at about -14 LUFS with true peak under -1.2 dB, so the normaliser stays linear.
  Measure the mix with ffmpeg ebur128 before muxing; aim I -14 +-0.5, LRA <= 10, true peak <= -1.5.
"""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
from . import sfx as X

SR = X.SR
def t_(d): return np.arange(int(round(d * SR))) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def fade(x, a=0.0005, r=0.02):
    n = len(x); ia, ir = min(n, int(a * SR)), min(n, int(r * SR))
    if ia: x[:ia] *= np.linspace(0, 1, ia)
    if ir: x[-ir:] *= np.linspace(1, 0, ir)
    return x

class Kit:
    def __init__(self, seed=3): self.rng = np.random.default_rng(seed)
    def _n(self, n): return self.rng.standard_normal(n)
    def kick(self, v=1.0):
        """punchy kick: 186 -> 56 Hz drop, saturated body, a 180 Hz knock (the part phones play), a click"""
        d = 0.6; tt = t_(d); f = 56 + 130 * np.exp(-tt / 0.024)
        body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.24)
        knock = np.sin(2 * np.pi * 180 * tt) * np.exp(-tt / 0.03) * 0.5
        x = np.tanh(body * 2.4) / np.tanh(2.4) + knock + hp(self._n(len(tt)), 2500) * np.exp(-tt / 0.004) * 0.45
        return fade(x * v, 0.0005, 0.03)
    def snare(self, v=1.0):
        d = 0.35; tt = t_(d)
        x = bp(self._n(len(tt)), 1500, 7000) * np.exp(-tt / 0.07) + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt / 0.04) * 0.7
        return fade(x * v * 0.8, 0.0005, 0.03)
    def clap(self, v=1.0):
        d = 0.4; tt = t_(d); e = np.zeros_like(tt)
        for o in (0.0, 0.011, 0.023): e += (tt >= o) * np.exp(-np.maximum(tt - o, 0) / 0.006)
        e += (tt >= 0.03) * np.exp(-np.maximum(tt - 0.03, 0) / 0.13) * 0.55
        return fade(bp(self._n(len(tt)), 900, 6500) * e * v, 0.0005, 0.03)
    def bigsnare(self, v=1.0):
        """the backbeat: snare + clap + a body thump"""
        tt = t_(0.4); body = np.sin(2 * np.pi * np.cumsum(220 * np.exp(-tt / 0.03) + 170) / SR) * np.exp(-tt / 0.06) * 0.6
        x = np.zeros(len(tt)); sn = self.snare(1.0); cl = self.clap(0.9); x[:len(sn)] += sn[:len(tt)]; x[:len(cl)] += cl[:len(tt)]
        return fade((x + body) * v, 0.0005, 0.03)
    def hat(self, v=1.0):
        d = 0.08; tt = t_(d); return fade(hp(self._n(len(tt)), 7000) * np.exp(-tt / 0.015) * v * 0.5, 0.0005, 0.01)
    def ohat(self, v=1.0):
        d = 0.35; tt = t_(d); return fade(hp(self._n(len(tt)), 6500) * np.exp(-tt / 0.09) * v * 0.45, 0.0005, 0.03)
    def tom(self, f0=140, v=1.0):
        d = 0.5; tt = t_(d); f = f0 * (1 + 0.5 * np.exp(-tt / 0.03))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.18) + lp(self._n(len(tt)), 1800) * np.exp(-tt / 0.03) * 0.4
        return fade(np.tanh(x * 1.5) * v, 0.0005, 0.03)
    def taiko(self, v=1.0, f0=95):
        d = 0.9; tt = t_(d); f = f0 * (1 + 0.6 * np.exp(-tt / 0.02))
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.25) + lp(self._n(len(tt)), 900) * np.exp(-tt / 0.05) * 0.6
        return fade(x * v, 0.0005, 0.05)
    def crash(self, v=1.0): return X.crash(v)

class Drums:
    """a stereo drum buffer on a beat grid; groove() writes bars, every groove kick is logged for pump()"""
    def __init__(self, n_samples, bpm, kit=None):
        self.buf = np.zeros((n_samples, 2)); self.bt = 60 / bpm; self.kit = kit or Kit(); self.kicks = []
    def hit(self, t, x, g=1.0, pan=0.0): X.add(self.buf, x, t, g, pan)
    def groove(self, b, nb, kind, v=1.0, fill=False):
        K = self.kit
        def at(k, x, g=1.0, pan=0.0):
            if k < nb - 1e-6: self.hit((b + k) * self.bt, x, g * v, pan)
        def kk(k, vel):
            if k < nb - 1e-6: self.hit((b + k) * self.bt, K.kick(vel), v); self.kicks.append(((b + k) * self.bt, vel * v))
        if kind == 'soft':
            kk(0, 0.7); kk(2.5, 0.5); at(1, K.clap(0.45)); at(3, K.clap(0.5))
            for e in range(int(nb * 2)): at(e / 2, K.hat(0.35 if e % 2 else 0.5), 1.0, 0.3)
        elif kind == 'dark':
            kk(0, 0.85); kk(1.75, 0.45); kk(2.5, 0.7); at(1, K.bigsnare(0.6)); at(3, K.bigsnare(0.65))
            for e in range(int(nb * 2)): at(e / 2, K.hat(0.45 if e % 2 else 0.7), 1.0, 0.3)
        elif kind == 'pound':
            for e in range(int(nb * 2)): kk(e / 2, 1.0 if e % 2 == 0 else 0.75)
            at(0, K.taiko(0.9)); at(2, K.taiko(0.8, 110)); at(1, K.bigsnare(0.9)); at(3, K.bigsnare(0.95))
            for e in range(int(nb * 4)): at(e / 4, K.hat(0.55 if e % 2 else 0.85), 1.0, 0.35)
        elif kind in ('drive', 'peak'):
            kk(0, 1.0); kk(0.75, 0.6); kk(2, 0.9); kk(2.5, 0.75)
            at(1, K.bigsnare(0.9)); at(3, K.bigsnare(1.0)); at(0, K.taiko(0.6), 0.8)
            for e in range(int(nb * 4)): at(e / 4, K.hat([0.85, 0.35, 0.55, 0.35][e % 4]), 1.0, 0.3)
            if kind == 'peak':
                kk(3.5, 0.7); at(1.5, K.ohat(0.6), 1.0, -0.3); at(3.5, K.ohat(0.6), 1.0, -0.3); at(2, K.taiko(0.6, 120), 0.8); at(3.75, K.clap(0.5))
        else: raise ValueError(f'unknown groove {kind!r}')
        if fill:
            for k, f0 in enumerate([180, 160, 140, 120]): at(3 + k * 0.25, K.tom(f0, 0.8 + 0.05 * k), 1.0, 0.3 - 0.2 * k)
            for k in range(4): at(3 + k * 0.25, K.snare(0.3 + 0.12 * k), 0.8)
    def bus(self, drive=2.2, hp_hz=70, shelf=0.4):
        """the drum bus: soft saturation (dense, loud hits), high-pass, about -4 dB under 120 Hz"""
        DR = self.buf; pk = np.max(np.abs(DR)) + 1e-9
        DR = np.tanh(DR / pk * drive) * pk / drive
        DR = np.stack([hp(hp(DR[:, i], hp_hz), hp_hz) for i in (0, 1)], 1)
        return DR - np.stack([lp(DR[:, i], 120) for i in (0, 1)], 1) * shelf

def pump(M, kicks, depth_db=5.0, attack=0.005, release=0.14):
    """duck a stereo buffer under each logged kick: down in `attack`, back over `release` (scaled by kick velocity)"""
    n = len(M); env = np.zeros(n)
    for tk, vk in kicks:
        i = int(tk * SR)
        if i >= n: continue
        m = min(n - i, int(0.6 * SR)); tt = np.arange(m) / SR
        env[i:i + m] = np.maximum(env[i:i + m], min(1, vk) * np.where(tt < attack, tt / attack, np.exp(-(tt - attack) / release)))
    return M * (10 ** (-depth_db * env / 20))[:, None]

def duck_spans(M, spans, depth_db=6.0, pre=0.08, post=0.15, smooth=0.12):
    """duck a stereo buffer under (t0, t1) spans, e.g. voice lines"""
    d = np.zeros(len(M))
    for a, b in spans: d[max(0, int((a - pre) * SR)): int((b + post) * SR)] = 1.0
    d = uniform_filter1d(d, max(1, int(smooth * SR)))
    return M * (10 ** (-depth_db * d / 20))[:, None]

def glue(mix, ratio=2.5, window=0.4, pct=70):
    """slow whole-mix compressor: 2.5:1 above the loud scenes' level (70th percentile of a 0.4 s RMS)"""
    env = np.sqrt(uniform_filter1d((mix ** 2).mean(axis=1), int(window * SR)) + 1e-12)
    thr = np.percentile(env, pct)
    g = np.where(env > thr, (env / thr) ** (1 / ratio - 1), 1.0)
    return mix * uniform_filter1d(g, int(0.05 * SR))[:, None]

def master(mix, makeup_db=3.6, ceiling=0.70):
    """make-up gain then the sfx limiter. The ceiling sits low (0.70) because saturated drums make inter-sample peaks
    the sample limiter cannot see; with it the true peak lands near -1.5 dBTP"""
    mix = mix - mix.mean(axis=0)
    mix = mix * 10 ** (makeup_db / 20)
    return np.stack([X.limit(mix[:, i], ceiling) for i in (0, 1)], 1)
