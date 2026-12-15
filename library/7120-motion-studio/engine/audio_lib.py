"""Audio DSP for the motion engine.

Decode and write audio, BS.1770 loudness, a true-peak look-ahead limiter and
mastering chain, rubberband time-stretch, filters, a noise-IR hall, music
theory helpers, the voice library scores are written with, and a seeded SFX
library.

Ported and merged from two shipped pipelines:
  - a 15 s Meta ad: SFX library, BS.1770 meter, 4x
    oversampled look-ahead limiter, rubberband stretch, STFT low-pass sweep.
  - a sermon series bumper: legato strings, formant choir, glass
    pads, sub, air swells, 4.6 s noise hall, breathing dip.

Determinism: nothing here touches a global random state. Every random source
takes an explicit integer seed (score.py derives them from the timeline slug
with seed_from), so two builds of the same timeline are byte-identical.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import wave
from pathlib import Path
from typing import Callable

import numpy as np
import scipy.signal as sg
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from common import require_tool

SR = 48000


# ---------------------------------------------------------------- small helpers
def seed_from(*parts) -> int:
    """Stable seed from any parts. Python's hash() is salted per process, so never use it for seeds."""
    digest = hashlib.sha256("\x1f".join(str(p) for p in parts).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "little") >> 1


def as_stereo(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        return np.stack([x, x], axis=1)
    if x.shape[1] == 1:
        return np.repeat(x, 2, axis=1)
    if x.shape[1] != 2:
        raise ValueError(f"expected mono or stereo audio, got {x.shape[1]} channels")
    return x


def pan_gains(pan: float) -> tuple[float, float]:
    """Constant-power pan, unity at centre: -1 = hard left, +1 = hard right."""
    a = (float(np.clip(pan, -1.0, 1.0)) + 1.0) * np.pi / 4
    return float(np.cos(a) * np.sqrt(2)), float(np.sin(a) * np.sqrt(2))


def place(bus: np.ndarray, sig: np.ndarray, t0: float, sr: int = SR, gain: float = 1.0, pan: float = 0.0) -> None:
    """Mix `sig` (mono or stereo) into the stereo `bus` starting at t0 seconds; clips at both ends."""
    s = as_stereo(sig)
    if pan:
        gl, gr = pan_gains(pan)
        s = s * np.array([gl, gr])
    i0 = int(round(t0 * sr))
    j0, j1 = max(0, i0), min(len(bus), i0 + len(s))
    if j1 > j0:
        bus[j0:j1] += gain * s[j0 - i0:j1 - i0]


def envelope(n: int, sr: int, attack: float, release: float, curve: float = 2.0) -> np.ndarray:
    """Power-curve attack, then a cos^2 release over the last `release` seconds."""
    env = np.ones(n)
    a = max(1, min(n, int(attack * sr)))
    r = max(1, min(n, int(release * sr)))
    env[:a] = np.linspace(0.0, 1.0, a) ** curve
    env[n - r:] *= np.cos(np.linspace(0.0, np.pi / 2, r)) ** 2
    return env


def env_curve(points: list[tuple[float, float]], n: int, sr: int = SR) -> np.ndarray:
    """Piecewise-linear automation from [(t, value), ...], held flat outside the points."""
    ts, vs = zip(*sorted(points))
    return np.interp(np.arange(n) / sr, ts, vs)


def breathing_dip(n: int, sr: int, t_cue: float, depth_db: float = -11.0,
                  fall: float = 0.4, hold: float = 0.4, rise: float = 0.2) -> np.ndarray:
    """Gain curve that lets the music breathe out before a big moment and open back up on it.

    The level eases down over `fall`, holds at depth, then rises over `rise`
    to arrive back at 1.0 exactly on t_cue (one sermon bumper: -11 dB, 1 s before the title).
    """
    t = np.arange(n) / sr
    t_in = t_cue - (fall + hold + rise)
    down = np.sin(np.clip((t - t_in) / fall, 0, 1) * np.pi / 2) ** 2
    up = np.sin(np.clip((t - (t_cue - rise)) / rise, 0, 1) * np.pi / 2) ** 2
    return 1.0 - (1.0 - 10 ** (depth_db / 20)) * down * (1.0 - up)


def duck_curve(key: np.ndarray, sr: int, depth_db: float, attack: float = 0.02, release: float = 0.4,
               lookahead: float = 0.05, floor_db: float = -50.0, range_db: float = 30.0) -> np.ndarray:
    """Gain curve (one value per sample of `key`) that dips by depth_db wherever `key`, usually a
    voiceover, is active.

    Active means the key's 10 ms RMS is above max(floor_db, its loudest frame - range_db). The
    duck leads the key by `lookahead`, so it is in place when the first word lands, comes in
    over `attack` and lets go over `release`, so the pauses between words do not pump the music.
    """
    power = (as_stereo(key) ** 2).mean(axis=1)
    rate = 1000
    hop = sr // rate
    level = 10 * np.log10(uniform_filter1d(power, size=int(0.01 * sr))[::hop] + 1e-20)
    active = (level > max(floor_db, level.max() - range_db)).astype(np.float64)
    lead = int(round(lookahead * rate))
    if lead:
        active = np.concatenate([active[lead:], np.zeros(min(lead, len(active)))])
    up, down = 1 - np.exp(-1 / (attack * rate)), 1 - np.exp(-1 / (release * rate))
    env, cur = np.empty(len(active)), 0.0
    for i, v in enumerate(active):  # 1 kHz control rate keeps this loop cheap
        cur += (up if v > cur else down) * (v - cur)
        env[i] = cur
    return np.interp(np.arange(len(power)), np.arange(len(env)) * hop, 10 ** (depth_db * env / 20))


def _normalize(x: np.ndarray) -> np.ndarray:
    peak = np.abs(x).max()
    return x / peak if peak > 0 else x


# ---------------------------------------------------------------- decode / encode
def load_audio(path: str | Path, sr: int = SR) -> np.ndarray:
    """Decode any audio (or video) file to float32 stereo at `sr` through ffmpeg.

    ffmpeg probes the content, not the extension, so MP3 data saved as .wav
    (how a vidIQ export arrived) decodes correctly. Mono is duplicated, surround is downmixed.
    """
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"audio file not found: {path}")
    cmd = [require_tool("ffmpeg"), "-hide_banner", "-loglevel", "error", "-nostdin", "-i", str(path),
           "-vn", "-sn", "-dn", "-ac", "2", "-ar", str(sr), "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1"]
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg could not decode {path}: {res.stderr.decode(errors='replace').strip()}")
    x = np.frombuffer(res.stdout, dtype="<f4").reshape(-1, 2).copy()
    if not len(x):
        raise RuntimeError(f"{path} has no audio")
    return x


def write_wav(path: str | Path, x: np.ndarray, sr: int = SR) -> None:
    """Write 16-bit PCM stereo (mono input is duplicated). Rounds to nearest, clips at full scale.

    Writes to a temp file first, so an interrupted build never leaves a truncated score.wav.
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.round(np.clip(as_stereo(x), -1.0, 1.0) * 32767.0).astype("<i2")
    tmp = path.with_name(path.name + ".tmp")
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())
    os.replace(tmp, path)


# ---------------------------------------------------------------- music theory
_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_SHARP_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
_FLAT_NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
MAJOR_SCALE = (0, 2, 4, 5, 7, 9, 11)
MINOR_SCALE = (0, 2, 3, 5, 7, 8, 10)

# Chord qualities as semitones above the root (9ths sit an octave up).
CHORD_QUALITIES: dict[str, tuple[int, ...]] = {
    "": (0, 4, 7), "maj": (0, 4, 7), "M": (0, 4, 7),
    "m": (0, 3, 7), "min": (0, 3, 7), "-": (0, 3, 7),
    "dim": (0, 3, 6), "aug": (0, 4, 8), "+": (0, 4, 8), "5": (0, 7),
    "sus2": (0, 2, 7), "sus4": (0, 5, 7), "sus": (0, 5, 7),
    "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9),
    "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "M7": (0, 4, 7, 11),
    "m7": (0, 3, 7, 10), "min7": (0, 3, 7, 10), "mmaj7": (0, 3, 7, 11),
    "dim7": (0, 3, 6, 9), "m7b5": (0, 3, 6, 10), "7sus4": (0, 5, 7, 10),
    "9": (0, 4, 7, 10, 14), "maj9": (0, 4, 7, 11, 14), "m9": (0, 3, 7, 10, 14),
    "add9": (0, 4, 7, 14), "madd9": (0, 3, 7, 14), "add2": (0, 2, 4, 7),
    "m11": (0, 3, 7, 10, 14, 17),
}
_CHORD_RE = re.compile(r"^([A-G])([#b]?)([^/]*?)(?:/([A-G])([#b]?))?$")
_NOTE_RE = re.compile(r"^([A-Ga-g])([#b]?)(-?\d+)$")
_KEY_RE = re.compile(r"^\s*([A-Ga-g])([#b]?)\s*(m|min|minor|maj|major)?\s*$")


def _pc(letter: str, accidental: str) -> int:
    return (_PC[letter.upper()] + {"#": 1, "b": -1, "": 0}[accidental]) % 12


def midi_hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def note_midi(name: str) -> int:
    """'G3' -> 55, 'F#2' -> 42, 'Bb4' -> 70 (C4 = 60)."""
    m = _NOTE_RE.match(name.strip())
    if not m:
        raise ValueError(f"bad note name '{name}' (expected like G3, F#2, Bb4)")
    return 12 * (int(m[3]) + 1) + _pc(m[1], m[2])


def note_hz(name: str) -> float:
    return midi_hz(note_midi(name))


def parse_chord(symbol: str) -> tuple[int, tuple[int, ...], int | None]:
    """'D/F#' -> (root pitch class 2, intervals (0, 4, 7), bass pitch class 6)."""
    m = _CHORD_RE.match(symbol.strip())
    if not m or m[3] not in CHORD_QUALITIES:
        known = ", ".join(q or "(major)" for q in CHORD_QUALITIES)
        raise ValueError(f"unknown chord '{symbol}' (root A-G, optional #/b, quality one of: {known}, optional /bass)")
    bass = _pc(m[4], m[5]) if m[4] else None
    return _pc(m[1], m[2]), CHORD_QUALITIES[m[3]], bass


def chord_freqs(symbol: str, octave: int = 3) -> list[float]:
    """Close-position chord with its root in `octave` ('G' -> G3 B3 D4); a slash bass goes an octave below."""
    root, intervals, bass = parse_chord(symbol)
    base = 12 * (octave + 1) + root
    notes = [base + i for i in intervals]
    if bass is not None:
        notes.append(12 * octave + bass)
    return [midi_hz(n) for n in sorted(notes)]


def chord_pcs(symbol: str) -> list[int]:
    """Pitch classes of a chord in voicing order (root, third, fifth, extensions), no duplicates."""
    root, intervals, _ = parse_chord(symbol)
    out: list[int] = []
    for i in intervals:
        pc = (root + i) % 12
        if pc not in out:
            out.append(pc)
    return out


def parse_key(key: str) -> tuple[int, bool]:
    """'G' -> (7, False); 'Em', 'E minor', 'Ebm' -> minor keys."""
    m = _KEY_RE.match(key or "")
    if not m:
        raise ValueError(f"bad key '{key}' (expected like G, Em, Bb major, F# minor)")
    return _pc(m[1], m[2]), m[3] in ("m", "min", "minor")


def pc_name(pc: int, flats: bool = False) -> str:
    return (_FLAT_NAMES if flats else _SHARP_NAMES)[pc % 12]


def prefers_flats(tonic: int, minor: bool) -> bool:
    """Spell chord roots the way the key signature does."""
    major_tonic = (tonic + 3) % 12 if minor else tonic
    return major_tonic in (5, 10, 3, 8, 1, 6)  # F Bb Eb Ab Db Gb


def pentatonic(tonic: int, minor: bool) -> list[int]:
    return [(tonic + s) % 12 for s in ((0, 3, 5, 7, 10) if minor else (0, 2, 4, 7, 9))]


# ---------------------------------------------------------------- filters
def _butter(kind: str, fc, sr: int, order: int = 2) -> np.ndarray:
    nyq_cap = 0.45 * sr
    if isinstance(fc, (list, tuple)):
        fc = [min(max(float(f), 10.0), nyq_cap) for f in fc]
    else:
        fc = min(max(float(fc), 10.0), nyq_cap)
    return sg.butter(order, fc, btype=kind, fs=sr, output="sos")


def lowpass(x: np.ndarray, sr: int, fc: float, order: int = 2) -> np.ndarray:
    return sg.sosfilt(_butter("low", fc, sr, order), x, axis=0)


def highpass(x: np.ndarray, sr: int, fc: float, order: int = 2) -> np.ndarray:
    return sg.sosfilt(_butter("high", fc, sr, order), x, axis=0)


def bandpass(x: np.ndarray, sr: int, lo: float, hi: float, order: int = 2) -> np.ndarray:
    return sg.sosfilt(_butter("band", [lo, hi], sr, order), x, axis=0)


def _bandnoise(rng: np.random.Generator, n: int, sr: int, lo: float, hi: float, channels: int = 1) -> np.ndarray:
    shape = (n,) if channels == 1 else (n, channels)
    return bandpass(rng.standard_normal(shape), sr, lo, hi)


def swept_filter(x: np.ndarray, sr: int, fc: np.ndarray, btype: str = "low", q: float = 1.2,
                 order: int = 2, block: int = 256) -> np.ndarray:
    """IIR filter whose cutoff follows the per-sample curve `fc`, redesigned every `block` samples
    with the filter state carried across, so noise sweeps stay smooth (whooshes, air swells).
    btype 'band' uses a band of width set by q around fc."""
    x = np.asarray(x, dtype=np.float64)
    out = np.empty_like(x)
    zi = None
    for i in range(0, len(x), block):
        f = float(fc[min(len(fc) - 1, i + block // 2)])
        if btype == "band":
            sos = _butter("band", [f / (1 + 1 / q), f * (1 + 1 / q)], sr, order)
        else:
            sos = _butter(btype, f, sr, order)
        if zi is None:
            zi = np.zeros((sos.shape[0], 2) + x.shape[1:])
        out[i:i + block], zi = sg.sosfilt(sos, x[i:i + block], axis=0, zi=zi)
    return out


def lowpass_automation(x: np.ndarray, sr: int, cutoff_at: Callable[[np.ndarray], np.ndarray],
                       order: int = 3, nperseg: int = 2048, noverlap: int = 1536) -> np.ndarray:
    """Time-varying low-pass by STFT masking (an ad finale).

    cutoff_at(frame_times) returns a cutoff in Hz per STFT frame; inf (or >= sr/2) means
    fully open, so untouched regions reconstruct to within float precision.
    """
    x = np.asarray(x, dtype=np.float64)
    two_d = x if x.ndim == 2 else x[:, None]
    f, tt, z = sg.stft(two_d.T, fs=sr, nperseg=nperseg, noverlap=noverlap)
    fc = np.asarray(cutoff_at(tt), dtype=np.float64)
    fc = np.where(fc >= sr / 2, np.inf, np.maximum(fc, 1.0))
    mask = 1.0 / np.sqrt(1.0 + (f[:, None] / fc[None, :]) ** (2 * order))
    _, y = sg.istft(z * mask[None], fs=sr, nperseg=nperseg, noverlap=noverlap)
    y = y.T[:len(two_d)]
    if len(y) < len(two_d):
        y = np.pad(y, ((0, len(two_d) - len(y)), (0, 0)))
    return y if x.ndim == 2 else y[:, 0]


def lowpass_sweep(x: np.ndarray, sr: int, t0: float, t1: float, f0: float, f1: float,
                  order: int = 3, curve: float = 1.0) -> np.ndarray:
    """Low-pass that glides from f0 at t0 to f1 at t1 (log-frequency, shaped by `curve`) and holds f1.

    Audio before t0 is untouched. Use f0 near 20 kHz to start from an open filter.
    """
    span = max(t1 - t0, 1e-9)

    def cutoff(tt: np.ndarray) -> np.ndarray:
        u = np.clip((tt - t0) / span, 0.0, 1.0) ** curve
        return np.where(tt < t0, np.inf, f0 * (f1 / f0) ** u)

    return lowpass_automation(x, sr, cutoff, order)


# ---------------------------------------------------------------- reverb
def reverb_ir(sr: int, decay_s: float, seed: int, predelay: float = 0.02, damp_hz: float = 4200.0) -> np.ndarray:
    """Stereo hall impulse response from seeded noise.

    Each channel gets its own noise (a wide, decorrelated tail). The envelope
    reaches -60 dB at decay_s; lows ring 15% longer and highs half as long, like
    a real room, then an air-absorption low-pass and a pre-delay. Unit energy per channel.
    """
    rng = np.random.default_rng(seed)
    m = int(decay_s * 1.15 * sr)
    t = np.arange(m)[:, None] / sr
    noise = rng.standard_normal((m, 2))
    lo = lowpass(noise, sr, 350.0)
    hi = highpass(noise, sr, 3500.0)
    mid = noise - lo - hi
    ir = (lo * np.exp(-6.91 * t / (decay_s * 1.15)) + mid * np.exp(-6.91 * t / decay_s)
          + hi * np.exp(-6.91 * t / (decay_s * 0.5)))
    ir = lowpass(ir, sr, damp_hz)
    soft = int(0.002 * sr)
    ir[:soft] *= np.linspace(0.0, 1.0, soft)[:, None]
    ir = np.concatenate([np.zeros((int(predelay * sr), 2)), ir])
    return ir / np.sqrt((ir ** 2).sum(axis=0, keepdims=True))


def reverb(x: np.ndarray, sr: int, decay_s: float, mix: float, seed: int, dry: float = 1.0,
           predelay: float = 0.02, damp_hz: float = 4200.0) -> np.ndarray:
    """dry*x + mix*(x through a seeded noise hall). Stereo out, same length as x.

    Leave room at the end of x if the tail matters (score.py renders loops long, then wraps).
    Use dry=0 for a pure-wet send return.
    """
    xs = as_stereo(x)
    ir = reverb_ir(sr, decay_s, seed, predelay, damp_hz)
    wet = np.stack([sg.fftconvolve(xs[:, c], ir[:, c])[:len(xs)] for c in range(2)], axis=1)
    return dry * xs + mix * wet


# ---------------------------------------------------------------- loudness (ITU-R BS.1770-4)
def _k_weighting_sos(sr: int) -> np.ndarray:
    """K-weighting (high shelf + RLB high-pass) for any sample rate.

    Same analog-matched design as libebur128; at 48 kHz it reproduces the BS.1770 coefficient tables.
    """
    f0, gain_db, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = np.tan(np.pi * f0 / sr)
    vh = 10 ** (gain_db / 20)
    vb = vh ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    shelf = [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0,
             1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    f0, q = 38.13547087602444, 0.5003270373238773
    k = np.tan(np.pi * f0 / sr)
    a0 = 1 + k / q + k * k
    rlb = [1.0, -2.0, 1.0, 1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    return np.array([shelf, rlb])


def integrated_loudness(x: np.ndarray, sr: int = SR) -> float:
    """Integrated loudness in LUFS (BS.1770-4): K-weighting, 400 ms blocks with 75% overlap,
    -70 LUFS absolute gate, then a gate 10 LU under the absolute-gated level. -inf for silence."""
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    y = sg.sosfilt(_k_weighting_sos(sr), x, axis=0)
    blk, hop = int(round(0.4 * sr)), int(round(0.1 * sr))
    if len(y) < blk:
        return float("-inf")
    csum = np.concatenate([np.zeros((1, y.shape[1])), np.cumsum(y ** 2, axis=0)])
    starts = np.arange(0, len(y) - blk + 1, hop)
    z = ((csum[starts + blk] - csum[starts]) / blk).sum(axis=1)
    with np.errstate(divide="ignore"):
        lk = -0.691 + 10 * np.log10(z)
    gated = z[lk > -70.0]
    if not len(gated):
        return float("-inf")
    rel = -0.691 + 10 * np.log10(gated.mean()) - 10.0
    final = z[(lk > -70.0) & (lk > rel)]
    return float(-0.691 + 10 * np.log10(final.mean()))


def _oversampled_peaks(x: np.ndarray) -> np.ndarray:
    """Per-sample peak magnitude over all channels, read on a 4x oversampled copy (inter-sample overs)."""
    x = x if x.ndim == 2 else x[:, None]
    up = np.abs(sg.resample_poly(x, 4, 1, axis=0)).max(axis=1)
    return np.maximum(up[:4 * len(x)].reshape(len(x), 4).max(axis=1), np.abs(x).max(axis=1))


def true_peak_db(x: np.ndarray, sr: int = SR) -> float:
    """True peak in dBTP from 4x oversampling."""
    x = np.asarray(x, dtype=np.float64)
    if not len(x):
        return float("-inf")
    peak = _oversampled_peaks(x).max()
    return float(20 * np.log10(peak)) if peak > 0 else float("-inf")


def limiter(x: np.ndarray, sr: int, ceiling_db: float, lookahead_ms: float = 5.0,
            release_ms: float = 80.0, *, peaks: np.ndarray | None = None) -> np.ndarray:
    """Look-ahead true-peak limiter.

    Peaks come from a 4x-oversampled copy, so inter-sample overs are caught
    (pass `peaks` to reuse a scan of the same audio). The gain reduction each
    peak needs is held for +-lookahead around it and smoothed, so it is fully
    in place when the peak arrives, then it recovers exponentially over
    release_ms. Gain never rises above 1, so audio well clear of any peak
    passes through untouched.
    """
    x = np.asarray(x, dtype=np.float64)
    pk = _oversampled_peaks(x) if peaks is None else peaks
    with np.errstate(divide="ignore"):
        need = np.maximum(0.0, 20 * np.log10(pk) - ceiling_db)  # dB of reduction each sample needs
    if not need.any():
        return x.copy()
    la = max(1, int(round(lookahead_ms * 1e-3 * sr)))
    smooth = uniform_filter1d(maximum_filter1d(need, size=2 * la + 1), size=la + 1)
    smooth[smooth < 1e-9] = 0.0  # the running mean leaves -1e-17 crumbs where it should be 0; log() would NaN
    # Instant attack, exponential release: r[i] = max(smooth[i], r[i-1] * c). In log space that is a
    # running maximum, so it vectorizes: log r[i] = max_j(log smooth[j] + a*j) - a*i with a = -log c.
    a = 1.0 / (release_ms * 1e-3 * sr)
    ramp = np.arange(len(x)) * a
    with np.errstate(divide="ignore"):
        log_r = np.maximum.accumulate(np.log(smooth) + ramp) - ramp
    reduction = np.exp(log_r)
    reduction[reduction < 1e-3] = 0.0  # a release tail under 0.001 dB is inaudible; let audio pass bit-exact
    gain = 10 ** (-reduction / 20)
    return x * (gain[:, None] if x.ndim == 2 else gain)


def _highpass_seamless(x: np.ndarray, sr: int, fc: float, loop: bool) -> np.ndarray:
    """High-pass; for loops the filter is pre-rolled on the end so the seam has no settling bump."""
    if not loop:
        return highpass(x, sr, fc)
    pre = min(len(x), sr)
    return highpass(np.concatenate([x[-pre:], x]), sr, fc)[pre:]


def _next_gain(tried: list[tuple[float, float]], target: float) -> float:
    """Next gain guess for master(). Loudness after the limiter rises monotonically with gain,
    so once two tries bracket the target, interpolate between the closest pair; until then step
    along the latest secant (slope clamped to [0.25, 1], at most 6 dB per step)."""
    below = [p for p in tried if p[1] < target]
    above = [p for p in tried if p[1] > target]
    if below and above:
        (g0, l0), (g1, l1) = max(below, key=lambda p: p[1]), min(above, key=lambda p: p[1])
        return g0 + (target - l0) * (g1 - g0) / (l1 - l0)
    gain, level = tried[-1]
    slope = 1.0
    if len(tried) >= 2 and tried[-1][0] != tried[-2][0]:
        slope = float(np.clip((tried[-1][1] - tried[-2][1]) / (tried[-1][0] - tried[-2][0]), 0.25, 1.0))
    return gain + float(np.clip((target - level) / slope, -6.0, 6.0))


def master(x: np.ndarray, sr: int, target_lufs: float, tp_db: float, fade_in: float = 0.02,
           fade_out: float = 0.4, *, loop: bool = False, hp_hz: float = 30.0, tp_margin: float = 0.3,
           max_passes: int = 8, tol: float = 0.05, max_limit_db: float = 12.0,
           stats: dict | None = None) -> np.ndarray:
    """Mastering chain: 30 Hz high-pass, fades, then gain into the true-peak limiter, repeated
    until integrated loudness is within `tol` LU of the target (2 passes for typical music,
    more only when the limiter is working hard).

    The limiter ceiling sits tp_margin dB under tp_db so other meters (ffmpeg, AAC
    encoders) still read under the ceiling. The limiter never takes more than max_limit_db
    off the peaks: material too spiky to reach the target that way comes out quieter
    instead of crushed (stats["limited_db"] / stats["lufs"] tell the caller). Loops skip
    the fades. Length is preserved.
    """
    y = _highpass_seamless(as_stereo(x), sr, hp_hz, loop)
    n = len(y)
    if not loop and fade_in > 0:
        a = min(n, int(fade_in * sr))
        y[:a] *= (np.sin(np.linspace(0.0, np.pi / 2, a)) ** 2)[:, None]
    if not loop and fade_out > 0:
        r = min(n, int(fade_out * sr))
        y[n - r:] *= (np.cos(np.linspace(0.0, np.pi / 2, r)) ** 2)[:, None]
    level = integrated_loudness(y, sr)
    if not np.isfinite(level):
        return y
    ceiling = tp_db - tp_margin
    peaks = _oversampled_peaks(y)  # scanned once: the peaks of y*g are g times these
    peak_db = float(20 * np.log10(peaks.max()))
    max_gain = ceiling - peak_db + max_limit_db  # beyond this the limiter would crush
    gain_db = min(target_lufs - level, max_gain)
    tried: list[tuple[float, float]] = []
    best, best_err, best_gain = y, float("inf"), gain_db
    for _ in range(max_passes):
        g = 10 ** (gain_db / 20)
        z = limiter(y * g, sr, ceiling, peaks=peaks * g)
        level = integrated_loudness(z, sr)
        tried.append((gain_db, level))
        if abs(level - target_lufs) < best_err:
            best, best_err, best_gain = z, abs(level - target_lufs), gain_db
        if best_err < tol or (gain_db >= max_gain and level < target_lufs):
            break
        gain_db = min(_next_gain(tried, target_lufs), max_gain)
    z = best
    over = true_peak_db(z, sr) - (tp_db - 0.05)
    if over > 0:  # safety net only; the limiter normally guarantees this
        z = z * 10 ** (-over / 20)
    if stats is not None:
        stats.update(passes=len(tried), gain_db=round(best_gain, 2), lufs=round(integrated_loudness(z, sr), 2),
                     limited_db=round(max(0.0, best_gain - (ceiling - peak_db)), 2))
    return z


# ---------------------------------------------------------------- time stretch
def stretch(x: np.ndarray, sr: int, ratio: float) -> np.ndarray:
    """Tempo change by `ratio` (>1 = faster and shorter) with pitch preserved, via ffmpeg rubberband.

    Output has exactly round(len(x)/ratio) samples and stays time-aligned: an onset at t s
    lands at t/ratio s. ffmpeg's filter drops ~75 ms at end of stream, so the input is
    padded with silence and the result trimmed.
    """
    x = np.asarray(x, dtype=np.float64)
    want = int(round(len(x) / ratio))
    two_d = x if x.ndim == 2 else x[:, None]
    ch = two_d.shape[1]
    if abs(ratio - 1.0) < 1e-6:  # nothing to stretch; just honour the length contract
        y = np.pad(two_d, ((0, max(0, want - len(two_d))), (0, 0)))[:want]
        return y if x.ndim == 2 else y[:, 0]
    padded = np.concatenate([two_d, np.zeros((sr, ch))]).astype("<f4")
    cmd = [require_tool("ffmpeg"), "-hide_banner", "-loglevel", "error", "-nostdin",
           "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "-i", "pipe:0",
           "-af", f"rubberband=tempo={ratio:.8f}:transients=crisp",
           "-f", "f32le", "-ar", str(sr), "-ac", str(ch), "pipe:1"]
    res = subprocess.run(cmd, input=padded.tobytes(), capture_output=True)
    if res.returncode != 0:
        raise RuntimeError(f"rubberband stretch failed: {res.stderr.decode(errors='replace').strip()}")
    y = np.frombuffer(res.stdout, dtype="<f4").reshape(-1, ch).astype(np.float64)[:want]
    if len(y) < want:
        y = np.pad(y, ((0, want - len(y)), (0, 0)))
    return y if x.ndim == 2 else y[:, 0]


# ---------------------------------------------------------------- voices
# Every voice: voice(freqs, dur, sr=SR, seed=0, **params) -> float64 (round(dur*sr), 2).
# Levels are relative; score.py balances layers by measured loudness.
_TABLE = 4096
VOWELS = {  # (centre Hz, width Hz, gain) formants
    "ah": ((720, 230, 2.6), (1150, 260, 1.6), (2600, 400, 0.5)),
    "oo": ((300, 120, 2.6), (870, 200, 1.2), (2240, 400, 0.4)),
}


def _harmonic_table(amps: np.ndarray) -> np.ndarray:
    """One cycle of sum(amps[h-1] * sin(2 pi h phase)), plus the wrap sample for interpolation."""
    phase = np.arange(_TABLE) / _TABLE
    h = np.arange(1, len(amps) + 1)
    tab = (amps[:, None] * np.sin(2 * np.pi * h[:, None] * phase[None, :])).sum(axis=0)
    return np.append(tab, tab[0])


def _table_osc(table: np.ndarray, cycles: np.ndarray) -> np.ndarray:
    pos = (cycles % 1.0) * _TABLE
    i = pos.astype(np.int64)
    return table[i] + (pos - i) * (table[i + 1] - table[i])


_CTRL = 64  # LFOs are computed every _CTRL samples and interpolated; nothing they drive moves faster than 6 Hz


def _lfo(freq: float, phase: float, n: int, sr: int) -> np.ndarray:
    """sin(2 pi freq t + phase) for n samples, evaluated at control rate."""
    knots = np.arange(n // _CTRL + 2) * _CTRL
    return np.interp(np.arange(n), knots, np.sin(2 * np.pi * freq * knots / sr + phase))


def _ensemble(freqs, dur, sr, seed, *, attack, release, cutoff, voices, detune, vib,
              vowel=None, breath=0.0, hmax_hz=7000.0, max_h=28) -> np.ndarray:
    """Detuned section of band-limited voices (the sermon-bumper `ensemble`), wavetable-rendered.

    Saw spectra for strings, formant-weighted spectra for choir. Vibrato fades in
    over 0.6 s like a player settling in; slow bow-pressure drift keeps it alive.
    Everything here sits under 7 kHz, so it renders at half rate and is upsampled once.
    """
    rng = np.random.default_rng(seed)
    n = int(round(dur * sr))
    fold = 2 if sr >= 32000 and sr % 2 == 0 else 1
    isr, m = sr // fold, -(-n // fold)
    vib_in = np.clip(np.arange(m) / (0.6 * isr), 0.0, 1.0)
    left, right = np.zeros(m), np.zeros(m)
    for f in freqs:
        h = np.arange(1, max(1, min(max_h, int(hmax_hz / f))) + 1)
        amps = 1.0 / h
        if vowel:
            hf = f * h
            amps = amps * (0.25 + sum(g * np.exp(-((hf - fc) / bw) ** 2) for fc, bw, g in VOWELS[vowel]))
        table = _harmonic_table(amps)
        for v in range(voices):
            off = (v - (voices - 1) / 2) / max(1.0, (voices - 1) / 2)
            rate, vib_ph, ph0 = 4.6 + 1.2 * rng.random(), 6 * rng.random(), rng.random()
            drift_rate, drift_ph = 0.2 + 0.3 * rng.random(), 6 * rng.random()
            inst = f * (1 + off * detune) * (1 + vib * vib_in * _lfo(rate, vib_ph, m, isr))
            w = _table_osc(table, np.cumsum(inst) / isr + ph0)
            w *= 1 + 0.06 * _lfo(drift_rate, drift_ph, m, isr)
            ang = (off * 0.8 + 1) * np.pi / 4
            left += w * np.cos(ang)
            right += w * np.sin(ang)
    st = np.stack([left, right], axis=1) / (np.sqrt(len(freqs)) * voices)
    st = lowpass(lowpass(st, isr, cutoff), isr, cutoff * 1.6)
    if breath:
        st += breath * _bandnoise(rng, m, isr, 400.0, 3200.0, channels=2)
    st *= envelope(m, isr, attack, release)[:, None]
    return sg.resample_poly(st, fold, 1, axis=0)[:n] if fold > 1 else st


def strings(freqs, dur, sr=SR, seed=0, attack=0.5, release=0.8, cutoff=2400.0, voices=5,
            detune=0.0045, vib=0.0035) -> np.ndarray:
    """Bowed string section: detuned band-limited saws through a gentle low-pass. Legato pads and swells."""
    return _ensemble(freqs, dur, sr, seed, attack=attack, release=release, cutoff=cutoff,
                     voices=voices, detune=detune, vib=vib)


def choir(freqs, dur, sr=SR, seed=0, attack=0.6, release=1.0, cutoff=3400.0, voices=6,
          detune=0.0045, vib=0.003, vowel="ah", breath=0.02) -> np.ndarray:
    """Wordless choir: formant-weighted harmonics ('ah' or 'oo') with a touch of breath."""
    return _ensemble(freqs, dur, sr, seed, attack=attack, release=release, cutoff=cutoff,
                     voices=voices, detune=detune, vib=vib, vowel=vowel, breath=breath)


def glass_pad(freqs, dur, sr=SR, seed=0, attack=0.6, release=1.0) -> np.ndarray:
    """High bowed-glass shimmer: three detuned sines per note, spread wide, slow tremolo."""
    rng = np.random.default_rng(seed)
    n = int(round(dur * sr))
    t = np.arange(n) / sr
    left, right = np.zeros(n), np.zeros(n)
    for f in freqs:
        for d, p in ((-0.004, -0.7), (0.0, 0.0), (0.005, 0.7)):
            s = np.sin(2 * np.pi * f * (1 + d) * t + 6 * rng.random())
            s *= 1 + 0.25 * _lfo(0.7 + rng.random(), 0.0, n, sr)
            ang = (p + 1) * np.pi / 4
            left += s * np.cos(ang)
            right += s * np.sin(ang)
    st = np.stack([left, right], axis=1) / (len(freqs) * 3)
    return st * envelope(n, sr, attack, release)[:, None]


def sub(freqs, dur, sr=SR, seed=0, attack=0.3, release=0.8, harm=0.15) -> np.ndarray:
    """Sine sub on the lowest note. A little 2nd and 3rd harmonic lets phone speakers imply it."""
    f = min(freqs)
    n = int(round(dur * sr))
    w = 2 * np.pi * f * np.arange(n) / sr
    s = (np.sin(w) + harm * (0.6 * np.sin(2 * w) + 0.25 * np.sin(3 * w))) / (1 + 0.85 * harm)
    s *= envelope(n, sr, attack, release, curve=1.5)
    return np.stack([s, s], axis=1)


def air_swell(freqs, dur, sr=SR, seed=0, f_start=300.0, f_end=9000.0, curve=2.4) -> np.ndarray:
    """Soft reverse-cymbal swell: stereo noise through a rising low-pass that swells INTO its end,
    then a 40 ms fade (never a hard stop). `freqs` is ignored."""
    rng = np.random.default_rng(seed)
    n = int(round(dur * sr))
    u = np.linspace(0.0, 1.0, n)
    y = swept_filter(rng.standard_normal((n, 2)), sr, f_start * (f_end / f_start) ** (u ** 1.3), "low", order=1)
    env = u ** curve
    k = min(n, int(0.04 * sr))
    env[n - k:] *= np.linspace(1.0, 0.0, k)
    return _normalize(y) * env[:, None]


def pluck(freqs, dur, sr=SR, seed=0, decay=0.35, bright=0.75, release=0.04, hmax_hz=6000.0) -> np.ndarray:
    """Plucked string or synth bass: harmonics that die away faster the higher they are."""
    n = int(round(dur * sr))
    t = np.arange(n) / sr
    s = np.zeros(n)
    for f in freqs:
        note, total = np.zeros(n), 0.0
        for h in range(1, max(1, min(60, int(hmax_hz / f))) + 1):
            amp = bright ** (h - 1) / h ** 0.6
            note += amp * np.sin(2 * np.pi * f * h * t) * np.exp(-t / (decay / (1 + 0.45 * (h - 1))))
            total += amp
        s += note / total
    s *= envelope(n, sr, 0.0015, release, curve=1.0)
    return np.stack([s, s], axis=1) / max(1, len(freqs)) ** 0.5


def _bell_tone(freqs, n, sr, tau) -> np.ndarray:
    """Struck bell: inharmonic partials, the upper ones dying first (an ad's bell)."""
    t = np.arange(n) / sr
    s = np.zeros(n)
    for f in freqs:
        for ratio, amp, k in ((1.0, 1.0, 1.0), (2.0, 0.35, 0.6), (2.76, 0.18, 0.4), (5.4, 0.06, 0.2)):
            if f * ratio < 0.45 * sr:
                s += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t / (tau * k))
    return s * envelope(n, sr, 0.004, min(0.05, n / sr), curve=1.0)


def bell_voice(freqs, dur, sr=SR, seed=0, tau=0.55) -> np.ndarray:
    s = _bell_tone(freqs, int(round(dur * sr)), sr, tau) / max(1, len(freqs))
    return np.stack([s, s], axis=1)


def keys(freqs, dur, sr=SR, seed=0, velocity=0.8, release=0.15) -> np.ndarray:
    """Soft felt piano: slightly stretched partials, two strings a hair apart per note,
    a quick bloom then a long ring, a little hammer noise, low notes left and high notes right."""
    rng = np.random.default_rng(seed)
    n = int(round(dur * sr))
    t = np.arange(n) / sr
    out = np.zeros((n, 2))
    for f in freqs:
        tau0 = float(np.clip(1.8 * (261.6 / f) ** 0.5, 0.5, 4.0))
        s = np.zeros(n)
        for h in range(1, max(1, min(14, int(9000 / f))) + 1):
            fh = f * h * np.sqrt(1 + 0.0004 * h * h)
            if fh >= 0.45 * sr:
                break
            tau = tau0 / (1 + 0.3 * (h - 1))
            ring = 0.65 * np.exp(-t / tau) + 0.35 * np.exp(-t / (0.12 * tau))
            pair = np.sin(2 * np.pi * fh * 0.9996 * t) + np.sin(2 * np.pi * fh * 1.0004 * t)
            s += velocity ** (0.5 * (h - 1)) / h ** 1.3 * 0.5 * pair * ring
        s += 0.05 * _bandnoise(rng, n, sr, 1000.0, 4000.0) * np.exp(-t / 0.004)
        midi = 69 + 12 * np.log2(f / 440.0)
        gl, gr = pan_gains(float(np.clip((midi - 60) / 36, -0.5, 0.5)))
        out += np.stack([s * gl, s * gr], axis=1)
    out /= max(1, len(freqs)) ** 0.5
    return out * envelope(n, sr, 0.002, release, curve=1.0)[:, None]


VOICES: dict[str, Callable[..., np.ndarray]] = {
    "strings": strings, "choir": choir, "glass_pad": glass_pad, "sub": sub,
    "air_swell": air_swell, "pluck": pluck, "bell": bell_voice, "keys": keys,
}


# ---------------------------------------------------------------- SFX
# Each maker: (rng, sr, **params) -> (mono or stereo samples, anchor seconds).
# The anchor is the moment that lands on the event time: the transient for hits,
# the loudest point for whooshes, the END for risers and swells.
def _fade_tail(s: np.ndarray, sr: int, ms: float = 2.0) -> np.ndarray:
    k = min(len(s), max(1, int(ms * 1e-3 * sr)))
    ramp = np.linspace(1.0, 0.0, k)
    s[-k:] *= ramp if s.ndim == 1 else ramp[:, None]
    return s


def _whoosh(rng, sr, dur=0.6, f0=300.0, f1=3800.0, peak_at=0.5, q=1.2):
    """Air past the lens: noise through a sweeping band-pass, rise-and-fall envelope."""
    n = int(dur * sr)
    u = np.arange(n) / n
    y = swept_filter(rng.standard_normal(n), sr, f0 * (f1 / f0) ** u, "band", q=q, block=512)
    env = np.where(u < peak_at, (u / peak_at) ** 2, ((1 - u) / (1 - peak_at)) ** 1.6)
    return y * env, dur * peak_at


def _riser(rng, sr, dur=1.5, f0=196.0, octaves=2.0):
    """Tension into a cut: noise sweep plus a rising detuned tone that stops on the beat."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    u = t / dur
    noise, _ = _whoosh(rng, sr, dur, 400.0, 9000.0, peak_at=0.98, q=0.9)
    cycles = np.cumsum(f0 * 2 ** (u * octaves)) / sr
    tone = sum(np.sin(2 * np.pi * cycles * d) for d in (1.0, 1.004, 0.996)) / 3
    s = (0.7 * _normalize(noise) + 0.35 * tone * u ** 1.5) * u ** 1.3
    return _fade_tail(s, sr), dur


def _reverse_swell(rng, sr, dur=1.0, glint=1567.98):
    """Bright reverse cymbal with a glint on the way up; ends on the hit."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    u = (t / dur)[:, None]
    s = _bandnoise(rng, n, sr, 3000.0, 14000.0, channels=2) * u ** 3
    s += 0.25 * np.sin(2 * np.pi * glint * t)[:, None] * u ** 4
    return _fade_tail(s, sr), dur


def _impact(rng, sr, dur=1.2, f_hi=95.0, f_lo=44.0, body=0.5, air=0.25):
    """Sub drop with a pitch fall, a short filtered transient and an airy tail."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.05)
    s = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / body)
    s += 0.35 * _bandnoise(rng, n, sr, 150.0, 4000.0) * np.exp(-t / 0.02)
    s += air * _bandnoise(rng, n, sr, 5000.0, 15000.0) * np.exp(-t / 0.18)
    return s * envelope(n, sr, 0.001, 0.05, curve=1.0), 0.0


def _thump(rng, sr, dur=0.5, f_hi=90.0, f_lo=45.0, body=0.12):
    """Soft low kick: a short pitch-dropping sine with a felt beater, no boom."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = f_lo + (f_hi - f_lo) * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / body)
    s += 0.15 * lowpass(_bandnoise(rng, n, sr, 100.0, 1500.0), sr, 1500.0) * np.exp(-t / 0.004)
    return s * envelope(n, sr, 0.002, 0.05, curve=1.0), 0.0


def _tick(rng, sr, freq=1567.98, dur=0.11, snap=0.25):
    """Soft glassy UI tick: sine plus a quickly dying octave, a 1 ms noise snap on the front
    (lower `snap` for ticks that repeat on every beat)."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    s = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(4 * np.pi * freq * t) * np.exp(-t / 0.012))
    s *= np.clip(t / 0.0015, 0, 1) * np.exp(-np.maximum(t - 0.0015, 0) / 0.028)
    k = int(0.001 * sr)
    s[:k] += rng.standard_normal(k) * np.linspace(snap, 0.0, k)
    return s, 0.0


def _click(rng, sr, freq=2200.0, dur=0.05):
    """Small mechanical click: band noise plus a damped sine."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    s = _bandnoise(rng, n, sr, freq * 0.7, freq * 1.4) * np.exp(-t / 0.006)
    s += 0.5 * np.sin(2 * np.pi * freq * t) * np.exp(-t / 0.01)
    return s, 0.0


def _pop(rng, sr, freq=783.99, dur=0.16):
    """Bubble pop: a sine that starts sharp and falls to pitch."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    f = freq * (1 + 0.6 * np.exp(-t / 0.012))
    s = np.sin(2 * np.pi * np.cumsum(f) / sr)
    s *= np.clip(t / 0.002, 0, 1) * np.exp(-np.maximum(t - 0.002, 0) / 0.045)
    return s, 0.0


def _bell_sfx(rng, sr, freqs=(783.99, 1174.66), dur=1.8, tau=0.6):
    return _bell_tone(freqs, int(dur * sr), sr, tau), 0.0


def _shimmer(rng, sr, dur=0.85, freqs=(1975.53, 2349.32, 2637.02, 3135.96), sweep=(-0.6, 0.6)):
    """High sparkle: airy noise with glints, sweeping across the stereo field."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    u = t / dur
    s = _bandnoise(rng, n, sr, 7000.0, 15000.0) * np.sin(np.pi * u) ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    for k, f in enumerate(freqs):
        tk = 0.12 + k * 0.11
        g = np.where(t > tk, np.exp(-(t - tk) / 0.09), 0.0) * np.clip((t - tk) * 400, 0, 1)
        s += 0.22 * np.sin(2 * np.pi * f * t) * g
    ang = (np.linspace(sweep[0], sweep[1], n) + 1) * np.pi / 4
    return np.stack([s * np.cos(ang), s * np.sin(ang)], axis=1) * np.sqrt(2), 0.12


def _scribble(rng, sr, dur=0.5):
    """Marker on paper: friction noise that follows pen speed, with a faint squeak."""
    n = int(dur * sr)
    t = np.arange(n) / sr
    u = t / dur
    speed = np.sin(np.pi * np.clip(u, 0, 1)) ** 0.7 * (0.75 + 0.25 * np.sin(2 * np.pi * 9 * t + 1.1))
    friction = 0.6 * _bandnoise(rng, n, sr, 1800.0, 7000.0) + 0.25 * _bandnoise(rng, n, sr, 600.0, 1800.0)
    squeak = 0.06 * np.sin(2 * np.pi * np.cumsum(2900 + 400 * np.sin(2 * np.pi * 3 * t)) / sr)  # 2.9 kHz +-400 Hz warble
    return (friction + squeak) * speed, 0.0


def _swell(rng, sr, dur=1.6, f_start=300.0, f_end=9000.0, curve=2.4):
    """The cinematic alternative to a hit: an air swell that arrives on t."""
    return air_swell(None, dur, sr, seed=int(rng.integers(2 ** 62)), f_start=f_start, f_end=f_end, curve=curve), dur


SFX_MAKERS: dict[str, tuple[Callable, str]] = {
    "whoosh": (_whoosh, "air past the lens; t = loudest point"),
    "riser": (_riser, "noise sweep + rising tone; ENDS at t"),
    "reverse_swell": (_reverse_swell, "bright reverse cymbal; ENDS at t"),
    "impact": (_impact, "sub drop + transient + air; t = hit"),
    "thump": (_thump, "soft low kick; t = hit"),
    "tick": (_tick, "glassy UI tick; t = hit"),
    "click": (_click, "small mechanical click; t = hit"),
    "pop": (_pop, "bubble pop; t = hit"),
    "bell": (_bell_sfx, "struck bell; t = strike"),
    "shimmer": (_shimmer, "sparkle sweeping left to right; t = first glint"),
    "scribble": (_scribble, "marker on paper; t = pen down"),
    "swell": (_swell, "soft air swell, the church-room alternative to a hit; ENDS at t"),
}
SFX_NAMES: list[str] = list(SFX_MAKERS)


def sfx(name: str, sr: int = SR, seed: int = 0, **kw) -> tuple[np.ndarray, float]:
    """Render one sound effect: (stereo float64 peaking at exactly 1.0, anchor seconds).

    Place it at event_time - anchor so its transient (or its end, for risers and swells) lands on the event.
    """
    if name not in SFX_MAKERS:
        raise ValueError(f"unknown sfx '{name}' (choose from: {', '.join(SFX_NAMES)})")
    s, anchor = SFX_MAKERS[name][0](np.random.default_rng(seed), sr, **kw)
    return _normalize(as_stereo(s)), float(anchor)
