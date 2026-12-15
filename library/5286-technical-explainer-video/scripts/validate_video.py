#!/usr/bin/env python3
"""Inspect a rendered explainer video with ffprobe and ffmpeg.

This script performs technical checks only. Visual correctness, typography,
subtitle occlusion, and teaching quality still require human/agent review.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any, Optional


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True, check=False)


def parse_rate(value: Optional[str]) -> Optional[float]:
    if not value or value in {"0/0", "N/A"}:
        return None
    try:
        return float(Fraction(value))
    except (ValueError, ZeroDivisionError):
        return None


def parse_intervals(text: str, pattern: str) -> list[dict[str, float]]:
    intervals: list[dict[str, float]] = []
    for match in re.finditer(pattern, text):
        start = float(match.group("start"))
        end = float(match.group("end"))
        intervals.append({"start": start, "end": end, "duration": max(0.0, end - start)})
    return intervals


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--require-audio", action="store_true")
    parser.add_argument("--expected-duration", type=float)
    parser.add_argument("--duration-tolerance", type=float, default=1.0)
    parser.add_argument("--expected-fps", type=float)
    parser.add_argument("--fps-tolerance", type=float, default=0.02)
    parser.add_argument("--min-width", type=int)
    parser.add_argument("--min-height", type=int)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    ffprobe = shutil.which("ffprobe")
    ffmpeg = shutil.which("ffmpeg")
    if not ffprobe or not ffmpeg:
        print("ffprobe and ffmpeg must both be available on PATH", file=sys.stderr)
        return 2
    if not args.video.is_file():
        print(f"video not found: {args.video}", file=sys.stderr)
        return 2

    probe = run([
        ffprobe,
        "-v", "error",
        "-show_streams",
        "-show_format",
        "-of", "json",
        str(args.video),
    ])
    if probe.returncode != 0:
        print(probe.stderr.strip(), file=sys.stderr)
        return 2

    metadata: dict[str, Any] = json.loads(probe.stdout)
    streams = metadata.get("streams", [])
    video_streams = [stream for stream in streams if stream.get("codec_type") == "video"]
    audio_streams = [stream for stream in streams if stream.get("codec_type") == "audio"]
    primary_video = video_streams[0] if video_streams else {}
    duration_value = metadata.get("format", {}).get("duration")
    duration = float(duration_value) if duration_value not in {None, "N/A"} else None
    fps = parse_rate(primary_video.get("avg_frame_rate") or primary_video.get("r_frame_rate"))

    failures: list[str] = []
    warnings: list[str] = []
    if not video_streams:
        failures.append("no video stream")
    if args.require_audio and not audio_streams:
        failures.append("required audio stream is missing")
    if args.expected_duration is not None:
        if duration is None or abs(duration - args.expected_duration) > args.duration_tolerance:
            failures.append(
                f"duration {duration!r}s differs from expected {args.expected_duration}s "
                f"by more than {args.duration_tolerance}s"
            )
    if args.expected_fps is not None:
        if fps is None or abs(fps - args.expected_fps) > args.fps_tolerance:
            failures.append(
                f"frame rate {fps!r} differs from expected {args.expected_fps} "
                f"by more than {args.fps_tolerance}"
            )
    width = primary_video.get("width")
    height = primary_video.get("height")
    if args.min_width is not None and (not isinstance(width, int) or width < args.min_width):
        failures.append(f"width {width!r} is below {args.min_width}")
    if args.min_height is not None and (not isinstance(height, int) or height < args.min_height):
        failures.append(f"height {height!r} is below {args.min_height}")

    decode = run([ffmpeg, "-v", "error", "-i", str(args.video), "-f", "null", "-"])
    if decode.returncode != 0 or decode.stderr.strip():
        failures.append("full decode reported errors")

    black_scan = run([
        ffmpeg, "-hide_banner", "-i", str(args.video),
        "-vf", "blackdetect=d=0.20:pic_th=0.98:pix_th=0.10", "-an", "-f", "null", "-",
    ])
    black_intervals = parse_intervals(
        black_scan.stderr,
        r"black_start:(?P<start>[0-9.]+)\s+black_end:(?P<end>[0-9.]+)",
    )

    freeze_scan = run([
        ffmpeg, "-hide_banner", "-i", str(args.video),
        "-vf", "freezedetect=n=-55dB:d=2", "-an", "-f", "null", "-",
    ])
    freeze_starts = [float(value) for value in re.findall(r"freeze_start:\s*([0-9.]+)", freeze_scan.stderr)]
    freeze_ends = [float(value) for value in re.findall(r"freeze_end:\s*([0-9.]+)", freeze_scan.stderr)]
    freeze_intervals = [
        {"start": start, "end": end, "duration": max(0.0, end - start)}
        for start, end in zip(freeze_starts, freeze_ends)
    ]

    silence_intervals: list[dict[str, float]] = []
    if audio_streams:
        silence_scan = run([
            ffmpeg, "-hide_banner", "-i", str(args.video),
            "-af", "silencedetect=n=-45dB:d=1.0", "-vn", "-f", "null", "-",
        ])
        silence_starts = [float(value) for value in re.findall(r"silence_start:\s*([0-9.]+)", silence_scan.stderr)]
        silence_ends = [float(value) for value in re.findall(r"silence_end:\s*([0-9.]+)", silence_scan.stderr)]
        silence_intervals = [
            {"start": start, "end": end, "duration": max(0.0, end - start)}
            for start, end in zip(silence_starts, silence_ends)
        ]

    if black_intervals:
        warnings.append(f"detected {len(black_intervals)} black interval(s); inspect whether intentional")
    if freeze_intervals:
        warnings.append(f"detected {len(freeze_intervals)} freeze interval(s); inspect explanatory holds")
    if silence_intervals:
        warnings.append(f"detected {len(silence_intervals)} silence interval(s); inspect narration continuity")

    report = {
        "file": str(args.video.resolve()),
        "passed": not failures,
        "failures": failures,
        "warnings": warnings,
        "summary": {
            "duration": duration,
            "width": width,
            "height": height,
            "fps": fps,
            "video_codec": primary_video.get("codec_name"),
            "audio_streams": [
                {
                    "codec": stream.get("codec_name"),
                    "sample_rate": stream.get("sample_rate"),
                    "channels": stream.get("channels"),
                }
                for stream in audio_streams
            ],
        },
        "detections": {
            "black_intervals": black_intervals,
            "freeze_intervals": freeze_intervals,
            "silence_intervals": silence_intervals,
        },
    }

    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main())
