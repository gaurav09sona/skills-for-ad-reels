#!/usr/bin/env python3
"""Measure consecutive-frame luminance change and report suspicious timestamps."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tempfile
from fractions import Fraction
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw


def percentile(values: list[float], percent: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    position = (len(ordered) - 1) * percent / 100.0
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def read_exact(stream: object, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining:
        chunk = stream.read(remaining)  # type: ignore[attr-defined]
        if not chunk:
            break
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def probe_fps(video: Path, ffprobe: str) -> float:
    command = [
        ffprobe,
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=avg_frame_rate",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(video),
    ]
    value = subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()
    fps = float(Fraction(value))
    if fps <= 0:
        raise ValueError("video frame rate must be positive")
    return fps


def load_shots(path: Path | None) -> list[dict[str, Any]]:
    if path is None:
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    shots = data.get("shots") if isinstance(data, dict) else data
    if not isinstance(shots, list):
        raise ValueError("manifest must contain a shots array")
    normalized = []
    for position, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            continue
        start = shot.get("start")
        end = shot.get("end")
        if (start is None or end is None) and isinstance(shot.get("time_range_s"), list):
            start, end = shot["time_range_s"]
        normalized.append(
            {
                "shot_id": str(shot.get("shot_id") or shot.get("id") or f"shot-{position:02d}"),
                "start": float(start),
                "end": float(end),
            }
        )
    return normalized


def parse_roi(value: str | None, width: int, height: int) -> tuple[int, int, int, int] | None:
    if value is None:
        return None
    parts = [int(part.strip()) for part in value.split(",")]
    if len(parts) != 4:
        raise ValueError("--roi must be x,y,width,height in sampled pixels")
    x, y, w, h = parts
    if x < 0 or y < 0 or w < 1 or h < 1 or x + w > width or y + h > height:
        raise ValueError("--roi is outside the sampled frame")
    return x, y, w, h


def delta_stats(values: list[float]) -> dict[str, float | int]:
    if not values:
        return {"pairs": 0, "mean": 0.0, "p95": 0.0, "peak": 0.0}
    return {
        "pairs": len(values),
        "mean": round(sum(values) / len(values), 3),
        "p95": round(percentile(values, 95), 3),
        "peak": round(max(values), 3),
    }


def build_peak_strip(video: Path, peaks: list[dict[str, Any]], output: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None or not peaks:
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    samples: list[tuple[str, Image.Image]] = []
    with tempfile.TemporaryDirectory(
        prefix="ink-motion-peaks-",
        dir=output.parent,
        ignore_cleanup_errors=True,
    ) as temp:
        root = Path(temp)
        for peak_index, peak in enumerate(peaks[:6]):
            center = float(peak["time"])
            for offset in (-0.083, 0.0, 0.083):
                timestamp = max(0.0, center + offset)
                path = root / f"peak-{peak_index:02d}-{offset:+.3f}.jpg"
                subprocess.run(
                    [
                        ffmpeg,
                        "-y",
                        "-v",
                        "error",
                        "-ss",
                        f"{timestamp:.6f}",
                        "-i",
                        str(video),
                        "-frames:v",
                        "1",
                        "-q:v",
                        "2",
                        str(path),
                    ],
                    check=True,
                )
                samples.append((f"{timestamp:.3f}s", Image.open(path).convert("RGB")))
        cell_w, cell_h, label_h, columns = 180, 320, 24, 3
        rows = (len(samples) + columns - 1) // columns
        sheet = Image.new("RGB", (cell_w * columns, (cell_h + label_h) * rows), "#1d1c19")
        draw = ImageDraw.Draw(sheet)
        for index, (label, image) in enumerate(samples):
            image.thumbnail((cell_w, cell_h), Image.Resampling.LANCZOS)
            x0 = (index % columns) * cell_w
            y0 = (index // columns) * (cell_h + label_h)
            sheet.paste(image, (x0 + (cell_w - image.width) // 2, y0))
            draw.text((x0 + 6, y0 + cell_h + 5), label, fill="#eee9de")
        sheet.save(output, quality=92)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--sample-width", type=int, default=96)
    parser.add_argument("--sample-height", type=int, default=96)
    parser.add_argument("--near-static", type=float, default=0.5)
    parser.add_argument("--large-change", type=float, default=4.0)
    parser.add_argument("--top", type=int, default=12)
    parser.add_argument("--fail-peak", type=float)
    parser.add_argument("--roi", help="Optional x,y,width,height in sampled pixels")
    parser.add_argument("--manifest", type=Path, help="Classify deltas by canonical shot ranges")
    parser.add_argument("--transition-window", type=float, default=0.12)
    parser.add_argument("--peak-strip", type=Path, help="Write before/at/after frames for top peaks")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if ffmpeg is None or ffprobe is None:
        parser.error("ffmpeg and ffprobe must be available on PATH")
    if args.sample_width < 16 or args.sample_height < 16:
        parser.error("sample dimensions must be at least 16 pixels")
    try:
        roi = parse_roi(args.roi, args.sample_width, args.sample_height)
        shots = load_shots(args.manifest)
    except ValueError as error:
        parser.error(str(error))

    fps = probe_fps(args.video, ffprobe)
    frame_size = args.sample_width * args.sample_height
    command = [
        ffmpeg,
        "-v",
        "error",
        "-i",
        str(args.video),
        "-an",
        "-vf",
        f"scale={args.sample_width}:{args.sample_height},format=gray",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert process.stdout is not None
    previous: bytes | None = None
    deltas: list[float] = []
    frame_count = 0

    while True:
        frame = read_exact(process.stdout, frame_size)
        if not frame:
            break
        if len(frame) != frame_size:
            process.kill()
            raise RuntimeError("ffmpeg produced a partial raw frame")
        if previous is not None:
            if roi is None:
                current_values = frame
                previous_values = previous
                divisor = frame_size
            else:
                x, y, width, height = roi
                current_values = b"".join(
                    frame[row * args.sample_width + x : row * args.sample_width + x + width]
                    for row in range(y, y + height)
                )
                previous_values = b"".join(
                    previous[row * args.sample_width + x : row * args.sample_width + x + width]
                    for row in range(y, y + height)
                )
                divisor = width * height
            total = sum(abs(current - prior) for current, prior in zip(current_values, previous_values))
            deltas.append(total / divisor)
        previous = frame
        frame_count += 1

    stderr = process.stderr.read().decode("utf-8", errors="replace") if process.stderr else ""
    if process.wait() != 0:
        raise RuntimeError(f"ffmpeg failed: {stderr.strip()}")
    if frame_count < 2:
        raise ValueError("video must contain at least two frames")

    ranked = sorted(enumerate(deltas), key=lambda item: item[1], reverse=True)[: args.top]
    top_peaks = [
        {
            "frame": index + 1,
            "time": round((index + 1) / fps, 3),
            "delta": round(value, 3),
        }
        for index, value in ranked
    ]
    transitions = [shot["start"] for shot in shots[1:]]
    for peak in top_peaks:
        nearest = min(transitions, key=lambda value: abs(value - peak["time"])) if transitions else None
        peak["classification"] = (
            "near_declared_transition"
            if nearest is not None and abs(nearest - peak["time"]) <= args.transition_window
            else "within_shot"
        )
        peak["nearest_transition"] = nearest
    per_shot = []
    for shot in shots:
        values = [
            value
            for index, value in enumerate(deltas, start=1)
            if shot["start"] <= index / fps < shot["end"]
        ]
        per_shot.append({"shot_id": shot["shot_id"], **delta_stats(values)})
    report = {
        "video": str(args.video),
        "fps": round(fps, 6),
        "frames": frame_count,
        "pairs": len(deltas),
        "sample_size": [args.sample_width, args.sample_height],
        "roi": list(roi) if roi else None,
        "near_static_lt": args.near_static,
        "near_static_pairs": sum(value < args.near_static for value in deltas),
        "large_change_gt": args.large_change,
        "large_change_pairs": sum(value > args.large_change for value in deltas),
        "mean": round(sum(deltas) / len(deltas), 3),
        "p95": round(percentile(deltas, 95), 3),
        "peak": round(max(deltas), 3),
        "top_peaks": top_peaks,
        "declared_transitions": transitions,
        "per_shot": per_shot,
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    if args.peak_strip:
        build_peak_strip(args.video, top_peaks, args.peak_strip)
    if args.fail_peak is not None and report["peak"] > args.fail_peak:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
