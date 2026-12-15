"""Validate AI-authored semantic shot selection and print a coverage summary."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Optional

import jsonschema

from media_utils import read_json


DEFAULT_SCHEMA = Path(__file__).resolve().parents[1] / "references" / "selection.schema.json"


def shots_fingerprint(shots: dict[str, Any]) -> str:
    """Return the canonical SHA-256 binding a selection to one shots artifact."""
    serialized = json.dumps(
        shots, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(serialized).hexdigest()


def _schema_errors(selection: dict[str, Any]) -> list[str]:
    schema = read_json(DEFAULT_SCHEMA)
    validator = jsonschema.Draft202012Validator(schema)
    errors = []
    for error in sorted(validator.iter_errors(selection), key=lambda item: list(item.path)):
        location = ".".join(str(part) for part in error.path) or "$"
        errors.append(f"selection schema {location}: {error.message}")
    return errors


def validate_selection(
    shots: dict[str, Any],
    selection: dict[str, Any],
    verify_files: bool = True,
) -> list[str]:
    """Return every selection contract violation without mutating either document."""
    errors = _schema_errors(selection)
    if errors:
        return errors

    if selection["shots_fingerprint"] != shots_fingerprint(shots):
        errors.append("shots fingerprint does not match the current shots artifact")

    shot_by_id = {shot["id"]: shot for shot in shots.get("shots", [])}
    decision_counts = Counter(item["shot_id"] for item in selection["decisions"])
    decision_by_id = {item["shot_id"]: item for item in selection["decisions"]}
    group_counts = Counter(item["id"] for item in selection["coverage_groups"])
    group_by_id = {item["id"]: item for item in selection["coverage_groups"]}

    for shot_id, count in decision_counts.items():
        if count > 1:
            errors.append(f"duplicate decision for shot: {shot_id}")
    for group_id, count in group_counts.items():
        if count > 1:
            errors.append(f"duplicate coverage group id: {group_id}")

    for shot in shot_by_id.values():
        decision = decision_by_id.get(shot["id"])
        if shot["hard_reject_reason"] is None and decision is None:
            errors.append(f"unreviewed shot: {shot['id']}")
        if shot["hard_reject_reason"] is not None and decision is not None:
            errors.append(f"hard-rejected shot must not be selected: {shot['id']}")

    selected_by_duplicate: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for decision in selection["decisions"]:
        shot_id = decision["shot_id"]
        shot = shot_by_id.get(shot_id)
        if shot is None:
            errors.append(f"decision references unknown shot: {shot_id}")
            continue
        if decision["technical_quality"] != shot["quality_level"]:
            errors.append(f"technical quality does not match shot: {shot_id}")

        recommended = decision["recommended_range"]
        source_in = recommended["source_in"]
        source_out = recommended["source_out"]
        if shot["kind"] == "image":
            if source_in is not None or source_out is not None:
                errors.append(f"image range must be null: {shot_id}")
        elif (
            source_in is None
            or source_out is None
            or source_in >= source_out
            or source_in < shot["source_in"]
            or source_out > shot["source_out"]
        ):
            errors.append(f"recommended range is outside shot range: {shot_id}")

        for group_id in decision["coverage_group_ids"]:
            group = group_by_id.get(group_id)
            if group is None:
                errors.append(f"decision references unknown coverage group: {group_id}")
            elif shot_id not in group["candidate_shot_ids"]:
                errors.append(f"shot is not a candidate of coverage group: {shot_id} / {group_id}")

        if decision["status"] == "selected":
            if not decision["coverage_group_ids"]:
                errors.append(f"selected shot has no coverage group: {shot_id}")
            for group_id in decision["coverage_group_ids"]:
                group = group_by_id.get(group_id)
                if group and shot_id not in group["selected_shot_ids"]:
                    errors.append(f"selected shot is absent from coverage group: {shot_id} / {group_id}")
            if shot["duplicate_group"]:
                selected_by_duplicate[shot["duplicate_group"]].append(decision)

    for group in selection["coverage_groups"]:
        for shot_id in group["candidate_shot_ids"]:
            if shot_id not in shot_by_id:
                errors.append(f"coverage group references unknown candidate: {shot_id}")
        for shot_id in group["selected_shot_ids"]:
            decision = decision_by_id.get(shot_id)
            if shot_id not in group["candidate_shot_ids"]:
                errors.append(f"coverage selected shot is not a candidate: {shot_id}")
            if decision is None or decision["status"] != "selected":
                errors.append(f"coverage group references non-selected shot: {shot_id}")
        if group["status"] == "covered" and not group["selected_shot_ids"]:
            errors.append(f"covered group has no selected shot: {group['id']}")
        if group["importance"] == "major" and (
            group["status"] != "covered" or not group["selected_shot_ids"]
        ):
            errors.append(f"major coverage group is uncovered: {group['id']}")

    for duplicate_group, decisions in selected_by_duplicate.items():
        if len(decisions) < 2:
            continue
        tag_sets = {frozenset(item["content_tags"]) for item in decisions}
        if len(tag_sets) != len(decisions):
            errors.append(
                f"duplicate group selected more than once without distinct content: {duplicate_group}"
            )

    if verify_files:
        for shot in shots.get("shots", []):
            for sample in shot.get("samples", []):
                if not Path(sample["path"]).is_file():
                    errors.append(f"shot sample file is missing: {sample['path']}")
        for page in shots.get("contact_sheets", []):
            if not Path(page["path"]).is_file():
                errors.append(f"contact sheet file is missing: {page['path']}")
    return errors


def build_coverage_summary(
    shots: dict[str, Any], selection: dict[str, Any]
) -> dict[str, Any]:
    """Build concise facts for the user-facing material coverage summary."""
    shot_by_id = {shot["id"]: shot for shot in shots.get("shots", [])}
    decisions = selection.get("decisions", [])
    selected = [item for item in decisions if item["status"] == "selected"]
    duplicate_rejections = sum(
        item["status"] == "rejected"
        and bool(shot_by_id.get(item["shot_id"], {}).get("duplicate_group"))
        for item in decisions
    )
    return {
        "analyzed_assets": len({shot["asset_id"] for shot in shots.get("shots", [])}),
        "analyzed_shots": len(shots.get("shots", [])),
        "selected_shots": len(selected),
        "hard_rejected_shots": sum(
            shot["hard_reject_reason"] is not None for shot in shots.get("shots", [])
        ),
        "duplicate_rejected_shots": duplicate_rejections,
        "selected_poor_shots": sum(
            shot_by_id[item["shot_id"]]["quality_level"] == "poor"
            for item in selected
        ),
        "unknown_shots": sum(item["status"] == "unknown" for item in decisions),
        "major_groups": [
            {"label": group["label"], "status": group["status"]}
            for group in selection.get("coverage_groups", [])
            if group["importance"] == "major"
        ],
    }


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shots", type=Path, required=True)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--fingerprint-only", action="store_true")
    parser.add_argument("--no-verify-files", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    shots = read_json(args.shots)
    if args.fingerprint_only:
        print(shots_fingerprint(shots))
        return 0
    if args.selection is None:
        print("--selection is required unless --fingerprint-only is used", file=sys.stderr)
        return 2
    selection = read_json(args.selection)
    errors = validate_selection(
        shots, selection, verify_files=not args.no_verify_files
    )
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(json.dumps(build_coverage_summary(shots, selection), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
