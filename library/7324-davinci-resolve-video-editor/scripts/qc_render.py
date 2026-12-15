#!/usr/bin/env python3
"""Run technical QC on a rendered video and export representative frames."""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
from pathlib import Path


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, check=False, text=True, capture_output=True)


def probe(path: Path) -> dict:
    result = run([
        "ffprobe", "-v", "error", "-show_entries",
        "format=duration,size,bit_rate:stream=index,codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
        "-of", "json", str(path),
    ])
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return json.loads(result.stdout)


def audio_qc(path: Path) -> dict:
    result = run(["ffmpeg", "-hide_banner", "-i", str(path), "-filter_complex", "ebur128=peak=true", "-f", "null", os.devnull])
    text = result.stderr
    summary = text[text.rfind("Summary:"):] if "Summary:" in text else text
    integrated = re.search(r"I:\s+(-?[0-9.]+) LUFS", summary)
    peak = re.search(r"Peak:\s+(-?[0-9.]+) dBFS", summary)
    lra = re.search(r"LRA:\s+([0-9.]+) LU", summary)
    return {
        "integrated_lufs": float(integrated.group(1)) if integrated else None,
        "true_peak_dbtp": float(peak.group(1)) if peak else None,
        "loudness_range_lu": float(lra.group(1)) if lra else None,
    }


def black_frames(path: Path, duration: float, pixel_threshold: float) -> list[dict]:
    result = run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-vf", f"blackdetect=d={duration}:pix_th={pixel_threshold}",
        "-an", "-f", "null", os.devnull,
    ])
    pattern = re.compile(r"black_start:([0-9.]+) black_end:([0-9.]+) black_duration:([0-9.]+)")
    return [
        {"start": float(start), "end": float(end), "duration": float(length)}
        for start, end, length in pattern.findall(result.stderr)
    ]


def export_frames(path: Path, output_dir: Path, times: list[float]) -> list[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for index, time_seconds in enumerate(times, start=1):
        output = output_dir / f"frame_{index:02d}_{time_seconds:.2f}s.jpg"
        result = run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-ss", f"{time_seconds:.6f}", "-i", str(path), "-frames:v", "1", str(output),
        ])
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip())
        outputs.append(str(output.resolve()))
    return outputs


def parse_dense_range(value: str) -> tuple[float, float, float]:
    parts = [part.strip() for part in value.split(":")]
    if len(parts) not in {2, 3}:
        raise argparse.ArgumentTypeError("Dense range must be START:END or START:END:FPS")
    try:
        start = float(parts[0])
        end = float(parts[1])
        fps = float(parts[2]) if len(parts) == 3 else 6.0
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"Invalid dense range: {value}") from exc
    if not all(math.isfinite(item) for item in (start, end, fps)):
        raise argparse.ArgumentTypeError("Dense range values must be finite")
    if start < 0 or end <= start or fps <= 0:
        raise argparse.ArgumentTypeError("Dense range requires START >= 0, END > START, and FPS > 0")
    return start, end, fps


def export_dense_contact_sheet(
    path: Path,
    output_dir: Path,
    start: float,
    end: float,
    fps: float,
    width: int,
    max_frames: int,
    index: int,
    media_duration: float | None = None,
) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    if media_duration is not None and end > media_duration + 0.001:
        raise ValueError(f"Dense range ends at {end:.3f}s but the render ends at {media_duration:.3f}s")
    duration = end - start
    requested_sample_count = max(1, math.ceil(duration * fps))
    effective_fps = min(fps, max_frames / duration)
    sample_count = max(1, min(max_frames, math.ceil(duration * effective_fps)))
    columns = min(8, max(1, math.ceil(math.sqrt(sample_count))))
    rows = math.ceil(sample_count / columns)
    output = output_dir / (
        f"dense_{index:02d}_{start:.3f}-{end:.3f}_{effective_fps:.2f}fps.jpg"
    )
    video_filter = (
        f"fps={effective_fps:.6f},scale={width}:-2,"
        f"tile={columns}x{rows}:nb_frames={sample_count}:padding=4:margin=4:color=black"
    )
    result = run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", str(path), "-ss", f"{start:.6f}", "-t", f"{duration:.6f}",
        "-vf", video_filter, "-frames:v", "1", str(output),
    ])
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip())
    return {
        "path": str(output.resolve()),
        "start": start,
        "end": end,
        "requested_fps": fps,
        "effective_fps": effective_fps,
        "requested_sample_count": requested_sample_count,
        "sample_count": sample_count,
        "density_reduced": sample_count < requested_sample_count,
        "review_status": "insufficient-density" if sample_count < requested_sample_count else "ready",
        "grid": {"columns": columns, "rows": rows},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--sample-times", default="1,12,24,36")
    parser.add_argument(
        "--dense-range",
        action="append",
        default=[],
        type=parse_dense_range,
        metavar="START:END[:FPS]",
        help="Export a dense contact sheet for a fragile interval; repeat as needed.",
    )
    parser.add_argument("--dense-width", type=int, default=240)
    parser.add_argument("--dense-max-frames", type=int, default=120)
    parser.add_argument("--black-duration", type=float, default=0.08)
    parser.add_argument("--black-threshold", type=float, default=0.10)
    args = parser.parse_args()
    source = args.input.expanduser().resolve()
    if not source.exists():
        raise SystemExit(f"Missing render: {source}")
    if args.dense_width <= 0 or args.dense_max_frames <= 0:
        raise SystemExit("--dense-width and --dense-max-frames must be positive")

    times = [float(value.strip()) for value in args.sample_times.split(",") if value.strip()]
    if not all(math.isfinite(value) and value >= 0 for value in times):
        raise SystemExit("--sample-times values must be finite and nonnegative")
    source_probe = probe(source)
    raw_duration = (source_probe.get("format") or {}).get("duration")
    try:
        source_duration = float(raw_duration)
    except (TypeError, ValueError) as exc:
        raise SystemExit("Could not determine a finite render duration for dense QC") from exc
    if args.dense_range and (not math.isfinite(source_duration) or source_duration <= 0):
        raise SystemExit("Could not determine a finite render duration for dense QC")
    dense_sheets = [
        export_dense_contact_sheet(
            source,
            args.output_dir / "dense",
            start,
            end,
            fps,
            args.dense_width,
            args.dense_max_frames,
            index,
            source_duration,
        )
        for index, (start, end, fps) in enumerate(args.dense_range, start=1)
    ]
    report = {
        "source": str(source),
        "probe": source_probe,
        "audio": audio_qc(source),
        "black_intervals": black_frames(source, args.black_duration, args.black_threshold),
        "sample_frames": export_frames(source, args.output_dir / "frames", times),
        "dense_contact_sheets": dense_sheets,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    report_path = args.output_dir / "qc_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"audio": report["audio"], "black_intervals": report["black_intervals"]}, indent=2))
    print(f"Wrote QC report: {report_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
