#!/usr/bin/env python3
"""Run frame extraction + transcription in parallel, emit a combined manifest.

Usage:
    python analyze_video.py --video path/to/file.mp4 [--fps 1] [--max-width 1024]
                            [--whisper-model base] [--no-transcribe]

Output (stdout JSON):
    {
      "video": "...",
      "duration_seconds": ...,
      "frames": {out_dir, fps, frame_count, frames: [{path, t}]},
      "transcript": {model, language, text, segments: [{start, end, text}]} | null
    }

The frames dir is ephemeral (created under $TMPDIR). Delete when done.
"""
import argparse
import concurrent.futures as cf
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run_frames(video: Path, fps: float, max_width: int, out_dir: Path) -> dict:
    r = subprocess.run(
        [sys.executable, str(HERE / "extract_frames.py"),
         "--video", str(video), "--fps", str(fps),
         "--max-width", str(max_width), "--out-dir", str(out_dir)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(r.stdout)


def run_transcript(video: Path, model: str) -> dict:
    r = subprocess.run(
        [sys.executable, str(HERE / "transcribe_audio.py"),
         "--video", str(video), "--model", model],
        capture_output=True, text=True, check=True,
    )
    return json.loads(r.stdout)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, type=Path)
    ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--max-width", type=int, default=1024)
    ap.add_argument("--whisper-model", default="base")
    ap.add_argument("--no-transcribe", action="store_true")
    args = ap.parse_args()

    if not args.video.exists():
        print(f"video not found: {args.video}", file=sys.stderr)
        return 1

    frames_dir = Path(tempfile.mkdtemp(prefix="video_frames_"))

    with cf.ThreadPoolExecutor(max_workers=2) as ex:
        f_future = ex.submit(run_frames, args.video, args.fps, args.max_width, frames_dir)
        t_future = None if args.no_transcribe else ex.submit(
            run_transcript, args.video, args.whisper_model)
        frames = f_future.result()
        transcript = t_future.result() if t_future else None

    out = {
        "video": str(args.video.resolve()),
        "duration_seconds": frames["duration_seconds"],
        "frames": frames,
        "transcript": transcript,
    }
    json.dump(out, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
