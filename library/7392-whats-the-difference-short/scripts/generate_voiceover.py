"""Generate a Remotion-ready WAV, timing metadata, and captions with Kokoro."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro import KPipeline


SAMPLE_RATE = 24_000


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--voice", default="af_bella")
    parser.add_argument("--lang", default="a")
    parser.add_argument("--speed", default=1.08, type=float)
    parser.add_argument("--pause-ms", default=90, type=int)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.speed <= 0:
        raise ValueError("--speed must be greater than zero")
    if args.pause_ms < 0:
        raise ValueError("--pause-ms cannot be negative")

    text = args.input.read_text(encoding="utf-8").strip()
    if not text:
        raise ValueError(f"Narration file is empty: {args.input}")
    if "[Replace with" in text:
        raise ValueError("Narration still contains scaffold placeholders.")

    print(f"Loading Kokoro voice={args.voice} language={args.lang}...")
    pipeline = KPipeline(lang_code=args.lang, repo_id="hexgrad/Kokoro-82M")
    generated = list(
        pipeline(text, voice=args.voice, speed=args.speed, split_pattern=r"\n+")
    )
    if not generated:
        raise RuntimeError("Kokoro returned no audio")

    pause = np.zeros(round(SAMPLE_RATE * args.pause_ms / 1000), dtype=np.float32)
    pieces: list[np.ndarray] = []
    segments: list[dict[str, object]] = []
    captions: list[dict[str, object]] = []
    cursor_samples = 0

    for index, (graphemes, _phonemes, audio) in enumerate(generated):
        samples = np.asarray(audio, dtype=np.float32).reshape(-1)
        if index > 0 and pause.size:
            pieces.append(pause)
            cursor_samples += pause.size

        start_ms = round(cursor_samples / SAMPLE_RATE * 1000)
        pieces.append(samples)
        cursor_samples += samples.size
        end_ms = round(cursor_samples / SAMPLE_RATE * 1000)
        clean_text = graphemes.strip()
        segments.append({"text": clean_text, "startMs": start_ms, "endMs": end_ms})
        captions.append(
            {
                "text": clean_text,
                "startMs": start_ms,
                "endMs": end_ms,
                "timestampMs": None,
                "confidence": None,
            }
        )

    voiceover = np.concatenate(pieces)
    peak = float(np.max(np.abs(voiceover)))
    if peak > 0:
        target_peak = 10 ** (-1 / 20)
        voiceover = voiceover * (target_peak / peak)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    sf.write(args.output, voiceover, SAMPLE_RATE, subtype="PCM_16")
    metadata_path = args.output.with_suffix(".json")
    captions_path = args.output.with_name("captions.json")
    metadata_path.write_text(
        json.dumps(
            {
                "sampleRate": SAMPLE_RATE,
                "durationMs": round(voiceover.size / SAMPLE_RATE * 1000),
                "voice": args.voice,
                "language": args.lang,
                "speed": args.speed,
                "normalizedPeakDb": -1,
                "segments": segments,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    captions_path.write_text(
        json.dumps(captions, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {args.output} ({voiceover.size / SAMPLE_RATE:.2f}s)")
    print(f"Wrote {metadata_path}")
    print(f"Wrote {captions_path}")


if __name__ == "__main__":
    main()
