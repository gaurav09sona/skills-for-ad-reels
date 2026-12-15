#!/usr/bin/env python3
import argparse
import json
import shutil
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from pipeline.audio import extract_audio, get_cache_dir, get_hash, CACHE_DIR
from pipeline.asr import transcribe as run_asr, DEFAULT_MODEL
from pipeline.diarize import diarize as run_diarize
from pipeline.merge import merge, MAX_SEGMENT_SECONDS
from pipeline.srt_writer import write_srt


def process_video(video_path: Path, model: str, no_cache: bool) -> None:
    # Check no_cache BEFORE get_cache_dir creates the directory
    if no_cache:
        cache_root = CACHE_DIR / get_hash(video_path)
        if cache_root.exists():
            shutil.rmtree(cache_root)
            print(f"  [cache] cleared")

    srt_path = video_path.with_suffix(".srt")
    print(f"\n[{video_path.name}]")

    extract_audio(video_path)
    asr_result = run_asr(video_path, model=model)
    diar_result = run_diarize(video_path)

    segments = merge(asr_result, diar_result, max_seconds=MAX_SEGMENT_SECONDS)

    cache = get_cache_dir(video_path)
    seg_path = cache / "segments.json"
    seg_path.write_text(json.dumps(segments, ensure_ascii=False, indent=2))

    write_srt(segments, srt_path)
    print(f"  [done] → {srt_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Transcribe video to SRT")
    parser.add_argument("input", help="Video file (.mp4) or folder")
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help="Whisper model short name, e.g. large-v3 (default) or medium",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Clear cache for each video and rerun all stages",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if input_path.is_dir():
        videos = sorted(input_path.glob("*.mp4"))
        if not videos:
            print(f"No .mp4 files found in {input_path}")
            return
    else:
        videos = [input_path]

    for video in videos:
        process_video(video, model=args.model, no_cache=args.no_cache)


if __name__ == "__main__":
    main()
