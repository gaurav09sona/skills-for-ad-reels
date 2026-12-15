#!/usr/bin/env python3
"""Transcribe downloaded audio files with faster-whisper."""

from __future__ import annotations

import argparse
from pathlib import Path

from faster_whisper import WhisperModel


def format_time(seconds: float) -> str:
    minutes = int(seconds // 60)
    secs = seconds - minutes * 60
    return f"{minutes:02d}:{secs:05.2f}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", help="Audio file path.")
    parser.add_argument("--out", help="Transcript output path.")
    parser.add_argument("--model", default="small", help="Whisper model size or local path.")
    parser.add_argument("--language", default="zh")
    parser.add_argument("--plain", action="store_true", help="Write plain merged text instead of timestamped lines.")
    args = parser.parse_args()

    audio = Path(args.audio)
    output = Path(args.out or f"transcripts/{audio.stem}.{args.model}.txt")
    output.parent.mkdir(parents=True, exist_ok=True)

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        str(audio),
        language=args.language,
        vad_filter=True,
        beam_size=5,
        initial_prompt="以下是中文短视频口播，主题包括文案、营销思维、产品文案、商业案例、品牌传播。",
    )

    rows = list(segments)
    if args.plain:
        text = "\n".join(segment.text.strip() for segment in rows if segment.text.strip())
    else:
        text = "\n".join(
            f"[{format_time(segment.start)}-{format_time(segment.end)}] {segment.text.strip()}"
            for segment in rows
            if segment.text.strip()
        )

    output.write_text(text + "\n", encoding="utf-8")
    print(f"{info.language} {info.language_probability:.3f} {len(rows)} {output}")


if __name__ == "__main__":
    main()
