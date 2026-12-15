#!/usr/bin/env python3
"""Validate a declarative podcast episode plan before rendering."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


SOURCE_TOKEN_RE = re.compile(r"(DSC_\d+|recording[_-]?\d+|track[_-]?\d+)", re.I)


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or f"ffprobe failed for {path}")
    return float(result.stdout.strip())


def resolve_source(plan_path: Path, source: str) -> Path:
    path = Path(source).expanduser()
    if not path.is_absolute():
        path = plan_path.parent / path
    return path.resolve()


def source_identity(value: str) -> str:
    name = Path(value).name.lower()
    match = SOURCE_TOKEN_RE.search(name)
    if match:
        return match.group(1).lower().replace("-", "_")
    for suffix in (".denoised_wet80", ".denoised_wet60", ".mono_hp75", ".segments"):
        name = name.replace(suffix, "")
    return Path(name).stem


def overlaps(left_start: float, left_end: float, right_start: float, right_end: float) -> float:
    return min(left_end, right_end) - max(left_start, right_start)


def clip_duration(item: dict[str, Any], media_duration: float) -> float:
    source_in = float(item.get("source_in", 0))
    source_out = item.get("source_out")
    end = media_duration if source_out is None else float(source_out)
    return end - source_in


def parse_target_minutes(value: Any) -> tuple[float | None, float | None]:
    if value is None:
        return None, None
    if isinstance(value, (int, float)):
        seconds = float(value) * 60
        return seconds, seconds
    match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*", str(value))
    if match:
        return float(match.group(1)) * 60, float(match.group(2)) * 60
    return None, None


def target_range(episode: dict[str, Any]) -> tuple[float | None, float | None]:
    if "target_duration_seconds" in episode:
        value = float(episode["target_duration_seconds"])
        return value, value
    minimum = episode.get("target_duration_min_seconds")
    maximum = episode.get("target_duration_max_seconds")
    if minimum is not None or maximum is not None:
        return (
            float(minimum) if minimum is not None else None,
            float(maximum) if maximum is not None else None,
        )
    direct = parse_target_minutes(episode.get("target_duration_minutes"))
    if direct != (None, None):
        return direct
    editorial = episode.get("editorial_processing") or {}
    return parse_target_minutes(editorial.get("target_duration_minutes"))


def load_exclusions(plan: dict[str, Any], selection_path: Path | None) -> list[dict[str, Any]]:
    exclusions = list(plan.get("excluded_ranges") or [])
    if selection_path:
        payload = json.loads(selection_path.read_text(encoding="utf-8"))
        exclusions.extend(payload.get("excluded") or [])
    return exclusions


def validate(
    plan_path: Path,
    selection_path: Path | None = None,
    min_duration: float | None = None,
    max_duration: float | None = None,
) -> dict[str, Any]:
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []
    timeline = plan.get("timeline")
    if not isinstance(timeline, list) or not timeline:
        return {"passed": False, "errors": ["timeline must be a non-empty list"], "warnings": []}

    ids: set[str] = set()
    durations: dict[Path, float] = {}
    normalized: list[dict[str, Any]] = []

    for index, item in enumerate(timeline):
        label = str(item.get("id") or f"timeline[{index}]")
        if "id" not in item:
            errors.append(f"{label}: missing id")
        elif label in ids:
            errors.append(f"{label}: duplicate id")
        ids.add(label)

        kind = item.get("kind", "dialogue")
        if kind not in {"dialogue", "music"}:
            errors.append(f"{label}: unsupported kind {kind!r}")
        for field in ("source", "timeline_start"):
            if field not in item:
                errors.append(f"{label}: missing {field}")
        if "source" not in item:
            continue

        try:
            source = resolve_source(plan_path, str(item["source"]))
            timeline_start = float(item.get("timeline_start", 0))
            source_in = float(item.get("source_in", 0))
        except (TypeError, ValueError) as exc:
            errors.append(f"{label}: invalid numeric field: {exc}")
            continue

        if timeline_start < 0:
            errors.append(f"{label}: negative timeline_start")
        if source_in < 0:
            errors.append(f"{label}: negative source_in")
        if not source.is_file():
            errors.append(f"{label}: missing source {source}")
            continue

        try:
            if source not in durations:
                durations[source] = probe_duration(source)
            media_duration = durations[source]
            duration = clip_duration(item, media_duration)
        except (RuntimeError, TypeError, ValueError) as exc:
            errors.append(f"{label}: cannot inspect source: {exc}")
            continue

        source_out = source_in + duration
        if duration <= 0:
            errors.append(f"{label}: source_out must be greater than source_in")
        if source_out > media_duration + 0.1:
            errors.append(
                f"{label}: source_out {source_out:.3f}s exceeds media duration {media_duration:.3f}s"
            )
        for fade_field in ("fade_in", "fade_out"):
            fade = float(item.get(fade_field, 0))
            if fade < 0:
                errors.append(f"{label}: {fade_field} must not be negative")
            elif duration > 0 and fade > duration / 2:
                warnings.append(f"{label}: {fade_field} is longer than half the clip")

        normalized.append(
            {
                **item,
                "_label": label,
                "_source": source,
                "_identity": source_identity(str(item["source"])),
                "_source_in": source_in,
                "_source_out": source_out,
                "_start": timeline_start,
                "_end": timeline_start + max(0, duration),
                "_kind": kind,
                "_track": item.get("track", kind),
            }
        )

    dialogue = sorted(
        (item for item in normalized if item["_kind"] == "dialogue"),
        key=lambda item: (item["_track"], item["_start"]),
    )
    for index, left in enumerate(dialogue):
        for right in dialogue[index + 1 :]:
            if right["_track"] != left["_track"]:
                continue
            if right["_start"] >= left["_end"]:
                break
            overlap = overlaps(left["_start"], left["_end"], right["_start"], right["_end"])
            allowed = (
                left.get("allow_overlap")
                or right.get("allow_overlap")
                or (
                    left.get("overlap_group")
                    and left.get("overlap_group") == right.get("overlap_group")
                )
            )
            if overlap > 0.01 and not allowed:
                errors.append(
                    f"accidental dialogue overlap: {left['_label']} and {right['_label']} "
                    f"overlap by {overlap:.3f}s on track {left['_track']}"
                )

    exclusions = load_exclusions(plan, selection_path)
    for exclusion in exclusions:
        try:
            identity = source_identity(str(exclusion["source"]))
            excluded_in = float(exclusion["source_in"])
            excluded_out = float(exclusion["source_out"])
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f"malformed exclusion {exclusion!r}: {exc}")
            continue
        if excluded_out <= excluded_in:
            errors.append(f"malformed exclusion range: {exclusion!r}")
            continue
        for item in dialogue:
            if item["_identity"] != identity:
                continue
            overlap = overlaps(
                item["_source_in"],
                item["_source_out"],
                excluded_in,
                excluded_out,
            )
            if overlap > 0:
                errors.append(
                    f"{item['_label']} overlaps excluded range "
                    f"{identity} {excluded_in:.3f}-{excluded_out:.3f}s"
                )

    total_duration = max((item["_end"] for item in normalized), default=0)
    episode = plan.get("episode") or {}
    target_min, target_max = target_range(episode)
    if min_duration is not None:
        target_min = min_duration
    if max_duration is not None:
        target_max = max_duration
    if target_min is not None and total_duration < target_min:
        errors.append(
            f"timeline duration {total_duration:.3f}s is below target minimum {target_min:.3f}s"
        )
    if target_max is not None and total_duration > target_max:
        errors.append(
            f"timeline duration {total_duration:.3f}s exceeds target maximum {target_max:.3f}s"
        )

    chapters = plan.get("chapters") or []
    if not chapters:
        warnings.append("plan has no chapters")
    for index, chapter in enumerate(chapters):
        title = chapter.get("title") or f"chapter[{index}]"
        start = chapter.get("start_time", chapter.get("timeline_start", chapter.get("start")))
        if start is None:
            errors.append(f"{title}: chapter has no start time")
            continue
        try:
            start_value = float(start)
        except (TypeError, ValueError):
            errors.append(f"{title}: invalid chapter start {start!r}")
            continue
        if start_value < 0 or start_value > total_duration + 0.1:
            errors.append(f"{title}: chapter start is outside the timeline")
        clip_id = chapter.get("clip_id")
        if clip_id and clip_id not in ids:
            warnings.append(f"{title}: clip_id {clip_id!r} does not match a timeline id")

    return {
        "passed": not errors,
        "errors": errors,
        "warnings": warnings,
        "timeline_items": len(timeline),
        "dialogue_items": len(dialogue),
        "music_items": sum(item["_kind"] == "music" for item in normalized),
        "source_files_checked": len(durations),
        "excluded_ranges_checked": len(exclusions),
        "chapters_checked": len(chapters),
        "timeline_duration_seconds": round(total_duration, 3),
        "target_min_seconds": target_min,
        "target_max_seconds": target_max,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--min-duration", type=float, help="Minimum timeline duration in seconds")
    parser.add_argument("--max-duration", type=float, help="Maximum timeline duration in seconds")
    parser.add_argument("--json-output", type=Path)
    args = parser.parse_args()

    report = validate(
        args.plan.resolve(),
        args.selection.resolve() if args.selection else None,
        args.min_duration,
        args.max_duration,
    )
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.json_output:
        args.json_output.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())

