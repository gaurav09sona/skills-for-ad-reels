#!/usr/bin/env python3
"""Create reproducible metadata, visual statistics, cut samples, and an overview.

Requires ffmpeg and ffprobe on PATH. Uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path


def run(cmd: list[str], *, capture_stdout: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        check=True,
        stdout=subprocess.PIPE if capture_stdout else None,
        stderr=subprocess.PIPE,
    )


def probe(path: Path) -> dict:
    result = run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(path),
    ])
    return json.loads(result.stdout.decode("utf-8", errors="replace"))


def duration_seconds(metadata: dict) -> float:
    value = metadata.get("format", {}).get("duration")
    if value:
        return float(value)
    values = [
        float(s["duration"])
        for s in metadata.get("streams", [])
        if s.get("duration")
    ]
    if not values:
        raise ValueError("Could not determine video duration")
    return max(values)


def make_overview(video: Path, output: Path, duration: float, cells: int) -> dict:
    count = max(4, min(cells, 64))
    cols = min(8, max(2, math.ceil(math.sqrt(count * 16 / 9))))
    rows = math.ceil(count / cols)
    interval = duration / count
    frame_vf = (
        "scale=320:180:force_original_aspect_ratio=decrease,"
        "pad=320:180:(ow-iw)/2:(oh-ih)/2:black"
    )
    with tempfile.TemporaryDirectory(prefix="filmcraft-overview-") as temp_name:
        temp = Path(temp_name)
        written = 0
        for index in range(count):
            timestamp = min(duration - 0.05, (index + 0.5) * interval)
            frame_path = temp / f"frame-{written:03d}.jpg"
            result = subprocess.run([
                "ffmpeg", "-hide_banner", "-loglevel", "error",
                "-ss", f"{timestamp:.3f}", "-i", str(video),
                "-vf", frame_vf, "-frames:v", "1", "-q:v", "3",
                "-y", str(frame_path),
            ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False)
            if result.returncode == 0 and frame_path.is_file():
                written += 1
        if written < 4:
            raise RuntimeError("Fewer than four overview frames could be decoded")
        cols = min(cols, written)
        rows = math.ceil(written / cols)
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-framerate", "1",
            "-start_number", "0", "-i", str(temp / "frame-%03d.jpg"),
            "-vf", f"tile={cols}x{rows}:padding=4:margin=4",
            "-frames:v", "1", "-y", str(output),
        ], capture_stdout=False)
    return {"cells": written, "columns": cols, "rows": rows, "interval_seconds": interval}


def visual_stats(video: Path, duration: float, samples: int) -> dict:
    interval = duration / max(1, samples)
    width, height = 160, 90
    frame_bytes = width * height * 3
    frames = []
    for index in range(samples):
        timestamp = min(duration - 0.05, (index + 0.5) * interval)
        result = subprocess.run([
            "ffmpeg", "-hide_banner", "-loglevel", "error",
            "-ss", f"{timestamp:.3f}", "-i", str(video),
            "-vf", f"scale={width}:{height}", "-frames:v", "1",
            "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        data = result.stdout
        if len(data) != frame_bytes:
            continue
        black = white = chromatic = 0
        lum_sum = 0.0
        pixels = width * height
        for i in range(0, len(data), 3):
            r, g, b = data[i], data[i + 1], data[i + 2]
            lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
            lum_sum += lum
            black += lum < 24
            white += lum > 232
            chromatic += (max(r, g, b) - min(r, g, b)) > 45
        frames.append({
            "mean_luma": lum_sum / pixels,
            "black_fraction": black / pixels,
            "white_fraction": white / pixels,
            "chromatic_fraction": chromatic / pixels,
        })
    if not frames:
        raise RuntimeError("No frames were decoded for visual statistics")
    aggregate = {
        key: statistics.fmean(frame[key] for frame in frames)
        for key in frames[0]
    }
    return {
        "sample_count": len(frames),
        "interval_seconds": interval,
        "aggregate": {k: round(v, 6) for k, v in aggregate.items()},
    }


def cut_sample(video: Path, start: float, length: float, threshold: float) -> dict:
    vf = f"scale=320:-1,select='gt(scene,{threshold})',showinfo"
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-ss", f"{start:.3f}", "-i", str(video),
        "-t", f"{length:.3f}", "-an", "-vf", vf, "-f", "null", "-",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False)
    log = result.stderr.decode("utf-8", errors="replace")
    times = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", log)]
    intervals = [b - a for a, b in zip(times, times[1:]) if b >= a]
    return {
        "start_seconds": round(start, 3),
        "length_seconds": round(length, 3),
        "threshold": threshold,
        "detected_cuts": len(times),
        "mean_interval_seconds": round(statistics.fmean(intervals), 3) if intervals else None,
        "median_interval_seconds": round(statistics.median(intervals), 3) if intervals else None,
    }


def silence_sample(video: Path, start: float, length: float) -> dict:
    result = subprocess.run([
        "ffmpeg", "-hide_banner", "-ss", f"{start:.3f}", "-i", str(video),
        "-t", f"{length:.3f}", "-vn",
        "-af", "silencedetect=noise=-40dB:d=0.7", "-f", "null", "-",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, check=False)
    log = result.stderr.decode("utf-8", errors="replace")
    durations = [float(x) for x in re.findall(r"silence_duration: ([0-9.]+)", log)]
    return {
        "start_seconds": round(start, 3),
        "length_seconds": round(length, 3),
        "events": len(durations),
        "total_seconds": round(sum(durations), 3),
        "longest_seconds": round(max(durations), 3) if durations else 0.0,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("video", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--overview-cells", type=int, default=36)
    parser.add_argument("--visual-samples", type=int, default=48)
    parser.add_argument("--cut-window", type=float, default=180.0)
    parser.add_argument("--scene-threshold", type=float, default=0.28)
    args = parser.parse_args()

    if not args.video.is_file():
        parser.error(f"Video not found: {args.video}")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            parser.error(f"{tool} was not found on PATH")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    metadata = probe(args.video)
    duration = duration_seconds(metadata)
    overview_path = args.output_dir / "overview.jpg"
    overview = make_overview(args.video, overview_path, duration, args.overview_cells)
    visuals = visual_stats(args.video, duration, args.visual_samples)

    window = min(args.cut_window, duration)
    starts = [
        max(0.0, min(duration - window, duration * fraction - window / 2))
        for fraction in (0.2, 0.5, 0.8)
    ]
    cuts = [cut_sample(args.video, start, window, args.scene_threshold) for start in starts]
    silences = [silence_sample(args.video, start, window) for start in starts]

    summary = {
        "source": str(args.video.resolve()),
        "duration_seconds": round(duration, 3),
        "overview": {**overview, "path": str(overview_path.resolve())},
        "visual_statistics": visuals,
        "cut_samples": cuts,
        "silence_samples": silences,
        "notes": [
            "Statistics are samples, not whole-film ground truth.",
            "Burned-in subtitles and letterboxing affect pixel measurements.",
            "Scene thresholds also detect flashes, fades, and graphic transitions.",
        ],
        "probe": metadata,
    }
    json_path = args.output_dir / "analysis.json"
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "analysis": str(json_path.resolve()),
        "overview": str(overview_path.resolve()),
        "duration_seconds": round(duration, 3),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except subprocess.CalledProcessError as exc:
        message = exc.stderr.decode("utf-8", errors="replace") if exc.stderr else str(exc)
        print(message, file=sys.stderr)
        raise SystemExit(exc.returncode or 1)
