#!/usr/bin/env python3
"""Cinematic hybrid launch score — chords, pads, arrangement. NOT metronomic beeps."""

import math
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100
BPM = 108
BEAT = 60 / BPM
DUR = 45.0
N = int(SR * DUR)
t = np.linspace(0, DUR, N, endpoint=False)

# Chord progression: Am9 → Fmaj7 → Cmaj7 → G (launch arc)
CHORDS = [
    ([220.0, 261.63, 329.63, 392.0, 493.88], 0),    # Am9
    ([174.61, 220.0, 261.63, 329.63, 392.0], 8),    # Fmaj7
    ([130.81, 164.81, 196.0, 246.94, 329.63], 16),  # Cmaj7
    ([196.0, 246.94, 293.66, 392.0], 24),           # G
    ([220.0, 261.63, 329.63, 392.0], 32),           # Am
    ([174.61, 220.0, 261.63, 329.63], 36),          # F
]

def chord_at(time_sec: float) -> list[float]:
    idx = 0
    for freqs, start in reversed(CHORDS):
        if time_sec >= start:
            return freqs
    return CHORDS[0][0]


def soft_pad(freqs: list[float], segment: np.ndarray, vol: float = 0.12) -> np.ndarray:
    out = np.zeros(len(segment))
    seg_t = np.arange(len(segment)) / SR
    for f in freqs:
        # Detuned oscillators for warmth
        for det in [0, 0.003, -0.003]:
            out += np.sin(2 * np.pi * f * (1 + det) * seg_t) * vol / len(freqs)
        out += np.sin(2 * np.pi * f * 2 * seg_t) * vol * 0.15 / len(freqs)
    return out


def pluck_note(freq: float, start: int, length: int, buf: np.ndarray, vol: float = 0.08) -> None:
    if start + length >= len(buf):
        return
    seg_t = np.arange(length) / SR
    env = np.exp(-seg_t * 8) * (1 - np.exp(-seg_t * 40))
    tone = np.sin(2 * np.pi * freq * seg_t) + np.sin(2 * np.pi * freq * 2 * seg_t) * 0.3
    buf[start : start + length] += tone * env * vol


def sidechain(env: np.ndarray, kick_buf: np.ndarray) -> np.ndarray:
    """Duck pad when kick hits."""
    sc = np.ones(len(env))
    for i in range(len(kick_buf)):
        if kick_buf[i] > 0.3:
            sc[i : min(i + int(0.08 * SR), len(sc))] *= 0.6
    return env * sc


# --- Kick (soft, not clicky) ---
kick = np.zeros(N)
for i in range(int(DUR / BEAT) + 1):
    start = int(i * BEAT * SR)
    length = int(0.18 * SR)
    if start + length >= N:
        break
    seg_t = np.arange(length) / SR
    pitch_env = 80 * np.exp(-seg_t * 35) + 50
    body = np.sin(2 * np.pi * pitch_env * seg_t) * np.exp(-seg_t * 6) * 0.5
    kick[start : start + length] += body

# --- Pad (chord changes per section) ---
pad = np.zeros(N)
section_len = int(4 * BEAT * SR)
for sec_start in range(0, N, section_len):
    sec_end = min(sec_start + section_len, N)
    time_sec = sec_start / SR
    freqs = chord_at(time_sec)
    seg = np.arange(sec_end - sec_start) / SR
    section_pad = soft_pad(freqs, seg, 0.14)
    pad[sec_start:sec_end] += section_pad

# Arrangement envelope
arr = np.interp(t, [0, 4, 12, 22, 32, 40, DUR], [0, 0.4, 0.7, 1.0, 0.85, 0.5, 0.15])
pad *= arr
pad = pad * sidechain(arr, kick)

# --- Arpeggio plucks (musical, not hi-hat beeps) ---
arp = np.zeros(N)
pluck_len = int(0.15 * SR)
for i in range(int(DUR / (BEAT / 2))):
    start = int(i * (BEAT / 2) * SR)
    time_sec = start / SR
    freqs = chord_at(time_sec)
    note = freqs[i % len(freqs)] * (2 if i % 8 == 7 else 1)
    vol = 0.06 if i % 2 == 0 else 0.035
    if time_sec > 12:
        vol *= 1.3
    pluck_note(note, start, pluck_len, arp, vol)

# --- Sub bass follows root ---
bass = np.zeros(N)
for sec_start in range(0, N, section_len):
    sec_end = min(sec_start + section_len, N)
    freqs = chord_at(sec_start / SR)
    root = freqs[0] / 2
    seg_t = np.arange(sec_end - sec_start) / SR
    env = 0.3 * (1 + 0.1 * np.sin(2 * np.pi * seg_t / (4 * BEAT)))
    bass[sec_start:sec_end] += np.sin(2 * np.pi * root * seg_t) * env

# --- Cymbal swell at climax ---
cymbal = np.zeros(N)
swell_start = int(20 * SR)
swell_len = int(3 * SR)
if swell_start + swell_len < N:
    noise = np.random.randn(swell_len)
    kernel = np.ones(int(SR * 0.005)) / (SR * 0.005)
    filtered = np.convolve(noise, kernel, mode="same")
    env = np.interp(np.arange(swell_len), [0, swell_len * 0.3, swell_len], [0, 0.25, 0])
    cymbal[swell_start : swell_start + swell_len] += filtered * env

# --- Simple reverb (feedback delay) ---
def cheap_reverb(signal: np.ndarray, delay_ms: int = 80, feedback: float = 0.35) -> np.ndarray:
    delay_samples = int(delay_ms * SR / 1000)
    out = signal.copy()
    for _ in range(4):
        delayed = np.zeros(N)
        delayed[delay_samples:] = out[:-delay_samples] * feedback
        out += delayed
    return out

mix = kick * 0.9 + bass * 0.65 + pad * 1.0 + arp * 0.8 + cymbal * 0.5
mix = cheap_reverb(mix, 90, 0.28)
mix = np.tanh(mix * 1.1) * 0.88

fade = int(1.2 * SR)
mix[:fade] *= np.linspace(0, 1, fade)
mix[-fade:] *= np.linspace(1, 0, fade)

out_wav = Path(__file__).resolve().parent.parent / "public" / "music.wav"
out_mp3 = Path(__file__).resolve().parent.parent / "public" / "music.mp3"
sf.write(out_wav, mix.astype(np.float32), SR)

subprocess.run(
    ["ffmpeg", "-y", "-i", str(out_wav), "-codec:a", "libmp3lame", "-b:a", "256k", str(out_mp3)],
    check=True,
    capture_output=True,
)
out_wav.unlink(missing_ok=True)
print(f"Wrote {out_mp3} (cinematic hybrid, {BPM} BPM, {DUR}s)")
