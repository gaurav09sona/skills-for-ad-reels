#!/usr/bin/env python3
"""Create, validate, and update gate-scoped approval logs atomically."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


GATES = ("gate0", "gate1", "gate2", "gate2.5", "gate2.75", "gate3", "gate4", "gate4.5", "gate5")
STATUSES = ("planning", "awaiting_user_review", "approved", "invalidated", "complete", "blocked")
ACTIONS = ("init", "present", "approve", "invalidate", "complete", "block", "note")
ACTION_STATUS = {
    "present": "awaiting_user_review",
    "approve": "approved",
    "invalidate": "invalidated",
    "complete": "complete",
    "block": "blocked",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256(path: Path | None) -> str | None:
    if path is None:
        return None
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact_value(log_path: Path, artifact: Path | None) -> tuple[str | None, str | None]:
    if artifact is None:
        return None, None
    resolved = artifact.resolve()
    try:
        display = str(resolved.relative_to(log_path.parent.resolve())).replace("\\", "/")
    except ValueError:
        display = str(resolved)
    if not resolved.exists() or not resolved.is_file():
        raise FileNotFoundError(f"artifact does not exist: {resolved}")
    return display, sha256(resolved)


def validate_data(data: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["approval log must be a JSON object"]
    allowed = {"schema_version", "project", "current_gate", "status", "artifact", "artifact_sha256", "history"}
    extra = sorted(set(data) - allowed)
    if extra:
        errors.append(f"unexpected top-level keys: {', '.join(extra)}")
    if data.get("schema_version") != "1.0":
        errors.append("schema_version must be 1.0")
    if not isinstance(data.get("project"), str) or not data["project"].strip():
        errors.append("project must be a non-empty string")
    if data.get("current_gate") not in GATES:
        errors.append("current_gate is invalid")
    if data.get("status") not in STATUSES:
        errors.append("status is invalid")
    artifact_hash = data.get("artifact_sha256")
    if artifact_hash is not None and (
        not isinstance(artifact_hash, str)
        or len(artifact_hash) != 64
        or any(char not in "0123456789abcdef" for char in artifact_hash)
    ):
        errors.append("artifact_sha256 must be a lowercase SHA-256 string or null")
    history = data.get("history")
    if not isinstance(history, list) or not history:
        errors.append("history must be a non-empty array")
        return errors
    for index, event in enumerate(history):
        label = f"history[{index}]"
        if not isinstance(event, dict):
            errors.append(f"{label} must be an object")
            continue
        if event.get("gate") not in GATES:
            errors.append(f"{label}.gate is invalid")
        if event.get("status") not in STATUSES:
            errors.append(f"{label}.status is invalid")
        if event.get("action") not in ACTIONS:
            errors.append(f"{label}.action is invalid")
        if not isinstance(event.get("timestamp"), str) or not event["timestamp"]:
            errors.append(f"{label}.timestamp is required")
        if event.get("action") == "approve":
            if not event.get("artifact") or not event.get("artifact_sha256"):
                errors.append(f"{label}: approval requires an exact artifact and hash")
            if not event.get("user_text"):
                errors.append(f"{label}: approval requires the user's exact confirmation text")
    return errors


def read_log(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_data(data)
    if errors:
        raise ValueError("; ".join(errors))
    return data


def atomic_write(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(payload, encoding="utf-8")
    temporary.replace(path)


def make_event(
    *,
    gate: str,
    status: str,
    action: str,
    artifact: str | None,
    artifact_hash: str | None,
    user_text: str | None,
    note: str | None,
) -> dict[str, Any]:
    return {
        "timestamp": utc_now(),
        "gate": gate,
        "status": status,
        "action": action,
        "artifact": artifact,
        "artifact_sha256": artifact_hash,
        "user_text": user_text,
        "note": note,
    }


def self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="ink-approval-", ignore_cleanup_errors=True) as temp:
        root = Path(temp)
        artifact = root / "proof.mp4"
        artifact.write_bytes(b"deterministic-proof")
        log_path = root / "approval-log.json"
        display, digest = artifact_value(log_path, artifact)
        data = {
            "schema_version": "1.0",
            "project": "self-test",
            "current_gate": "gate3",
            "status": "awaiting_user_review",
            "artifact": display,
            "artifact_sha256": digest,
            "history": [
                make_event(
                    gate="gate3",
                    status="awaiting_user_review",
                    action="present",
                    artifact=display,
                    artifact_hash=digest,
                    user_text=None,
                    note="test proof",
                )
            ],
        }
        atomic_write(log_path, data)
        data = read_log(log_path)
        data["status"] = "approved"
        data["history"].append(
            make_event(
                gate="gate3",
                status="approved",
                action="approve",
                artifact=display,
                artifact_hash=digest,
                user_text="确认",
                note=None,
            )
        )
        atomic_write(log_path, data)
        if validate_data(read_log(log_path)):
            raise RuntimeError("approval_state self-test failed")
    print("OK: approval_state self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init")
    init.add_argument("log", type=Path)
    init.add_argument("--project", required=True)
    init.add_argument("--gate", choices=GATES, default="gate0")
    init.add_argument("--status", choices=STATUSES, default="planning")
    init.add_argument("--artifact", type=Path)
    init.add_argument("--note")

    record = sub.add_parser("record")
    record.add_argument("log", type=Path)
    record.add_argument("--gate", choices=GATES, required=True)
    record.add_argument("--action", choices=ACTIONS[1:], required=True)
    record.add_argument("--status", choices=STATUSES)
    record.add_argument("--artifact", type=Path)
    record.add_argument("--user-text")
    record.add_argument("--note")

    validate_parser = sub.add_parser("validate")
    validate_parser.add_argument("log", type=Path)
    status_parser = sub.add_parser("status")
    status_parser.add_argument("log", type=Path)
    sub.add_parser("self-test")
    args = parser.parse_args()

    if args.command == "self-test":
        return self_test()
    if args.command == "validate":
        data = json.loads(args.log.read_text(encoding="utf-8"))
        errors = validate_data(data)
        print(json.dumps({"ok": not errors, "errors": errors}, ensure_ascii=False, indent=2))
        return 0 if not errors else 1
    if args.command == "status":
        data = read_log(args.log)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    if args.command == "init":
        display, digest = artifact_value(args.log, args.artifact)
        data = {
            "schema_version": "1.0",
            "project": args.project,
            "current_gate": args.gate,
            "status": args.status,
            "artifact": display,
            "artifact_sha256": digest,
            "history": [
                make_event(
                    gate=args.gate,
                    status=args.status,
                    action="init",
                    artifact=display,
                    artifact_hash=digest,
                    user_text=None,
                    note=args.note,
                )
            ],
        }
        atomic_write(args.log, data)
        print(f"OK: {args.log}")
        return 0

    data = read_log(args.log)
    status = args.status or ACTION_STATUS.get(args.action) or data["status"]
    artifact_path = args.artifact
    if artifact_path is None and data.get("artifact"):
        candidate = Path(data["artifact"])
        artifact_path = candidate if candidate.is_absolute() else args.log.parent / candidate
    display, digest = artifact_value(args.log, artifact_path)
    if args.action == "approve" and (not args.user_text or display is None):
        parser.error("approve requires --user-text and an exact --artifact or current artifact")
    data.update(
        {
            "current_gate": args.gate,
            "status": status,
            "artifact": display,
            "artifact_sha256": digest,
        }
    )
    data["history"].append(
        make_event(
            gate=args.gate,
            status=status,
            action=args.action,
            artifact=display,
            artifact_hash=digest,
            user_text=args.user_text,
            note=args.note,
        )
    )
    errors = validate_data(data)
    if errors:
        raise ValueError("; ".join(errors))
    atomic_write(args.log, data)
    print(f"OK: {args.log} gate={args.gate} status={status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
