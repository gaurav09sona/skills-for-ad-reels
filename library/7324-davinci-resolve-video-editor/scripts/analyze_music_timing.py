#!/usr/bin/env python3
"""Analyze an audio file for BPM candidates, strong onsets, and energy rises."""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np


def decode_pcm(source: Path, output: Path, start: float, duration: float | None) -> None:
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    if start > 0:
        command += ["-ss", f"{start:.6f}"]
    command += ["-i", str(source)]
    if duration is not None:
        command += ["-t", f"{duration:.6f}"]
    command += ["-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le", str(output)]
    subprocess.run(command, check=True)


def read_wave(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wav:
        rate = wav.getframerate()
        audio = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.int16)
    return audio.astype(np.float32) / 32768.0, rate


def local_maxima(values: np.ndarray, threshold: float, min_gap: int) -> list[int]:
    peaks: list[int] = []
    for index in range(1, len(values) - 1):
        if values[index] < threshold or values[index] < values[index - 1] or values[index] < values[index + 1]:
            continue
        if peaks and index - peaks[-1] < min_gap:
            if values[index] > values[peaks[-1]]:
                peaks[-1] = index
            continue
        peaks.append(index)
    return peaks


def analyze(audio: np.ndarray, rate: int, bpm_min: float, bpm_max: float) -> dict:
    window = 2048
    hop = 512
    hann = np.hanning(window).astype(np.float32)
    frame_count = 1 + max(0, (len(audio) - window) // hop)
    flux = np.zeros(frame_count, dtype=np.float32)
    previous = None
    for index in range(frame_count):
        magnitude = np.abs(np.fft.rfft(audio[index * hop:index * hop + window] * hann))
        if previous is not None:
            flux[index] = np.maximum(magnitude - previous, 0.0).sum()
        previous = magnitude

    flux = np.convolve(flux, np.ones(5, dtype=np.float32) / 5.0, mode="same")
    flux = np.maximum(flux - np.convolve(flux, np.ones(81) / 81.0, mode="same"), 0.0)
    centered = flux - flux.mean()
    bpm_scores: list[tuple[float, float]] = []
    for bpm in np.linspace(bpm_min, bpm_max, int((bpm_max - bpm_min) * 20) + 1):
        lag = int(round((60.0 / bpm) * rate / hop))
        if lag < 1 or lag >= len(centered):
            continue
        bpm_scores.append((float(np.dot(centered[:-lag], centered[lag:])), float(bpm)))

    candidates = []
    for score, bpm in sorted(bpm_scores, reverse=True):
        if any(abs(bpm - item["bpm"]) < 2.0 for item in candidates):
            continue
        candidates.append({"bpm": round(bpm, 3), "score": round(score, 2)})
        if len(candidates) == 8:
            break

    onset_threshold = float(np.percentile(flux, 75))
    onset_peaks = local_maxima(flux, onset_threshold, max(1, int(0.20 * rate / hop)))
    maximum = max(float(flux.max()), 1e-9)
    onsets = [
        {"time": round(index * hop / rate, 3), "strength": round(float(flux[index]) / maximum, 4)}
        for index in onset_peaks[:500]
    ]

    energy_hop = int(rate * 0.1)
    energy = np.array([
        np.sqrt(np.mean(audio[index:index + energy_hop] ** 2) + 1e-12)
        for index in range(0, len(audio) - energy_hop, energy_hop)
    ])
    smooth = np.convolve(energy, np.ones(20) / 20.0, mode="same")
    rise = np.zeros_like(smooth)
    rise[20:] = smooth[20:] - smooth[:-20]
    energy_rises = []
    for index in np.argsort(rise)[::-1]:
        time = index * 0.1
        if time < 2.0 or time > len(audio) / rate - 2.0:
            continue
        if any(abs(time - item["time"]) < 6.0 for item in energy_rises):
            continue
        energy_rises.append({"time": round(float(time), 3), "rise": round(float(rise[index]), 5)})
        if len(energy_rises) == 10:
            break

    return {
        "duration": round(len(audio) / rate, 3),
        "sample_rate": rate,
        "bpm_candidates": candidates,
        "energy_rises": energy_rises,
        "onsets": onsets,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--duration", type=float)
    parser.add_argument("--bpm-min", type=float, default=70.0)
    parser.add_argument("--bpm-max", type=float, default=170.0)
    args = parser.parse_args()
    if not args.input.exists():
        raise SystemExit(f"Missing input: {args.input}")

    with tempfile.TemporaryDirectory(prefix="resolve-music-analysis-") as temp_dir:
        pcm = Path(temp_dir) / "analysis.wav"
        decode_pcm(args.input.resolve(), pcm, args.start, args.duration)
        audio, rate = read_wave(pcm)
        result = analyze(audio, rate, args.bpm_min, args.bpm_max)

    result["source"] = str(args.input.resolve())
    result["source_start"] = args.start
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("source", "duration", "bpm_candidates", "energy_rises")}, indent=2))
    print(f"Wrote timing analysis: {args.output_json.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
