"""Validate an edit timeline against its schema, manifest, and source files."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Optional

from jsonschema import Draft202012Validator

from media_utils import file_fingerprint, fingerprint_matches, read_json


DEFAULT_SCHEMA = Path(__file__).resolve().parent.parent / "references" / "timeline.schema.json"


def _schema_errors(timeline: dict[str, Any], schema_path: Path) -> list[str]:
    validator = Draft202012Validator(read_json(schema_path))
    errors = []
    for error in sorted(validator.iter_errors(timeline), key=lambda item: list(item.path)):
        location = ".".join(str(part) for part in error.path) or "root"
        errors.append(f"schema {location}: {error.message}")
    return errors


def validate_timeline(
    timeline: dict[str, Any],
    manifest: dict[str, Any],
    *,
    schema_path: Path = DEFAULT_SCHEMA,
    verify_files: bool = True,
    shots: Optional[dict[str, Any]] = None,
    selection: Optional[dict[str, Any]] = None,
) -> list[str]:
    """Return all actionable validation errors without mutating the inputs."""
    errors = _schema_errors(timeline, schema_path)
    if errors:
        return errors
    if (shots is None) != (selection is None):
        return ["shots and selection must be supplied together"]

    assets = {asset["id"]: asset for asset in manifest.get("assets", [])}
    shot_by_id = (
        {} if shots is None else {shot["id"]: shot for shot in shots.get("shots", [])}
    )
    decision_by_id = (
        {}
        if selection is None
        else {item["shot_id"]: item for item in selection.get("decisions", [])}
    )
    segments = timeline["segments"]
    seen_ids: set[str] = set()

    first_transition = segments[0]["transition"]
    if first_transition != {"type": "cut", "duration": 0.0}:
        errors.append("first segment transition must be cut with duration 0")

    for index, segment in enumerate(segments):
        label = f"segment {segment['id']}"
        if segment["id"] in seen_ids:
            errors.append(f"{label}: duplicate segment id")
        seen_ids.add(segment["id"])

        asset = assets.get(segment["asset_id"])
        if asset is None:
            errors.append(f"{label}: asset_id is not present in manifest")
            continue

        if shots is not None:
            shot_id = segment.get("shot_id")
            shot = shot_by_id.get(shot_id)
            decision = decision_by_id.get(shot_id)
            if not shot_id:
                errors.append(f"{label}: shot_id is required with selection artifacts")
            elif shot is None:
                errors.append(f"{label}: shot_id is not present in shots")
            elif decision is None or decision.get("status") != "selected":
                errors.append(f"{label}: segment must reference a selected shot")
            else:
                if shot["asset_id"] != segment["asset_id"]:
                    errors.append(f"{label}: selected shot belongs to a different asset")
                if shot["kind"] != asset["kind"]:
                    errors.append(f"{label}: selected shot kind does not match asset")
                if asset["kind"] == "video":
                    source_in = segment["source_in"]
                    source_out = segment["source_out"]
                    recommended = decision["recommended_range"]
                    if (
                        source_in is not None
                        and source_out is not None
                        and (
                            source_in < shot["source_in"] - 0.001
                            or source_out > shot["source_out"] + 0.001
                        )
                    ):
                        errors.append(f"{label}: source range is outside selected shot")
                    if (
                        source_in is not None
                        and source_out is not None
                        and (
                            source_in < recommended["source_in"] - 0.001
                            or source_out > recommended["source_out"] + 0.001
                        )
                    ):
                        errors.append(f"{label}: source range is outside recommended range")

        source_path = Path(asset["path"])
        if verify_files:
            try:
                current = file_fingerprint(source_path)
            except OSError as error:
                errors.append(f"{label}: source file is unavailable: {error}")
            else:
                if not fingerprint_matches(asset["fingerprint"], current):
                    errors.append(f"{label}: source fingerprint changed; inspect assets again")

        if asset["kind"] == "image":
            if segment["source_in"] is not None or segment["source_out"] is not None:
                errors.append(f"{label}: image source_in and source_out must be null")
        else:
            source_in = segment["source_in"]
            source_out = segment["source_out"]
            if source_in is None or source_out is None or source_out <= source_in:
                errors.append(f"{label}: video source_out must be greater than source_in")
            else:
                asset_duration = asset.get("duration")
                if asset_duration is not None and source_out > asset_duration + 0.05:
                    errors.append(f"{label}: source_out exceeds asset duration")
                expected = (source_out - source_in) / segment["speed"]
                if abs(expected - segment["duration"]) > 0.05:
                    errors.append(
                        f"{label}: duration must equal source span divided by speed"
                    )

        transition = segment["transition"]
        if transition["type"] == "cut" and transition["duration"] != 0:
            errors.append(f"{label}: cut transition duration must be 0")
        if transition["type"] == "crossfade":
            duration = transition["duration"]
            if duration <= 0:
                errors.append(f"{label}: crossfade duration must be greater than 0")
            previous_duration = segments[index - 1]["duration"] if index else 0
            if index and duration >= min(previous_duration, segment["duration"]):
                errors.append(f"{label}: crossfade must be shorter than adjacent segments")

        audio = segment["audio"]
        if audio["mode"] == "keep" and not asset.get("audio_streams"):
            errors.append(f"{label}: cannot keep audio because the asset has no audio stream")
        audio_in = audio.get("source_in")
        audio_out = audio.get("source_out")
        if (audio_in is None) != (audio_out is None):
            errors.append(f"{label}: audio source_in and source_out must be supplied together")
        if audio_in is not None and audio_out <= audio_in:
            errors.append(f"{label}: audio source_out must be greater than source_in")

    subtitle = timeline["subtitle"]
    if subtitle["mode"] == "burn":
        subtitle_path = subtitle.get("path")
        if not subtitle_path:
            errors.append("subtitle.path is required when subtitle mode is burn")
        elif not Path(subtitle_path).is_file():
            errors.append(f"subtitle file does not exist: {subtitle_path}")

    return errors


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--shots", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--no-verify-files", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    if (args.shots is None) != (args.selection is None):
        print("--shots and --selection must be supplied together", file=sys.stderr)
        return 2
    errors = validate_timeline(
        read_json(args.timeline),
        read_json(args.manifest),
        schema_path=args.schema,
        verify_files=not args.no_verify_files,
        shots=None if args.shots is None else read_json(args.shots),
        selection=None if args.selection is None else read_json(args.selection),
    )
    if errors:
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 2
    print("Timeline is valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
