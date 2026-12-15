#!/usr/bin/env python3
"""Generate one local Qwen3-TTS VoiceDesign clip from a prepared input file."""
from __future__ import annotations

import argparse
from pathlib import Path

from build_tts_input import SAFETY_PREFIX, SAFETY_SUFFIX


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=["design"], default="design")
    parser.add_argument("--single-chunk", action="store_true", help="kept for compatibility; one call is always used")
    parser.add_argument("--model-dir", type=Path, required=True)
    parser.add_argument("--text-file", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--instruct", required=True)
    parser.add_argument("--language", default="Chinese")
    parser.add_argument("--temperature", type=float, default=0.8)
    parser.add_argument("--max-tokens", type=int, default=6800)
    parser.add_argument("--top-k", type=int, default=50)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--repetition-penalty", type=float, default=1.05)
    parser.add_argument("--seed", type=int, default=68)
    args = parser.parse_args()

    if not args.model_dir.is_dir():
        parser.error("--model-dir must be an existing local VoiceDesign model directory")
    if args.output.exists() or args.output.suffix.lower() != ".wav":
        parser.error("--output must be a new WAV file")
    text = args.text_file.read_text(encoding="utf-8")
    body = text.removesuffix(SAFETY_SUFFIX)
    if len(text.splitlines()) != 1 or not text.endswith(SAFETY_SUFFIX) or not body or SAFETY_PREFIX in body:
        parser.error("--text-file must be one line of prepared narration followed by the safety suffix")

    import mlx.core as mx
    import numpy as np
    from mlx_audio.audio_io import write
    from mlx_audio.tts.utils import load_model

    mx.random.seed(args.seed)
    model = load_model(str(args.model_dir.resolve()))
    chunks = []
    sample_rate = None
    for result in model.generate_voice_design(
        text=text, instruct=args.instruct, language=args.language, temperature=args.temperature,
        max_tokens=args.max_tokens, top_k=args.top_k, top_p=args.top_p,
        repetition_penalty=args.repetition_penalty, verbose=False,
    ):
        if sample_rate is not None and sample_rate != int(result.sample_rate):
            raise RuntimeError("VoiceDesign returned inconsistent sample rates")
        sample_rate = int(result.sample_rate)
        chunks.append(np.asarray(result.audio, dtype=np.float32))
    if not chunks or not any(chunk.size for chunk in chunks):
        raise RuntimeError("VoiceDesign did not return audio")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    write(args.output, np.concatenate(chunks), sample_rate)
    print(f"VoiceDesign audio generated at {sample_rate} Hz")


if __name__ == "__main__":
    main()
