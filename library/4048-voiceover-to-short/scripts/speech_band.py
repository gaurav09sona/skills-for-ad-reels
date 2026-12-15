"""Prove the music bed does not sit on top of the voice.

Compares the voice-only master against the music master inside the speech band
(300-3400 Hz). A raw comparison would be dominated by the different final gains
the two masters received, so both are first aligned to the same integrated
loudness; what is left is the music's actual contribution to the band the voice
lives in.

usage: speech_band.py <voice-only.mp4> <with-music.mp4> [--report qc/x.json]
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 48000
LOW, HIGH = 300.0, 3400.0


def decode(path: str) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1",
         "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def integrated_lufs(path: str) -> float:
    proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", path, "-af",
         "loudnorm=I=-14:TP=-1.0:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    tail = proc.stderr[proc.stderr.rfind("{"):]
    return float(json.loads(tail[: tail.rfind("}") + 1])["input_i"])


def band_db(signal: np.ndarray) -> float:
    sos = butter(8, [LOW / (SR / 2), HIGH / (SR / 2)], btype="bandpass", output="sos")
    band = sosfiltfilt(sos, signal)
    return 20 * np.log10(np.sqrt(np.mean(band ** 2)) + 1e-12)


def full_db(signal: np.ndarray) -> float:
    return 20 * np.log10(np.sqrt(np.mean(signal ** 2)) + 1e-12)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("voice_only")
    ap.add_argument("with_music")
    ap.add_argument("--report", default=None)
    ap.add_argument("--tolerance", type=float, default=0.5,
                    help="max acceptable speech-band change in dB")
    args = ap.parse_args()

    voice = decode(args.voice_only)
    music = decode(args.with_music)
    length = min(len(voice), len(music))
    voice, music = voice[:length], music[:length]

    lufs_voice = integrated_lufs(args.voice_only)
    lufs_music = integrated_lufs(args.with_music)
    # Align programme loudness so the comparison isolates the music, not the
    # different final make-up gains the two masters received.
    align_db = lufs_voice - lufs_music
    music_aligned = music * (10 ** (align_db / 20))

    band_voice = band_db(voice)
    band_music = band_db(music_aligned)
    delta = band_music - band_voice
    full_delta = full_db(music_aligned) - full_db(voice)

    # Where the speech actually is: the loudest 60% of one-second windows.
    win = SR
    frames = length // win
    voice_windows = np.array([full_db(voice[i * win:(i + 1) * win]) for i in range(frames)])
    speech_mask = voice_windows > np.percentile(voice_windows, 40)
    per_window = np.array([
        band_db(music_aligned[i * win:(i + 1) * win]) - band_db(voice[i * win:(i + 1) * win])
        for i in range(frames)
    ])
    speech_delta = float(per_window[speech_mask].mean())
    worst = float(np.max(np.abs(per_window[speech_mask])))

    ok = abs(delta) <= args.tolerance and worst <= args.tolerance * 3

    print(f"voice-only   {args.voice_only}")
    print(f"with-music   {args.with_music}")
    print(f"integrated   {lufs_voice:.2f} vs {lufs_music:.2f} LUFS "
          f"-> aligning music master by {align_db:+.2f} dB")
    print()
    print(f"full band    {full_db(voice):7.3f} -> {full_db(music_aligned):7.3f} dBFS "
          f"({full_delta:+.3f} dB)")
    print(f"speech band  {band_voice:7.3f} -> {band_music:7.3f} dBFS "
          f"({delta:+.3f} dB)   [{LOW:.0f}-{HIGH:.0f} Hz]")
    print(f"over speech-active windows: mean {speech_delta:+.3f} dB, "
          f"worst window {worst:.3f} dB")
    print()
    print(("PASS" if ok else "FAIL") +
          f" music changes the speech band by {delta:+.3f} dB "
          f"(tolerance +/-{args.tolerance} dB)")

    if args.report:
        Path(args.report).parent.mkdir(parents=True, exist_ok=True)
        Path(args.report).write_text(json.dumps({
            "voiceOnly": args.voice_only,
            "withMusic": args.with_music,
            "integratedLufs": {"voiceOnly": lufs_voice, "withMusic": lufs_music},
            "loudnessAlignmentDb": round(align_db, 3),
            "bandHz": [LOW, HIGH],
            "fullBandDeltaDb": round(full_delta, 4),
            "speechBandDeltaDb": round(delta, 4),
            "speechActiveWindowMeanDeltaDb": round(speech_delta, 4),
            "speechActiveWorstWindowDb": round(worst, 4),
            "toleranceDb": args.tolerance,
            "pass": bool(ok),
        }, indent=2), encoding="utf-8")
        print(f"-> {args.report}")

    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
