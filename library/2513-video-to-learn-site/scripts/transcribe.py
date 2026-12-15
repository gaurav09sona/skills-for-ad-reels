#!/usr/bin/env python3
"""Transcribe a WAV file with mlx-whisper (Apple Silicon).

Usage:
    python3 transcribe.py <audio.wav> [model=mlx-community/whisper-large-v3-turbo]

Writes transcript.txt (full text) and transcript_timed.txt ([HH:MM:SS - HH:MM:SS] text).
On non-Apple platforms, swap mlx_whisper for faster-whisper (see references/workflow.md).
"""
import sys, time

try:
    import mlx_whisper
except ImportError:
    raise SystemExit(
        "mlx_whisper not found. On Apple Silicon install it; elsewhere use "
        "faster-whisper (see references/workflow.md)."
    )

AUDIO = sys.argv[1] if len(sys.argv) > 1 else "audio_16k.wav"
MODEL = sys.argv[2] if len(sys.argv) > 2 else "mlx-community/whisper-large-v3-turbo"

t0 = time.time()
print("loading + transcribing...", flush=True)
result = mlx_whisper.transcribe(
    AUDIO, path_or_hf_repo=MODEL, verbose=False, word_timestamps=False
)
print(f"done in {time.time() - t0:.1f}s", flush=True)

with open("transcript.txt", "w") as f:
    f.write(result["text"].strip() + "\n")


def fmt(t):
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


with open("transcript_timed.txt", "w") as f:
    for seg in result["segments"]:
        f.write(f"[{fmt(seg['start'])} - {fmt(seg['end'])}] {seg['text'].strip()}\n")

print("lang:", result.get("language"))
print("segments:", len(result["segments"]))
print("chars:", len(result["text"]))
