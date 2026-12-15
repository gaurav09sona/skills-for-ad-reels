#!/usr/bin/env python3
"""Validate an AI Video Director Workflow JSON manifest."""

from __future__ import annotations

import json
import sys
from pathlib import Path

GATES = [f"G{i}" for i in range(10)]
STATUSES = {"not_started", "in_progress", "conditional", "pass", "fail"}
PROJECT_REQUIRED = {
    "title",
    "premise",
    "audience_promise",
    "target_duration_sec",
    "aspect_ratio",
    "ending",
}


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Manifest root must be a JSON object."]

    project = data.get("project")
    if not isinstance(project, dict):
        errors.append("Missing object: project")
    else:
        for key in sorted(PROJECT_REQUIRED):
            if key not in project or project[key] in ("", None):
                errors.append(f"Missing project.{key}")

    invariants = data.get("invariants")
    if not isinstance(invariants, list) or not invariants:
        errors.append("invariants must be a non-empty array")

    gates = data.get("gates")
    if not isinstance(gates, dict):
        errors.append("Missing object: gates")
        return errors

    seen_unpassed = False
    for gate in GATES:
        item = gates.get(gate)
        if not isinstance(item, dict):
            errors.append(f"Missing gate object: {gate}")
            seen_unpassed = True
            continue

        status = item.get("status")
        if status not in STATUSES:
            errors.append(f"{gate}.status must be one of {sorted(STATUSES)}")
            seen_unpassed = True
            continue

        artifacts = item.get("artifacts")
        blockers = item.get("blockers")
        if not isinstance(artifacts, list):
            errors.append(f"{gate}.artifacts must be an array")
        if not isinstance(blockers, list):
            errors.append(f"{gate}.blockers must be an array")

        if status == "pass":
            if seen_unpassed:
                errors.append(f"{gate} is pass while an upstream gate is not pass")
            if not artifacts:
                errors.append(f"{gate} is pass but has no artifacts")
            if blockers:
                errors.append(f"{gate} is pass but still has blockers")
        else:
            seen_unpassed = True

    shots = data.get("shots", [])
    if not isinstance(shots, list):
        errors.append("shots must be an array")
    elif gates.get("G6", {}).get("status") == "pass":
        if not shots:
            errors.append("G6 is pass but shots is empty")
        for index, shot in enumerate(shots):
            if not isinstance(shot, dict):
                errors.append(f"shots[{index}] must be an object")
                continue
            for key in ("id", "primary_version", "status"):
                if not shot.get(key):
                    errors.append(f"shots[{index}] missing {key}")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: validate_manifest.py PROJECT_MANIFEST.json", file=sys.stderr)
        return 2
    path = Path(sys.argv[1])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    errors = validate(data)
    if errors:
        print("FAIL")
        for error in errors:
            print(f"- {error}")
        return 1
    print("PASS: manifest structure and gate order are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
