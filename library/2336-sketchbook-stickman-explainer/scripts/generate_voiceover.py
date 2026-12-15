"""Generate Kokoro-82M voiceover + tactile sound design for HyperFrames Explainer Demo (HF-01)."""

import json
import math
import os
import re
import subprocess

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

SR = 24000
VOICE = "am_adam"
SPEED = 1.06
VO_START = 0.45
LINE_GAP = 0.35
TAIL = 0.75
PEAK_TARGET_DBFS = -1.5

REPO = r"D:\PERSONAL PROJECT\IR-study-companion"
PROJ = os.path.join(REPO, "learning-videos", "hyperframes-explainer-demo")
AUDIO_DIR = os.path.join(PROJ, "audio")
MODEL = os.path.join(REPO, "simulation", "ir-motion-library", "models", "kokoro", "kokoro-v1.0.onnx")
VOICES = os.path.join(REPO, "simulation", "ir-motion-library", "models", "kokoro", "voices-v1.0.bin")

rng = np.random.default_rng(1951)


def bp_noise(n, lo, hi):
    spec = rng.normal(0, 1, n) + 1j * rng.normal(0, 1, n)
    freqs = np.fft.rfftfreq(n, 1 / SR)
    spec = spec[: len(freqs)]
    spec[(freqs < lo) | (freqs > hi)] = 0
    out = np.fft.irfft(spec, n)
    peak = np.max(np.abs(out))
    return out / peak if peak else out


def env(n, attack, decay, curve=2.0):
    a = max(1, int(attack * SR))
    d = max(1, n - a)
    return np.concatenate([np.linspace(0, 1, a), np.exp(-np.linspace(0, curve * 4, d))])[:n]


def shutter(level=0.38):
    n = int(0.085 * SR)
    body = bp_noise(n, 1500, 6800) * env(n, 0.0008, 0.085, 2.7)
    knock = bp_noise(n, 320, 2100) * env(n, 0.002, 0.065, 3.2) * 0.55
    thump_n = int(0.045 * SR)
    thump = np.sin(2 * np.pi * 115 * np.arange(thump_n) / SR) * env(thump_n, 0.001, 0.045, 3.0)
    sig = np.zeros(n + int(0.04 * SR))
    sig[:n] += body + knock
    sig[:thump_n] += thump * 0.65
    return (sig / np.max(np.abs(sig))) * level


def soft_whoosh(level=0.18):
    n = int(0.22 * SR)
    w = bp_noise(n, 180, 1400) * np.sin(np.linspace(0, np.pi, n)) ** 1.6
    return (w / max(np.max(np.abs(w)), 1e-9)) * level


LINES = [
    ("S1", "In 1951, six European war enemies signed away control over coal and steel, the very weapons of invasion."),
    ("S1", "Why would any sovereign nation willingly surrender its own veto?"),
    ("S2", "International Relations divides regionalism into two rival architectures."),
    ("S2", "Intergovernmental cooperation, like ASEAN, preserves one hundred percent state sovereignty, but a single national veto freezes action."),
    ("S2", "Supranational integration, led by the European Union, pools sovereignty into binding courts that override national parliaments."),
    ("S3", "Ernst Haas called the engine neofunctional spillover: integrating one technical sector forces states to integrate currencies and borders next."),
    ("S3", "Economist Jacob Viner showed why: zero internal tariffs create booming regional trade, while common external walls lock outsiders out."),
    ("S4", "Today, twenty-first century power is no longer governed by one global body, but contested across competing regional fortresses."),
]

FIXES = [
    (r"\b1951\b", "nineteen fifty-one"),
    (r"\bASEAN\b", "Ah-see-ahn"),
    (r"\bHaas\b", "Haas"),
    (r"\bViner\b", "Vy-ner"),
]


def spoken(text):
    for pat, rep in FIXES:
        text = re.sub(pat, rep, text)
    return text


os.makedirs(AUDIO_DIR, exist_ok=True)
kokoro = Kokoro(MODEL, VOICES)

clips, entries = [], []
cursor = VO_START
for idx, (scene, text) in enumerate(LINES):
    samples, _ = kokoro.create(spoken(text), voice=VOICE, speed=SPEED, lang="en-us")
    samples = np.asarray(samples, dtype=np.float32)
    start, end = cursor, cursor + len(samples) / SR
    entries.append(
        {
            "index": idx,
            "scene": scene,
            "text": text,
            "startSec": round(start, 3),
            "endSec": round(end, 3),
            "duration": round(end - start, 3),
        }
    )
    clips.append((start, samples))
    cursor = end + LINE_GAP

total = round(cursor - LINE_GAP + TAIL, 2)
N = int(total * SR)
track = np.zeros(N, dtype=np.float32)


def place(at, sig):
    i = max(0, int(at * SR))
    n = min(len(sig), N - i)
    if n > 0:
        track[i : i + n] += sig[:n]


# Subtle archival shutter at start
place(0.05, shutter(0.35))

# Scene boundary transitions
s2_start = entries[2]["startSec"] - 0.18
s3_start = entries[5]["startSec"] - 0.18
s4_start = entries[7]["startSec"] - 0.18
place(s2_start, soft_whoosh(0.16))
place(s3_start, soft_whoosh(0.16))
place(s4_start, soft_whoosh(0.16))

for start, sig in clips:
    place(start, sig)

head = int(0.003 * SR)
track[:head] *= np.linspace(0, 1, head)
tail_n = int(0.30 * SR)
track[-tail_n:] *= np.linspace(1, 0, tail_n)

raw_peak = float(np.max(np.abs(track)))
track *= (10 ** (PEAK_TARGET_DBFS / 20)) / max(raw_peak, 1e-9)

wav = os.path.join(AUDIO_DIR, "voiceover.wav")
mp3 = os.path.join(AUDIO_DIR, "voiceover.mp3")
sf.write(wav, track, SR)
subprocess.run(
    ["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-ar", "48000", "-ac", "2", "-b:a", "192k", mp3],
    check=True,
)
os.remove(wav)

manifest = {
    "totalSec": total,
    "voice": VOICE,
    "speed": SPEED,
    "sceneBoundaries": {
        "S1": [0.0, round(s2_start, 2)],
        "S2": [round(s2_start, 2), round(s3_start, 2)],
        "S3": [round(s3_start, 2), round(s4_start, 2)],
        "S4": [round(s4_start, 2), total],
    },
    "lines": entries,
}

with open(os.path.join(AUDIO_DIR, "manifest.json"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=2)

print(f"Generated {mp3} ({total:.2f}s)")
print(json.dumps(manifest["sceneBoundaries"], indent=2))
for e in entries:
    print(f"  [{e['scene']}] {e['startSec']:>5.2f}s -> {e['endSec']:>5.2f}s : {e['text']}")
