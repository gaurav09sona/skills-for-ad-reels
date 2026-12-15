#!/usr/bin/env python3
"""Transcribe a video's audio track with local Whisper.

Outputs JSON: {model, language, segments: [{start, end, text}], text}
First run downloads the model (~150MB for 'base') to ~/.cache/whisper.
"""
import argparse
import contextlib
import json
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, type=Path)
    ap.add_argument("--model", default="base",
                    help="tiny, base, small, medium, large-v3")
    ap.add_argument("--language", default=None, help="force language (else auto)")
    args = ap.parse_args()

    if not args.video.exists():
        print(f"video not found: {args.video}", file=sys.stderr)
        return 1

    try:
        import whisper  # type: ignore
    except ImportError:
        print("missing dep: pip install -U openai-whisper", file=sys.stderr)
        return 2

    # Whisper prints progress + language banner to stdout; redirect to stderr
    # so our stdout stays pure JSON for the orchestrator.
    with contextlib.redirect_stdout(sys.stderr):
        model = whisper.load_model(args.model)
        result = model.transcribe(
            str(args.video), language=args.language, verbose=False)

    segments = [
        {"start": round(s["start"], 3),
         "end": round(s["end"], 3),
         "text": s["text"].strip()}
        for s in result.get("segments", [])
    ]
    json.dump({
        "model": args.model,
        "language": result.get("language"),
        "text": result.get("text", "").strip(),
        "segments": segments,
    }, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
