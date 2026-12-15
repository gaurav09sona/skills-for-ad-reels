#!/usr/bin/env python3
"""Extract frames from a video at a target FPS using ffmpeg.

Outputs JSON manifest: {out_dir, fps, duration_seconds, frames: [{path, t}]}
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def probe_duration(video: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(video)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def extract(video: Path, out_dir: Path, fps: float, max_width: int) -> list[dict]:
    out_dir.mkdir(parents=True, exist_ok=True)
    pattern = out_dir / "frame_%05d.jpg"
    vf = f"fps={fps},scale='min({max_width},iw)':-2"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
         "-vf", vf, "-q:v", "3", str(pattern)],
        check=True,
    )
    frames = sorted(out_dir.glob("frame_*.jpg"))
    return [
        {"path": str(p), "t": round((i + 0.5) / fps, 3)}
        for i, p in enumerate(frames)
    ]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, type=Path)
    ap.add_argument("--out-dir", type=Path, default=None)
    ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--max-width", type=int, default=1024)
    args = ap.parse_args()

    if not args.video.exists():
        print(f"video not found: {args.video}", file=sys.stderr)
        return 1

    out_dir = args.out_dir or Path(tempfile.mkdtemp(prefix="video_frames_"))
    duration = probe_duration(args.video)
    frames = extract(args.video, out_dir, args.fps, args.max_width)

    json.dump({
        "out_dir": str(out_dir),
        "fps": args.fps,
        "duration_seconds": duration,
        "frame_count": len(frames),
        "frames": frames,
    }, sys.stdout, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
