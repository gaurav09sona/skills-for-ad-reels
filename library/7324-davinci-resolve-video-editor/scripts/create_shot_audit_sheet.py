#!/usr/bin/env python3
"""Create contact-sheet frames and a shot-audit template for video editing."""

from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
from pathlib import Path


VIDEO_EXTS = {".mp4", ".mov", ".mxf", ".avi", ".mkv", ".m4v"}


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=True, text=True, capture_output=True)


def ffprobe_duration(path: Path) -> float:
    result = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(path),
        ]
    )
    data = json.loads(result.stdout)
    return float(data["format"]["duration"])


def sample_time(duration: float, fraction: float) -> float:
    if duration <= 0:
        return 0.0
    return max(0.0, min(duration - 0.05, duration * fraction))


def extract_frame(video: Path, time_seconds: float, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-y",
            "-ss",
            f"{time_seconds:.3f}",
            "-i",
            str(video),
            "-frames:v",
            "1",
            "-vf",
            "scale=360:-1",
            str(output),
        ]
    )


def make_contact_sheet(frames: list[Path], output: Path, columns: int) -> None:
    if not frames:
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    columns = max(1, columns)
    rows = math.ceil(len(frames) / columns)
    inputs: list[str] = []
    for frame in frames:
        inputs.extend(["-i", str(frame)])

    cell_width = 360
    cell_height = 640
    padding = 8
    filters: list[str] = []
    labels: list[str] = []
    positions: list[str] = []
    for index in range(len(frames)):
        label = f"v{index}"
        filters.append(
            f"[{index}:v]scale={cell_width}:{cell_height}:force_original_aspect_ratio=decrease,"
            f"pad={cell_width}:{cell_height}:(ow-iw)/2:(oh-ih)/2:color=black[{label}]"
        )
        labels.append(f"[{label}]")
        column = index % columns
        row = index // columns
        positions.append(f"{column * (cell_width + padding)}_{row * (cell_height + padding)}")
    filters.append(
        f"{''.join(labels)}xstack=inputs={len(frames)}:layout={'|'.join(positions)}:fill=black[out]"
    )
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            *inputs,
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[out]",
            "-frames:v",
            "1",
            str(output),
        ]
    )


def write_audit_template(rows: list[dict[str, str]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "clip",
                "sample_time",
                "frame_path",
                "visible_subject_action",
                "shot_type",
                "emotion",
                "motion",
                "technical_issues",
                "narrative_role",
                "best_range",
                "use_or_reject",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Create video contact sheets and a shot-audit CSV template.")
    parser.add_argument("media_dir", type=Path, help="Directory containing source clips.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for frames, contact sheet, and CSV.")
    parser.add_argument("--fractions", default="0.25,0.5,0.75", help="Comma-separated sample positions per clip.")
    parser.add_argument("--columns", type=int, default=4, help="Contact sheet columns.")
    args = parser.parse_args()

    fractions = [float(value.strip()) for value in args.fractions.split(",") if value.strip()]
    videos = sorted(path for path in args.media_dir.rglob("*") if path.suffix.lower() in VIDEO_EXTS)
    if not videos:
        raise SystemExit(f"No video files found in {args.media_dir}")

    frames: list[Path] = []
    rows: list[dict[str, str]] = []
    for clip_index, video in enumerate(videos, start=1):
        duration = ffprobe_duration(video)
        for sample_index, fraction in enumerate(fractions, start=1):
            seconds = sample_time(duration, fraction)
            frame = args.output_dir / "frames" / f"{clip_index:03d}_{sample_index:02d}_{video.stem}.jpg"
            extract_frame(video, seconds, frame)
            frames.append(frame)
            rows.append(
                {
                    "clip": str(video),
                    "sample_time": f"{seconds:.3f}",
                    "frame_path": str(frame),
                    "visible_subject_action": "",
                    "shot_type": "",
                    "emotion": "",
                    "motion": "",
                    "technical_issues": "",
                    "narrative_role": "",
                    "best_range": "",
                    "use_or_reject": "",
                }
            )

    make_contact_sheet(frames, args.output_dir / "shot_contact_sheet.jpg", args.columns)
    write_audit_template(rows, args.output_dir / "shot_audit_template.csv")
    print(f"Created {len(frames)} frames from {len(videos)} clips in {args.output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
