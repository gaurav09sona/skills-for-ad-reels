#!/usr/bin/env python3
"""Reusable 1.25x TTS trimmer, zero-cost offline horror BGM/SFX synthesizer, and Remotion timeline builder."""
import argparse
import json
import math
import random
import struct
import subprocess
import wave
from pathlib import Path

FPS = 30
SR = 24000
FFMPEG = "/opt/homebrew/bin/ffmpeg"


def write_wav(path: Path, samples):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        clipped = [max(-32767, min(32767, int(s * 32767))) for s in samples]
        w.writeframes(struct.pack("<" + "h" * len(clipped), *clipped))


def synth_local_bgm(path: Path, duration_s: float):
    """Offline dark horror sub-bass drone + subtle neon hum + filtered midnight rain."""
    if path.exists():
        return path
    n = int(SR * (duration_s + 2.0))
    rng = random.Random(42)
    lp = 0.0
    out = []
    for i in range(n):
        t = i / SR
        swell = 0.65 + 0.35 * math.sin(2 * math.pi * 0.07 * t)
        drone = (
            0.28 * math.sin(2 * math.pi * 36.71 * t)
            + 0.16 * math.sin(2 * math.pi * 55.0 * t + 0.4 * math.sin(0.2 * t))
            + 0.10 * math.sin(2 * math.pi * 38.89 * t) * (0.5 + 0.5 * math.sin(0.11 * t))
        ) * swell
        hum = 0.025 * math.sin(2 * math.pi * 100.0 * t)
        lp = lp * 0.92 + rng.uniform(-1.0, 1.0) * 0.08
        out.append(drone + hum + lp * 0.09)
    write_wav(path, out)
    return path


def trim_wav(src: Path, dst: Path, threshold: int = 180) -> float:
    with wave.open(str(src), "rb") as w:
        sr = w.getframerate()
        n = w.getnframes()
        raw = w.readframes(n)
    samples = struct.unpack("<" + "h" * n, raw)
    first = next((i for i, s in enumerate(samples) if abs(s) > threshold), 0)
    last = n - 1 - next((i for i, s in enumerate(reversed(samples)) if abs(s) > threshold), 0)
    pad_l = max(0, first - int(sr * 0.05))
    pad_r = min(n, last + int(sr * 0.12))
    trimmed = samples[pad_l:pad_r]
    write_wav(dst, [s / 32767.0 for s in trimmed])
    return len(trimmed) / sr


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dialogue", type=Path, required=True, help="Path to dialogue_epN.json")
    parser.add_argument("--voice-dir", type=Path, required=True, help="Directory with index.json from gemini_tts.py")
    parser.add_argument("--out-audio", type=Path, required=True, help="Output mixed master WAV for Remotion public/")
    parser.add_argument("--out-timeline", type=Path, required=True, help="Output timeline_epN.json for Remotion src/")
    parser.add_argument("--bgm", type=Path, required=True, help="Path for local offline horror BGM WAV")
    parser.add_argument("--speed", type=float, default=1.25, help="Playback speed multiplier (default: 1.25)")
    parser.add_argument("--gap", type=float, default=0.38, help="Default pause between cues in seconds")
    parser.add_argument("--end-pad", type=float, default=2.6, help="Title card duration after final cue")
    args = parser.parse_args()

    idx = json.loads((args.voice_dir / "index.json").read_text(encoding="utf-8"))
    dialogue = json.loads(args.dialogue.read_text(encoding="utf-8"))
    text_by_id = {c["id"]: c["text"] for c in dialogue["cues"]}
    trimmed_dir = args.voice_dir / "trimmed"
    trimmed_dir.mkdir(exist_ok=True)

    t = 0.25
    cues = []
    for i, c in enumerate(idx["cues"]):
        cid = c["id"]
        orig_dur = trim_wav(args.voice_dir / c["wav"], trimmed_dir / f"{cid}.wav")
        eff_dur = orig_dur / args.speed
        gap = args.end_pad if i == len(idx["cues"]) - 1 else args.gap
        cues.append({
            "id": cid,
            "speaker": c["speaker"],
            "text": text_by_id[cid],
            "start": round(t, 3),
            "speechEnd": round(t + eff_dur, 3),
            "segmentEnd": round(t + eff_dur + gap, 3),
            "startFrame": int(round(t * FPS)),
            "speechEndFrame": int(round((t + eff_dur) * FPS)),
            "segmentEndFrame": int(round((t + eff_dur + gap) * FPS)),
            "speed": args.speed,
            "wav": str(trimmed_dir / f"{cid}.wav"),
        })
        t += eff_dur + gap

    total_dur = round(t, 3)
    total_frames = int(math.ceil(total_dur * FPS))
    bgm_p = synth_local_bgm(args.bgm, total_dur)

    inputs = ["-stream_loop", "-1", "-i", str(bgm_p)]
    filters = [
        f"[0:a]atrim=0:{total_dur},aresample=48000,aformat=channel_layouts=stereo,"
        f"volume=0.34,afade=t=out:st={max(0, total_dur-2.2):.2f}:d=2.2[bgm]"
    ]
    mix_labels = ["[bgm]"]
    for idx_i, c in enumerate(cues, 1):
        inputs += ["-i", c["wav"]]
        delay_ms = int(round(c["start"] * 1000))
        vol = "1.45" if "whisper" in c["id"] else "1.28"
        fx = ",highpass=f=180,aecho=0.8:0.7:45:0.25" if "whisper" in c["id"] else ""
        filters.append(
            f"[{idx_i}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={c['speed']}{fx},"
            f"volume={vol},adelay={delay_ms}|{delay_ms}[v{idx_i}]"
        )
        mix_labels.append(f"[v{idx_i}]")

    filters.append(
        f"{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:normalize=0,"
        f"alimiter=limit=0.92,atrim=0:{total_dur},afade=t=out:st={total_dur-0.35}:d=0.35[aout]"
    )

    args.out_audio.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [FFMPEG, "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[aout]",
         "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(args.out_audio)],
        capture_output=True, text=True
    )
    if res.returncode != 0:
        raise RuntimeError(res.stderr[-1200:])

    args.out_timeline.parent.mkdir(parents=True, exist_ok=True)
    args.out_timeline.write_text(
        json.dumps({"fps": FPS, "totalDuration": total_dur, "totalFrames": total_frames, "cues": cues},
                   ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Ready: {total_dur:.2f}s ({total_frames} frames @ {FPS}fps) -> {args.out_audio}")


if __name__ == "__main__":
    main()
