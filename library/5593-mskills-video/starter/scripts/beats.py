import json
import subprocess
import sys

import librosa
import numpy as np
import soundfile as sf

FPS = 30
XFADE = 0.08
BEATS_PER_BAR = 4
TOLERANCE = 0.3
MAX_OFFSET_BEATS = 16
RMS_WINDOW = 0.4
HOP = 512


def audible_end(y, sr):
    rms = librosa.feature.rms(y=y, frame_length=int(RMS_WINDOW * sr), hop_length=HOP)[0]
    loud = np.nonzero(rms > 0.02 * rms.max())[0]
    return float(librosa.frames_to_time(loud[-1], sr=sr, hop_length=HOP)) if len(loud) else 0.0


def beat_times(mono, sr):
    tempo, frames = librosa.beat.beat_track(y=mono, sr=sr)
    return float(np.atleast_1d(tempo)[0]), librosa.frames_to_time(frames, sr=sr)


def plan_fit(beats, end, target):
    offsets = [0.0] + [float(b) for b in beats[:MAX_OFFSET_BEATS]]
    best = None
    for offset in offsets:
        for start in range(len(beats)):
            for bars in range(0, (len(beats) - start) // BEATS_PER_BAR + 1):
                stop = start + bars * BEATS_PER_BAR
                if stop >= len(beats) or beats[start] < offset or (bars and beats[stop] > end):
                    continue
                cut = float(beats[stop] - beats[start])
                error = (end - offset - cut) - target
                middle = abs((beats[start] + beats[stop]) / 2 - (offset + end) / 2)
                score = (round(abs(error) / 0.05), middle, offset)
                if best is None or score < best[0]:
                    best = (score, offset, float(beats[start]), float(beats[stop]), error, bars)
    return best


def splice(y, sr, offset, a, b):
    i, j = int(a * sr), int(b * sr)
    x = max(0, min(int(XFADE * sr), y.shape[1] - j))
    if j == i:
        return y[:, int(offset * sr):]
    ramp = np.linspace(0, 1, x)
    blend = y[:, i:i + x] * (1 - ramp) + y[:, j:j + x] * ramp
    return np.concatenate([y[:, int(offset * sr):i], blend, y[:, j + x:]], axis=1)


def fit(track, seconds, out):
    y, sr = librosa.load(track, sr=None, mono=False)
    y = np.atleast_2d(y)
    mono = librosa.to_mono(y)
    tempo, beats = beat_times(mono, sr)
    end = audible_end(mono, sr)
    plan = plan_fit(beats, end, seconds)
    if plan is None:
        sys.exit(f"no beat grid found in {track}")
    _, offset, a, b, error, bars = plan
    if end - offset < seconds - TOLERANCE:
        sys.exit(f"track audible for {end:.2f} s, shorter than {seconds} s; pick a longer track or loop a section")
    result = splice(y, sr, offset, a, b)
    sf.write(out, result.T, sr)
    landed = audible_end(librosa.to_mono(result), sr)
    print(f"tempo {tempo:.1f} BPM, {len(beats)} beats, audible end {end:.2f} s of {mono.shape[0] / sr:.2f} s")
    print(f"start offset {offset:.2f} s (on a beat)")
    print(f"cut {bars} bar(s): {a:.2f}-{b:.2f} s ({b - a:.2f} s) with a {XFADE} s crossfade" if bars else "no bars cut")
    print(f"wrote {out}: {result.shape[1] / sr:.2f} s, audible end at {landed:.2f} s (target {seconds}, error {landed - seconds:+.2f} s)")
    if abs(landed - seconds) > TOLERANCE:
        sys.exit(f"FAIL audible end off by more than {TOLERANCE} s")


def bar_phase(mono, sr, beats):
    strength = librosa.onset.onset_strength(y=mono, sr=sr, hop_length=HOP)
    frames = np.minimum(librosa.time_to_frames(beats, sr=sr, hop_length=HOP), len(strength) - 1)
    accents = [strength[frames[p::BEATS_PER_BAR]].mean() if len(frames[p::BEATS_PER_BAR]) else 0.0 for p in range(BEATS_PER_BAR)]
    return int(np.argmax(accents))


def report_cuts(music, cuts):
    mono, sr = librosa.load(music, sr=None, mono=True)
    tempo, beats = beat_times(mono, sr)
    if len(beats) == 0:
        sys.exit(f"no beat grid found in {music}")
    print(f"tempo {tempo:.1f} BPM (calm beds can read double tempo; pace by phrase there)")
    phase = bar_phase(mono, sr, beats)
    for t in cuts:
        k = int(np.argmin(np.abs(beats - t)))
        shift = round((beats[k] - t) * FPS)
        downbeat = " (bar)" if (k - phase) % BEATS_PER_BAR == 0 else ""
        advice = "on the beat" if shift == 0 else f"move the cut {shift:+d} frames"
        print(f"cut {t:6.2f} s  nearest beat {beats[k]:6.2f} s{downbeat}  offset {shift:+d} frames  -> {advice}")


def storyboard_cuts(extra=()):
    out = subprocess.run(["npx", "tsx", "scripts/check-storyboard.ts", "--json", *extra], check=True, capture_output=True, text=True).stdout
    return json.loads(out.strip().splitlines()[-1])["cuts"]


USAGE = """usage:
  beats.py fit <track> <seconds> <out.wav>
  beats.py cuts <music.wav> <t1> <t2> ...
  beats.py cuts-from-storyboard <music.wav> [--board <export>]"""

if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 4 and args[0] == "fit":
        fit(args[1], float(args[2]), args[3])
    elif len(args) >= 3 and args[0] == "cuts":
        report_cuts(args[1], [float(t) for t in args[2:]])
    elif len(args) >= 2 and args[0] == "cuts-from-storyboard":
        report_cuts(args[1], storyboard_cuts(args[2:]))
    else:
        sys.exit(USAGE)
