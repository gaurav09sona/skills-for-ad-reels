"""Build traceable shot candidates and technical sample evidence."""

from __future__ import annotations

import hashlib
import json
import math
import os
import re
from pathlib import Path
from statistics import median
from typing import Any, Iterable

from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageStat

from media_utils import normalize_path, run_command


MIN_SHOT_DURATION = 0.5
MAX_SHOT_DURATION = 12.0
SCENE_THRESHOLD = 0.3
_SCENE_TIME = re.compile(r"pts_time:([0-9]+(?:\.[0-9]+)?)")


def build_ranges(
    boundaries: Iterable[float],
    duration: float,
    *,
    min_duration: float = MIN_SHOT_DURATION,
    max_duration: float = MAX_SHOT_DURATION,
) -> list[tuple[float, float]]:
    """Return continuous source ranges with short edges merged and long spans split."""
    if duration <= 0:
        raise ValueError("duration must be positive")
    clean = sorted(
        {
            0.0,
            float(duration),
            *(max(0.0, min(float(duration), float(value))) for value in boundaries),
        }
    )
    merged = [clean[0]]
    for boundary in clean[1:-1]:
        if boundary - merged[-1] >= min_duration:
            merged.append(boundary)
    if duration - merged[-1] < min_duration and len(merged) > 1:
        merged.pop()
    merged.append(float(duration))

    ranges: list[tuple[float, float]] = []
    for start, end in zip(merged, merged[1:]):
        pieces = max(1, math.ceil((end - start) / max_duration))
        for index in range(pieces):
            left = start + (end - start) * index / pieces
            right = start + (end - start) * (index + 1) / pieces
            ranges.append((round(left, 6), round(right, 6)))
    return ranges


def sample_times(start: float, end: float) -> list[float]:
    """Return three representative timestamps strictly inside a source range."""
    if end <= start:
        raise ValueError("end must be greater than start")
    duration = end - start
    fractions = (0.25, 0.5, 0.75) if duration < 1.5 else (0.1, 0.5, 0.9)
    return [round(start + duration * fraction, 6) for fraction in fractions]


def average_hash(image: Image.Image, size: int = 8) -> str:
    """Return an average perceptual hash."""
    grayscale = ImageOps.grayscale(image).resize((size, size))
    pixels = list(grayscale.getdata())
    average = sum(pixels) / len(pixels)
    bits = "".join("1" if pixel >= average else "0" for pixel in pixels)
    return f"{int(bits, 2):0{size * size // 4}x}"


def hamming_distance(left: str, right: str) -> int:
    """Return the bit distance between equal-width hexadecimal hashes."""
    return (int(left, 16) ^ int(right, 16)).bit_count()


def blur_score(image: Image.Image) -> float:
    """Estimate edge variance; lower values indicate a softer image."""
    edges = ImageOps.grayscale(image).filter(ImageFilter.FIND_EDGES)
    return round(float(ImageStat.Stat(edges).var[0]), 3)


def image_metrics(image: Image.Image) -> dict[str, Any]:
    """Measure deterministic technical properties of one RGB-compatible image."""
    prepared = ImageOps.exif_transpose(image).convert("RGB")
    gray = ImageOps.grayscale(prepared)
    pixels = list(gray.getdata())
    count = len(pixels)
    return {
        "blur_score": blur_score(prepared),
        "brightness": round(sum(pixels) / count, 3),
        "shadow_ratio": round(sum(value <= 16 for value in pixels) / count, 6),
        "highlight_ratio": round(sum(value >= 239 for value in pixels) / count, 6),
        "black_ratio": round(sum(value <= 8 for value in pixels) / count, 6),
        "average_hash": average_hash(prepared),
    }


def _manifest_fingerprint(manifest: dict[str, Any]) -> str:
    serialized = json.dumps(
        manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def detect_scene_boundaries(
    source: Path,
    *,
    duration: float,
    ffmpeg: str,
    threshold: float = SCENE_THRESHOLD,
) -> list[float]:
    """Detect every scene transition without a front-of-file candidate cap."""
    result = run_command(
        [
            ffmpeg,
            "-hide_banner",
            "-nostats",
            "-i",
            str(source),
            "-vf",
            f"select='gt(scene,{threshold})',showinfo",
            "-an",
            "-f",
            "null",
            os.devnull,
        ],
        check=False,
    )
    return sorted(
        {
            value
            for match in _SCENE_TIME.finditer(result.stderr)
            if 0.0 < (value := float(match.group(1))) < duration
        }
    )


def _extract_video_sample(
    source: Path,
    timestamp: float,
    destination: Path,
    *,
    ffmpeg: str,
) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    result = run_command(
        [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-ss",
            f"{timestamp:.6f}",
            "-i",
            str(source),
            "-frames:v",
            "1",
            "-vf",
            "scale='min(640,iw)':-2",
            str(destination),
        ],
        check=False,
    )
    if result.returncode or not destination.is_file():
        detail = result.stderr.strip().splitlines()
        raise RuntimeError(detail[-1] if detail else "frame decode failed")


def _extract_image_sample(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        prepared = ImageOps.exif_transpose(image).convert("RGB")
        prepared.thumbnail((640, 640))
        prepared.save(destination, quality=90)


def _sample_record(path: Path, timestamp: float | None) -> dict[str, Any]:
    with Image.open(path) as image:
        metrics = image_metrics(image)
    return {
        "timestamp": timestamp,
        "path": normalize_path(path),
        "metrics": metrics,
    }


def _time_region(midpoint: float, duration: float) -> str:
    ratio = midpoint / duration
    if ratio < 1 / 3:
        return "beginning"
    if ratio < 2 / 3:
        return "middle"
    return "end"


def _assign_quality(shots: list[dict[str, Any]]) -> None:
    by_asset: dict[str, list[dict[str, Any]]] = {}
    for shot in shots:
        by_asset.setdefault(shot["asset_id"], []).append(shot)

    for asset_shots in by_asset.values():
        viable = [shot for shot in asset_shots if shot["hard_reject_reason"] is None]
        blur_values = [
            sum(sample["metrics"]["blur_score"] for sample in shot["samples"])
            / len(shot["samples"])
            for shot in viable
        ]
        reference = median(blur_values) if blur_values else 0.0
        for shot in viable:
            metrics = [sample["metrics"] for sample in shot["samples"]]
            blur = sum(value["blur_score"] for value in metrics) / len(metrics)
            clipping = max(
                sum(value["shadow_ratio"] for value in metrics) / len(metrics),
                sum(value["highlight_ratio"] for value in metrics) / len(metrics),
            )
            relative = 1.0 if reference == 0 else blur / reference
            if relative >= 0.75 and clipping < 0.5:
                shot["quality_level"] = "good"
            elif relative >= 0.4 and clipping < 0.85:
                shot["quality_level"] = "usable"
            else:
                shot["quality_level"] = "poor"


def _is_duplicate(left: dict[str, Any], right: dict[str, Any]) -> bool:
    pairs = zip(left["samples"], right["samples"])
    matches = sum(
        hamming_distance(
            left_sample["metrics"]["average_hash"],
            right_sample["metrics"]["average_hash"],
        )
        <= 5
        for left_sample, right_sample in pairs
    )
    return matches >= 2


def group_duplicates(shots: list[dict[str, Any]]) -> None:
    """Mark near-identical candidates using at least two matching sample pairs."""
    group_index = 0
    for index, shot in enumerate(shots):
        if shot["hard_reject_reason"] or shot["duplicate_group"]:
            continue
        duplicates = [
            candidate
            for candidate in shots[index + 1 :]
            if not candidate["hard_reject_reason"]
            and not candidate["duplicate_group"]
            and len(candidate["samples"]) == len(shot["samples"])
            and _is_duplicate(shot, candidate)
        ]
        if not duplicates:
            continue
        group_index += 1
        group_id = f"duplicate-{group_index:03d}"
        shot["duplicate_group"] = group_id
        for duplicate in duplicates:
            duplicate["duplicate_group"] = group_id


def _contact_sheets(
    shots: list[dict[str, Any]], work_dir: Path
) -> list[dict[str, Any]]:
    pages = []
    page_dir = work_dir / "contact-sheets"
    page_dir.mkdir(parents=True, exist_ok=True)
    for page_index, start in enumerate(range(0, len(shots), 24), 1):
        page_shots = shots[start : start + 24]
        tile_width, tile_height, columns = 360, 150, 2
        rows = math.ceil(len(page_shots) / columns)
        sheet = Image.new("RGB", (tile_width * columns, tile_height * rows), "#111827")
        draw = ImageDraw.Draw(sheet)
        for position, shot in enumerate(page_shots):
            left = position % columns * tile_width
            top = position // columns * tile_height
            samples = shot["samples"]
            sample_width = tile_width // len(samples)
            for sample_index, sample in enumerate(samples):
                with Image.open(sample["path"]) as image:
                    thumbnail = ImageOps.exif_transpose(image).convert("RGB")
                    thumbnail.thumbnail((sample_width, 115))
                    x = left + sample_index * sample_width + (sample_width - thumbnail.width) // 2
                    sheet.paste(thumbnail, (x, top))
            source_range = (
                "static"
                if shot["kind"] == "image"
                else f"{shot['source_in']:.2f}-{shot['source_out']:.2f}s"
            )
            label = (
                f"{shot['asset_id']} / {shot['id']} / "
                f"{source_range} / {shot['quality_level']}"
            )
            draw.text((left + 4, top + 120), label, fill="white")
        path = page_dir / f"contact-sheet-{page_index:03d}.jpg"
        sheet.save(path, quality=88)
        pages.append(
            {
                "path": normalize_path(path),
                "shot_ids": [shot["id"] for shot in page_shots],
            }
        )
    return pages


def analyze_manifest(
    manifest: dict[str, Any],
    work_dir: Path,
    *,
    ffmpeg: str,
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    """Build complete, time-covered, traceable shot candidates for a manifest."""
    work_dir = Path(work_dir)
    shots: list[dict[str, Any]] = []
    for asset in manifest["assets"]:
        source = Path(asset["path"])
        if asset["kind"] == "video":
            duration = float(asset["duration"])
            boundaries = detect_scene_boundaries(
                source, duration=duration, ffmpeg=ffmpeg
            )
            ranges = build_ranges(boundaries, duration)
        else:
            duration = None
            ranges = [(None, None)]

        for shot_index, (source_in, source_out) in enumerate(ranges, 1):
            shot_id = f"{asset['id']}-shot-{shot_index:04d}"
            samples = []
            hard_reject_reason = None
            timestamps = (
                [None]
                if asset["kind"] == "image"
                else sample_times(float(source_in), float(source_out))
            )
            for sample_index, timestamp in enumerate(timestamps, 1):
                path = work_dir / "shots" / asset["id"] / f"{shot_id}-sample-{sample_index}.jpg"
                try:
                    if timestamp is None:
                        _extract_image_sample(source, path)
                    else:
                        _extract_video_sample(source, timestamp, path, ffmpeg=ffmpeg)
                    samples.append(_sample_record(path, timestamp))
                except (OSError, RuntimeError) as error:
                    hard_reject_reason = f"decode_failed: {error}"
                    break

            if samples and (
                sum(sample["metrics"]["black_ratio"] for sample in samples)
                / len(samples)
                > 0.95
            ):
                hard_reject_reason = "mostly_black"
            shot_duration = (
                None
                if asset["kind"] == "image"
                else round(float(source_out) - float(source_in), 6)
            )
            shots.append(
                {
                    "id": shot_id,
                    "asset_id": asset["id"],
                    "kind": asset["kind"],
                    "source_in": source_in,
                    "source_out": source_out,
                    "duration": shot_duration,
                    "time_region": (
                        "static"
                        if asset["kind"] == "image"
                        else _time_region(
                            (float(source_in) + float(source_out)) / 2,
                            float(duration),
                        )
                    ),
                    "samples": samples,
                    "quality_level": "rejected" if hard_reject_reason else "usable",
                    "duplicate_group": None,
                    "hard_reject_reason": hard_reject_reason,
                }
            )

    _assign_quality(shots)
    group_duplicates(shots)
    return {
        "schema_version": 3,
        "source_manifest": {
            "path": "" if manifest_path is None else normalize_path(manifest_path),
            "fingerprint": {"content_sha256": _manifest_fingerprint(manifest)},
        },
        "generated_parameters": {
            "scene_threshold": SCENE_THRESHOLD,
            "min_shot_duration": MIN_SHOT_DURATION,
            "max_shot_duration": MAX_SHOT_DURATION,
        },
        "shots": shots,
        "contact_sheets": _contact_sheets(shots, work_dir),
    }
