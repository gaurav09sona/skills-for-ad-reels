"""Cross-check ASR coverage against the actual energy in the audio.

Whisper can silently drop a stretch of speech without raising anything. The only
independent witness is the waveform: build a short-window RMS profile, mark every
window above a noise-floor-derived threshold as "voiced", then report any voiced
run that no ASR word covers. A gap that is genuinely silent shows up as a low-RMS
run and is ignored.

usage: rms_profile.py <audio> <asr.json> [--min-gap 0.45]
"""
import argparse
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

HOP = 0.02  # 20 ms analysis hop


def load_audio(path: str, sr: int = 16000) -> np.ndarray:
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
         "-f", "f32le", "-"],
        capture_output=True, check=True,
    ).stdout
    return np.frombuffer(raw, dtype="<f4").copy()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("asr")
    ap.add_argument("--min-gap", type=float, default=0.45,
                    help="only report uncovered voiced runs at least this long")
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    sr = 16000
    audio = load_audio(args.audio, sr)
    hop = int(HOP * sr)
    frames = len(audio) // hop
    rms = np.array([
        float(np.sqrt(np.mean(np.square(audio[i * hop:(i + 1) * hop]))) + 1e-12)
        for i in range(frames)
    ])
    db = 20 * np.log10(rms)

    # Noise floor from the quietest decile; speech sits far above it. Using a
    # fixed dBFS threshold would misjudge a quiet or hot recording.
    floor = float(np.percentile(db, 10))
    peak = float(np.percentile(db, 95))
    threshold = floor + 0.32 * (peak - floor)
    voiced = db > threshold

    # Bridge sub-150 ms dips so ordinary intra-word stops do not split a run.
    bridge = int(0.15 / HOP)
    idx = np.flatnonzero(voiced)
    if len(idx):
        for a, b in zip(idx[:-1], idx[1:]):
            if b - a <= bridge:
                voiced[a:b] = True

    runs = []
    start = None
    for i, flag in enumerate(voiced):
        if flag and start is None:
            start = i
        elif not flag and start is not None:
            runs.append((start * HOP, i * HOP))
            start = None
    if start is not None:
        runs.append((start * HOP, frames * HOP))
    runs = [r for r in runs if r[1] - r[0] >= 0.12]

    words = json.loads(Path(args.asr).read_text(encoding="utf-8"))["words"]
    covered = np.zeros(frames, dtype=bool)
    for w in words:
        lo = max(0, int(w["start"] / HOP) - 3)   # 60 ms slack either side
        hi = min(frames, int(w["end"] / HOP) + 3)
        covered[lo:hi] = True

    holes = []
    for lo, hi in runs:
        i0, i1 = int(lo / HOP), int(hi / HOP)
        gap_start = None
        for i in range(i0, i1):
            if not covered[i] and gap_start is None:
                gap_start = i
            elif covered[i] and gap_start is not None:
                if (i - gap_start) * HOP >= args.min_gap:
                    holes.append((gap_start * HOP, i * HOP))
                gap_start = None
        if gap_start is not None and (i1 - gap_start) * HOP >= args.min_gap:
            holes.append((gap_start * HOP, i1 * HOP))

    voiced_seconds = float(voiced.sum()) * HOP
    print(f"duration        {frames * HOP:.2f}s")
    print(f"noise floor     {floor:.1f} dBFS   speech {peak:.1f} dBFS   "
          f"threshold {threshold:.1f} dBFS")
    print(f"voiced          {voiced_seconds:.2f}s in {len(runs)} runs")
    print(f"asr words       {len(words)}  spanning "
          f"{words[0]['start']:.2f}..{words[-1]['end']:.2f}s")
    print()

    # Also show the largest silences between consecutive ASR words, so a gap that
    # looks alarming in the caption timeline can be confirmed as a real pause.
    gaps = sorted(
        ((b["start"] - a["end"], a["end"], b["start"], a["word"], b["word"])
         for a, b in zip(words[:-1], words[1:])),
        reverse=True,
    )[:8]
    print("largest inter-word gaps (should all be genuine breaths):")
    for length, a_end, b_start, aw, bw in gaps:
        i0, i1 = int(a_end / HOP), max(int(a_end / HOP) + 1, int(b_start / HOP))
        loudest = float(db[i0:i1].max()) if i1 > i0 else floor
        verdict = "SILENT" if loudest <= threshold else "HAS ENERGY"
        print(f"  {length:5.2f}s  {a_end:6.2f}->{b_start:6.2f}  "
              f"peak {loudest:6.1f} dBFS  {verdict:10s}  ...{aw} | {bw}...")
    print()

    if holes:
        print(f"FAIL {len(holes)} voiced region(s) with no ASR word:")
        for lo, hi in holes:
            print(f"  {lo:6.2f}->{hi:6.2f}  ({hi - lo:.2f}s)")
    else:
        print("PASS every voiced region is covered by at least one ASR word")

    if args.report:
        Path(args.report).write_text(json.dumps({
            "durationSeconds": round(frames * HOP, 3),
            "noiseFloorDb": round(floor, 2),
            "speechDb": round(peak, 2),
            "thresholdDb": round(threshold, 2),
            "voicedSeconds": round(voiced_seconds, 2),
            "voicedRuns": [[round(a, 2), round(b, 2)] for a, b in runs],
            "asrWordCount": len(words),
            "uncoveredVoiced": [[round(a, 2), round(b, 2)] for a, b in holes],
            "pass": not holes,
        }, indent=2), encoding="utf-8")
        print(f"\nwrote {args.report}")

    raise SystemExit(1 if holes else 0)


if __name__ == "__main__":
    main()
