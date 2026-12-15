"""Run technical QA on a rendered candidate and promote it only after a pass."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any, Optional

from media_utils import atomic_write_json, find_executable, normalize_path, run_command


PRESET_DIMENSIONS = {
    ("landscape-1080p", "final"): (1920, 1080),
    ("landscape-1080p", "preview"): (640, 360),
    ("portrait-1080p", "final"): (1080, 1920),
    ("portrait-1080p", "preview"): (360, 640),
    ("square-1080p", "final"): (1080, 1080),
    ("square-1080p", "preview"): (540, 540),
}


def _scan(ffmpeg: str, path: Path, option: str, value: str) -> str:
    result = run_command(
        [
            ffmpeg,
            "-hide_banner",
            "-nostats",
            "-i",
            str(path),
            option,
            value,
            "-f",
            "null",
            os.devnull,
        ],
        check=False,
    )
    return result.stderr


def _ranges(text: str, prefix: str) -> list[dict[str, Optional[float]]]:
    starts = [float(value) for value in re.findall(rf"{prefix}_start:\s*([-0-9.]+)", text)]
    ends = [float(value) for value in re.findall(rf"{prefix}_end:\s*([-0-9.]+)", text)]
    ranges = []
    for index, start in enumerate(starts):
        end = ends[index] if index < len(ends) else None
        ranges.append(
            {
                "start": start,
                "end": end,
                "duration": None if end is None else max(0.0, end - start),
            }
        )
    return ranges


def _loudness(ffmpeg: str, path: Path) -> dict[str, Optional[float]]:
    text = _scan(
        ffmpeg,
        path,
        "-af",
        "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
    )
    values: dict[str, Optional[float]] = {
        "integrated_lufs": None,
        "true_peak_dbfs": None,
        "loudness_range_lu": None,
    }
    for key, target in (
        ("input_i", "integrated_lufs"),
        ("input_tp", "true_peak_dbfs"),
        ("input_lra", "loudness_range_lu"),
    ):
        match = re.search(rf'"{key}"\s*:\s*"?([-+a-zA-Z0-9.]+)"?', text)
        if match:
            try:
                values[target] = float(match.group(1))
            except ValueError:
                pass
    return values


def analyze_output(
    path: Path,
    *,
    ffmpeg: str,
    ffprobe: str,
    expected_width: int,
    expected_height: int,
    expected_duration: float,
) -> dict[str, Any]:
    """Decode and inspect one candidate, separating blockers from warnings."""
    candidate = path.resolve()
    probe_result = run_command(
        [
            ffprobe,
            "-v",
            "error",
            "-show_streams",
            "-show_format",
            "-of",
            "json",
            str(candidate),
        ],
        check=False,
    )
    try:
        probe = json.loads(probe_result.stdout) if probe_result.returncode == 0 else {}
    except json.JSONDecodeError:
        probe = {}
    streams = probe.get("streams") or []
    video = next((item for item in streams if item.get("codec_type") == "video"), None)
    audio = next((item for item in streams if item.get("codec_type") == "audio"), None)
    try:
        actual_duration = float((probe.get("format") or {}).get("duration"))
    except (TypeError, ValueError):
        actual_duration = None

    decode = run_command(
        [ffmpeg, "-v", "error", "-i", str(candidate), "-f", "null", os.devnull],
        check=False,
    )
    duration_tolerance = max(0.25, expected_duration * 0.05)
    checks = {
        "file_nonempty": candidate.is_file() and candidate.stat().st_size > 0,
        "probe": probe_result.returncode == 0,
        "full_decode": decode.returncode == 0,
        "video_stream": video is not None,
        "dimensions": video is not None
        and video.get("width") == expected_width
        and video.get("height") == expected_height,
        "pixel_format": video is not None and video.get("pix_fmt") == "yuv420p",
        "duration": actual_duration is not None
        and abs(actual_duration - expected_duration) <= duration_tolerance,
    }

    black_text = _scan(ffmpeg, candidate, "-vf", "blackdetect=d=0.5:pix_th=0.10")
    freeze_text = _scan(ffmpeg, candidate, "-vf", "freezedetect=n=-50dB:d=2")
    silence_segments = []
    loudness = {
        "integrated_lufs": None,
        "true_peak_dbfs": None,
        "loudness_range_lu": None,
    }
    if audio is not None:
        silence_text = _scan(ffmpeg, candidate, "-af", "silencedetect=n=-50dB:d=1")
        silence_segments = _ranges(silence_text, "silence")
        loudness = _loudness(ffmpeg, candidate)

    diagnostics = {
        "black_segments": _ranges(black_text, "black"),
        "freeze_segments": _ranges(freeze_text, "freeze"),
        "silence_segments": silence_segments,
        "loudness": loudness,
    }
    warnings = []
    if diagnostics["black_segments"]:
        warnings.append("black frames of at least 0.5 seconds detected")
    if diagnostics["freeze_segments"]:
        warnings.append("frozen frames of at least 2 seconds detected")
    if diagnostics["silence_segments"]:
        warnings.append("source-audio silence of at least 1 second detected")
    true_peak = loudness["true_peak_dbfs"]
    if true_peak is not None and true_peak > -0.5:
        warnings.append("true peak is above -0.5 dBFS")

    return {
        "schema_version": 1,
        "candidate": normalize_path(candidate),
        "critical_pass": all(checks.values()),
        "checks": checks,
        "expected": {
            "width": expected_width,
            "height": expected_height,
            "duration": expected_duration,
            "duration_tolerance": duration_tolerance,
        },
        "actual": {
            "width": None if video is None else video.get("width"),
            "height": None if video is None else video.get("height"),
            "pixel_format": None if video is None else video.get("pix_fmt"),
            "duration": actual_duration,
            "has_audio": audio is not None,
        },
        "diagnostics": diagnostics,
        "warnings": warnings,
        "decode_error": decode.stderr.strip() or None,
    }


def promote_candidate(candidate: Path, destination: Path, report: dict[str, Any]) -> Path:
    """Atomically copy a byte-identical candidate only after critical QA passes."""
    if not report.get("critical_pass"):
        raise ValueError("candidate failed critical QA and cannot be promoted")
    source = candidate.resolve()
    target = destination.resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_name: Optional[str] = None
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            dir=target.parent, prefix=f".{target.name}.", suffix=".tmp"
        )
        os.close(descriptor)
        shutil.copy2(source, temporary_name)
        os.replace(temporary_name, target)
        temporary_name = None
    finally:
        if temporary_name is not None and os.path.exists(temporary_name):
            os.unlink(temporary_name)
    return target


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument(
        "--preset", choices=["landscape-1080p", "portrait-1080p", "square-1080p"]
    )
    parser.add_argument("--quality", choices=["preview", "final"], default="preview")
    parser.add_argument("--expected-width", type=int)
    parser.add_argument("--expected-height", type=int)
    parser.add_argument("--expected-duration", type=float, required=True)
    parser.add_argument("--promote", type=Path)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    if args.preset:
        width, height = PRESET_DIMENSIONS[(args.preset, args.quality)]
    elif args.expected_width and args.expected_height:
        width, height = args.expected_width, args.expected_height
    else:
        print("Provide --preset or both --expected-width and --expected-height", file=sys.stderr)
        return 2
    try:
        report = analyze_output(
            args.candidate,
            ffmpeg=find_executable(args.ffmpeg),
            ffprobe=find_executable(args.ffprobe),
            expected_width=width,
            expected_height=height,
            expected_duration=args.expected_duration,
        )
        atomic_write_json(args.report, report)
        if args.promote is not None:
            promote_candidate(args.candidate, args.promote, report)
    except (FileNotFoundError, OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    print(args.report)
    return 0 if report["critical_pass"] else 3


if __name__ == "__main__":
    raise SystemExit(main())
