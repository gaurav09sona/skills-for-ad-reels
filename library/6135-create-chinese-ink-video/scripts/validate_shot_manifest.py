#!/usr/bin/env python3
"""Validate shot-manifest structure, timing continuity, assets, and policies."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any


REQUIRED = (
    "shot_id",
    "start",
    "end",
    "primary_entity",
    "narrative_role",
    "appearance_index",
    "repeat_allowed",
    "repeat_reason",
    "transition_in",
    "transition_out",
    "deletion_duration_policy",
)
DELETION_POLICIES = {"compact", "redistribute", "replace"}


def load(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return {}, data
    if not isinstance(data, dict) or not isinstance(data.get("shots"), list):
        raise ValueError("manifest must be an array or an object containing shots")
    return data, data["shots"]


def normalize(shot: dict[str, Any], compat: bool) -> dict[str, Any]:
    if not compat:
        return shot
    result = dict(shot)
    if "shot_id" not in result and "id" in result:
        result["shot_id"] = result["id"]
    if ("start" not in result or "end" not in result) and isinstance(
        result.get("time_range_s"), list
    ) and len(result["time_range_s"]) == 2:
        result["start"], result["end"] = result["time_range_s"]
    if "narrative_role" not in result and "narrative_function" in result:
        result["narrative_role"] = result["narrative_function"]
    return result


def asset_paths(shot: dict[str, Any]) -> list[str]:
    values: list[str] = []
    for key in ("asset", "assets"):
        value = shot.get(key)
        if isinstance(value, str) and value.strip():
            values.append(value.strip())
        elif isinstance(value, list):
            values.extend(str(item).strip() for item in value if str(item).strip())
    return values


def validate(
    manifest_path: Path,
    *,
    project_root: Path,
    compat: bool,
    allow_gaps: bool,
    tolerance: float,
    total_duration: float | None,
) -> dict[str, Any]:
    envelope, raw_shots = load(manifest_path)
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    shots: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for position, raw in enumerate(raw_shots, start=1):
        if not isinstance(raw, dict):
            errors.append({"position": position, "code": "shot_not_object"})
            continue
        shot = normalize(raw, compat)
        shots.append(shot)
        shot_id = str(shot.get("shot_id") or f"position-{position}")
        missing = [field for field in REQUIRED if field not in shot]
        if missing:
            errors.append({"shot_id": shot_id, "code": "missing_fields", "fields": missing})
        if shot_id in seen_ids:
            errors.append({"shot_id": shot_id, "code": "duplicate_shot_id"})
        seen_ids.add(shot_id)
        if shot.get("deletion_duration_policy") not in DELETION_POLICIES:
            errors.append(
                {
                    "shot_id": shot_id,
                    "code": "invalid_deletion_duration_policy",
                    "actual": shot.get("deletion_duration_policy"),
                }
            )
        if not isinstance(shot.get("appearance_index"), int) or shot.get("appearance_index", 0) < 1:
            errors.append({"shot_id": shot_id, "code": "invalid_appearance_index"})
        if shot.get("repeat_allowed") and not str(shot.get("repeat_reason") or "").strip():
            errors.append({"shot_id": shot_id, "code": "repeat_reason_required"})
        if position > 1 and not str(shot.get("transition_in") or "").strip():
            warnings.append({"shot_id": shot_id, "code": "missing_transition_in"})
        if position < len(raw_shots) and not str(shot.get("transition_out") or "").strip():
            warnings.append({"shot_id": shot_id, "code": "missing_transition_out"})
        for value in asset_paths(shot):
            candidate = Path(value)
            resolved = candidate if candidate.is_absolute() else project_root / candidate
            if not resolved.exists():
                errors.append(
                    {"shot_id": shot_id, "code": "missing_asset", "asset": value}
                )

    previous_end = 0.0
    for position, shot in enumerate(shots, start=1):
        shot_id = str(shot.get("shot_id") or f"position-{position}")
        try:
            start = float(shot["start"])
            end = float(shot["end"])
        except (KeyError, TypeError, ValueError):
            errors.append({"shot_id": shot_id, "code": "invalid_time_range"})
            continue
        if start < 0 or end <= start:
            errors.append(
                {"shot_id": shot_id, "code": "invalid_time_range", "start": start, "end": end}
            )
            continue
        if position == 1 and abs(start) > tolerance:
            errors.append({"shot_id": shot_id, "code": "timeline_must_start_at_zero", "start": start})
        if position > 1:
            delta = start - previous_end
            if delta < -tolerance:
                errors.append(
                    {"shot_id": shot_id, "code": "timeline_overlap", "seconds": round(-delta, 6)}
                )
            elif delta > tolerance:
                finding = {"shot_id": shot_id, "code": "timeline_gap", "seconds": round(delta, 6)}
                (warnings if allow_gaps else errors).append(finding)
        previous_end = end

    declared_duration = total_duration
    if declared_duration is None and envelope.get("duration_s") is not None:
        declared_duration = float(envelope["duration_s"])
    if declared_duration is not None and shots and abs(previous_end - declared_duration) > tolerance:
        errors.append(
            {
                "code": "duration_mismatch",
                "timeline_end": round(previous_end, 6),
                "declared": round(declared_duration, 6),
            }
        )

    if compat:
        aliases = sorted(
            {
                alias
                for raw in raw_shots
                if isinstance(raw, dict)
                for alias in ("id", "time_range_s", "narrative_function")
                if alias in raw
            }
        )
        if aliases:
            warnings.append({"code": "compatibility_aliases_used", "fields": aliases})
    return {
        "ok": not errors,
        "manifest": str(manifest_path.resolve()),
        "shot_count": len(shots),
        "timeline_end": round(previous_end, 6),
        "declared_duration": declared_duration,
        "errors": errors,
        "warnings": warnings,
    }


def self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="ink-shot-manifest-", ignore_cleanup_errors=True) as temp:
        root = Path(temp)
        asset = root / "frame.png"
        asset.write_bytes(b"test")
        manifest = root / "shot-manifest.json"
        data = {
            "duration_s": 2.0,
            "shots": [
                {
                    "shot_id": "S01",
                    "start": 0.0,
                    "end": 1.0,
                    "primary_entity": "paper",
                    "narrative_role": "setup",
                    "appearance_index": 1,
                    "repeat_allowed": False,
                    "repeat_reason": None,
                    "transition_in": "paper-reset",
                    "transition_out": "ink-carry",
                    "deletion_duration_policy": "compact",
                    "assets": ["frame.png"],
                },
                {
                    "shot_id": "S02",
                    "start": 1.0,
                    "end": 2.0,
                    "primary_entity": "ink",
                    "narrative_role": "formation",
                    "appearance_index": 1,
                    "repeat_allowed": False,
                    "repeat_reason": None,
                    "transition_in": "ink-carry",
                    "transition_out": "stable-final-frame",
                    "deletion_duration_policy": "compact",
                    "assets": ["frame.png"],
                },
            ],
        }
        manifest.write_text(json.dumps(data), encoding="utf-8")
        report = validate(
            manifest,
            project_root=root,
            compat=False,
            allow_gaps=False,
            tolerance=1e-6,
            total_duration=None,
        )
        if not report["ok"]:
            raise RuntimeError(json.dumps(report, ensure_ascii=False))
    print("OK: validate_shot_manifest self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", nargs="?", type=Path)
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--compat", action="store_true")
    parser.add_argument("--allow-gaps", action="store_true")
    parser.add_argument("--tolerance", type=float, default=1e-4)
    parser.add_argument("--total-duration", type=float)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.manifest is None:
        parser.error("manifest is required unless --self-test is used")
    project_root = args.project_root or args.manifest.parent
    report = validate(
        args.manifest,
        project_root=project_root.resolve(),
        compat=args.compat,
        allow_gaps=args.allow_gaps,
        tolerance=args.tolerance,
        total_duration=args.total_duration,
    )
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
