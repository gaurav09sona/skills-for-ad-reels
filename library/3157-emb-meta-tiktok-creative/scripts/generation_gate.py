#!/usr/bin/env python3
"""Create and verify a fail-closed receipt for one paid generation call.

The receipt is not a signature and does not prove who clicked approve. It does prove that
the package which passed validation, the package hash the user approved, and the package an
executor is about to run are byte-for-byte equivalent under the documented canonical hash.

Single-use scope, stated honestly. The executor reserves a package hash inside one fixed ledger
directory using an atomic exclusive create. Reservation has no standalone command or caller-
supplied path, because either would reopen the manual-command gap this module is meant to close.

What this buys: for one OS account on one host and one filesystem whose `O_EXCL` is honoured, a
given package hash can be reserved once. What it does not buy: protection across several machines
or accounts, a network filesystem with weak exclusive-create semantics, or protection from
someone deleting the reservation file. Enforcing one-shot spending across hosts needs a shared
transactional store, which this script does not pretend to be.

Exit codes: 0 success, 1 gate failure, 2 usage or input error.
"""

from __future__ import annotations

import argparse
import json
import os
import pwd
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from validate_payload import SCHEMA_DIR, canonical_package_hash, sha256_text, validate_payload

CONTRACT_VERSION = "2.0.0"

# One deterministic reservation store for the current OS account. `Path.home()` honours `$HOME`
# on POSIX and would therefore leave an environment-variable bypass. The account database does
# not. Tests patch this module constant; production functions accept no alternate ledger path.
ACCOUNT_HOME = Path(pwd.getpwuid(os.getuid()).pw_dir)
# Security namespace intentionally survives the public skill rename. Moving it would create an
# empty ledger and could let a previously consumed receipt appear unused under the new name.
LEDGER_DIR = ACCOUNT_HOME / ".local" / "state" / "emb-meta-creative" / "generation-ledger"
VALIDATOR_ID = "emb-meta-tiktok-creative/generation_gate.py"


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError("cannot read JSON from %s: %s" % (path, exc)) from exc
    if not isinstance(value, dict):
        raise ValueError("%s must contain a JSON object" % path)
    return value


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def validation_summary(payload: dict[str, Any], contract: str) -> dict[str, Any]:
    return validate_payload(payload, contract, SCHEMA_DIR)


def _hold_scope(package: dict[str, Any]) -> dict[str, Any]:
    """What the declared hold minimum is actually scoped to, and whether it binds."""
    from validate_payload import settings_digest

    hold = (package.get("action_complexity") or {}).get("proof_hold") or {}
    adapter = package.get("adapter") or {}
    model = (adapter.get("model_choice") or {}).get("model_name")
    digest = settings_digest(adapter.get("settings"))
    return {
        "required_min_seconds": hold.get("required_min_seconds"),
        "scoped_model": hold.get("scoped_model"),
        "model_matches_package": hold.get("scoped_model") == model,
        "scoped_settings_sha256": hold.get("scoped_settings_sha256"),
        "settings_digest_matches": hold.get("scoped_settings_sha256") == digest,
        "basis_source": hold.get("basis_source"),
    }


def _literal_beats(package: dict[str, Any]) -> list[str]:
    """The canonical sub-timecode lines the provider will actually receive."""
    import re as _re

    found: list[str] = []
    prompt = package.get("generation_prompt")
    for block in ((prompt or {}).get("prompt_blocks") or []):
        if isinstance(block, dict) and block.get("block") == "shot":
            found.extend(_re.findall(r"\d+\.\d+-\d+\.\d+s:", str(block.get("text") or "")))
    return found


def _transition_summary(package: dict[str, Any]) -> dict[str, Any]:
    """What actually moved, so a reviewer sees the accounting rather than an adjective."""
    contract = package.get("state_transition_contract")
    if not isinstance(contract, dict):
        return {"applicability": None}
    return {
        "applicability": contract.get("applicability"),
        "initial_items": sum(
            row.get("quantity", 0) for row in (contract.get("initial_inventory") or [])
            if isinstance(row, dict) and isinstance(row.get("quantity"), int)),
        "final_items": sum(
            row.get("quantity", 0) for row in (contract.get("final_inventory") or [])
            if isinstance(row, dict) and isinstance(row.get("quantity"), int)),
        "inventory_rows": [
            {"row_id": row.get("row_id"), "phase": phase, "object_class": row.get("object_class"),
             "quantity_literal": row.get("quantity_literal"), "location": row.get("location"),
             "seconds": [row.get("seconds_from"), row.get("seconds_to")],
             "block": row.get("prompt_block_ref")}
            for phase, rows in (("initial", contract.get("initial_inventory") or []),
                                ("final", contract.get("final_inventory") or []))
            for row in rows if isinstance(row, dict)
        ],
        "transfers": [
            {
                "transfer_id": row.get("transfer_id"), "object_class": row.get("object_class"),
                "quantity": row.get("quantity"), "from": row.get("from_location"),
                "to": row.get("to_location"),
                "seconds": [row.get("seconds_from"), row.get("seconds_to")],
                "quantity_literal": row.get("quantity_literal"),
                "block": row.get("prompt_block_ref"),
            }
            for row in (contract.get("transfers") or []) if isinstance(row, dict)
        ],
        "outcome_predicates": [
            {"predicate_id": row.get("predicate_id"), "predicate": row.get("predicate"),
             "location": row.get("location"), "satisfied": row.get("satisfied")}
            for row in (contract.get("outcome_predicates") or []) if isinstance(row, dict)
        ],
    }


def candidate_summary(package: dict[str, Any]) -> dict[str, Any]:
    adapter = package.get("adapter") if isinstance(package.get("adapter"), dict) else {}
    gates = package.get("gates") if isinstance(package.get("gates"), dict) else {}
    request = package.get("exact_client_request") if isinstance(package.get("exact_client_request"), dict) else {}
    readback = package.get("provider_effective_readback") if isinstance(package.get("provider_effective_readback"), dict) else {}
    prompt = package.get("generation_prompt") if isinstance(package.get("generation_prompt"), dict) else {}
    storyboard = package.get("storyboard") if isinstance(package.get("storyboard"), dict) else {}
    references = package.get("reference_manifest") if isinstance(package.get("reference_manifest"), dict) else {}
    return {
        "package_id": package.get("package_id"),
        "package_hash": canonical_package_hash(package),
        "literal_prompt": prompt.get("rendered_prompt"),
        "storyboard": storyboard,
        "platform": adapter.get("platform"),
        "model": (adapter.get("model_choice") or {}).get("model_name") if isinstance(adapter.get("model_choice"), dict) else None,
        "settings": adapter.get("settings"),
        "reference_manifest": references.get("items"),
        "exact_client_request": {
            "cli_version": request.get("cli_version"),
            "argv": request.get("argv"),
            "request_digest": request.get("request_digest"),
            "serialized_media_roles": request.get("serialized_media_roles"),
            "runtime_parameters": request.get("runtime_parameters"),
        },
        "provider_effective_readback": {
            "availability": readback.get("availability"),
            "hidden_transformation_risk": readback.get("hidden_transformation_risk"),
            "note": readback.get("note"),
        },
        # v1.8: the execution-reality gates must be visible at approval, not hidden behind the hash.
        "state_transition": _transition_summary(package),
        "timed_hook": (package.get("brief") or {}).get("hook", {}).get("timed_execution")
        if isinstance(package.get("brief"), dict) else None,
        "proof_hold": (package.get("action_complexity") or {}).get("proof_hold"),
        "hold_scope": _hold_scope(package),
        "activity_overlap": {
            "result": ((package.get("action_complexity") or {}).get("overlap_review") or {}).get("result"),
            "reviewed_groups": len([
                g for g in (((package.get("action_complexity") or {}).get("overlap_review") or {}).get("concurrency_groups") or [])
                if isinstance(g, dict) and g.get("reviewed") is True
            ]),
            "activity_count": len((package.get("action_complexity") or {}).get("activity_intervals") or []),
            "coverage": ((package.get("action_complexity") or {}).get("activity_coverage") or {}).get("shots_reviewed"),
            "feasibility": [
                {"group_id": g.get("group_id"), "feasibility": g.get("feasibility")}
                for g in (((package.get("action_complexity") or {}).get("overlap_review") or {}).get("concurrency_groups") or [])
                if isinstance(g, dict)
            ],
        },
        "literal_beats": _literal_beats(package),
        "reference_opening_state": [
            {
                "reference_id": item.get("reference_id"),
                "observed_state_relation": item.get("observed_state_relation"),
                "risk": (item.get("opening_state_influence") or {}).get("risk"),
                "mitigation_ref": (item.get("opening_state_influence") or {}).get("mitigation_ref"),
            }
            for item in ((package.get("reference_state_audit") or {}).get("items") or [])
            if isinstance(item, dict)
        ],
        "creative_reference_contract": package.get("creative_reference_contract"),
        "historical_learning_review": package.get("historical_learning_review"),
        "cost_gate": gates.get("cost_gate"),
        "pilot_policy": gates.get("pilot_policy"),
        "known_failure_modes": package.get("unknowns"),
        "blockers": package.get("blockers"),
    }


def build_handoff(package: dict[str, Any], validated_at: str | None = None) -> dict[str, Any]:
    result = validation_summary(package, "production-package")
    if not result["ok"]:
        raise ValueError("production package is invalid: %s" % json.dumps(result["errors"], ensure_ascii=False))
    if package.get("status") != "approved_for_generation":
        raise ValueError("production package is not approved_for_generation")
    approval = package.get("execution_approval") if isinstance(package.get("execution_approval"), dict) else {}
    package_hash = canonical_package_hash(package)
    if approval.get("state") != "approved" or approval.get("package_hash") != package_hash:
        raise ValueError("execution approval does not bind the current package hash")
    handoff = {
        "contract": "generation-handoff",
        "contract_version": CONTRACT_VERSION,
        "generated_at": validated_at or utc_now(),
        "package_id": package.get("package_id"),
        "package_contract_version": package.get("contract_version"),
        "package_hash_algorithm": "sha256",
        "package_hash": package_hash,
        "validation_receipt": {
            "validator": VALIDATOR_ID,
            "validator_version": CONTRACT_VERSION,
            "validated_at": validated_at or utc_now(),
            "valid": True,
            "error_count": 0,
            "package_hash": package_hash,
        },
        "execution_approval": {
            "approved_by": approval.get("approved_by"),
            "approved_at": approval.get("approved_at"),
            "approved_package_hash": package_hash,
            "approval_scope": "exact_execution_package",
        },
        "one_pilot_gate": {
            "max_credit_consuming_jobs": 1,
            "auto_retry_permitted": False,
            "model_substitution_permitted": False,
            "stop_after_submission": True,
        },
    }
    receipt_result = validation_summary(handoff, "generation-handoff")
    if not receipt_result["ok"]:
        raise ValueError("generated handoff is invalid: %s" % json.dumps(receipt_result["errors"], ensure_ascii=False))
    return handoff


def verify_handoff(package: dict[str, Any], handoff: dict[str, Any]) -> dict[str, Any]:
    package_result = validation_summary(package, "production-package")
    handoff_result = validation_summary(handoff, "generation-handoff")
    computed = canonical_package_hash(package)
    problems: list[str] = []
    if not package_result["ok"]:
        problems.append("production_package_invalid")
    if not handoff_result["ok"]:
        problems.append("generation_handoff_invalid")
    if package.get("status") != "approved_for_generation":
        problems.append("package_not_approved")
    if handoff.get("package_id") != package.get("package_id"):
        problems.append("package_id_mismatch")
    if handoff.get("package_hash") != computed:
        problems.append("package_hash_mismatch")
    approval = package.get("execution_approval") if isinstance(package.get("execution_approval"), dict) else {}
    if approval.get("package_hash") != computed or approval.get("state") != "approved":
        problems.append("execution_approval_mismatch")

    # The canonical hash deliberately excludes execution_approval to avoid a self-referential
    # digest, which leaves the approver's identity outside the digest. It is therefore compared
    # field by field: a receipt naming someone who did not approve this package is not a receipt.
    receipt_approval = handoff.get("execution_approval") if isinstance(handoff.get("execution_approval"), dict) else {}
    if receipt_approval.get("approved_by") != approval.get("approved_by"):
        problems.append("approved_by_mismatch")
    if receipt_approval.get("approved_at") != approval.get("approved_at"):
        problems.append("approved_at_mismatch")
    if receipt_approval.get("approved_package_hash") != computed:
        problems.append("approved_hash_mismatch")
    if receipt_approval.get("approval_scope") != "exact_execution_package":
        problems.append("approval_scope_not_exact_package")
    receipt = handoff.get("validation_receipt") if isinstance(handoff.get("validation_receipt"), dict) else {}
    if receipt.get("package_hash") != computed:
        problems.append("validation_receipt_hash_mismatch")
    if receipt.get("valid") is not True or receipt.get("error_count") != 0:
        problems.append("validation_receipt_not_clean")
    if handoff.get("package_contract_version") != package.get("contract_version"):
        problems.append("package_contract_version_mismatch")
    gate = handoff.get("one_pilot_gate") if isinstance(handoff.get("one_pilot_gate"), dict) else {}
    if gate.get("max_credit_consuming_jobs") != 1:
        problems.append("pilot_gate_not_one_job")
    if gate.get("auto_retry_permitted") is not False or gate.get("model_substitution_permitted") is not False:
        problems.append("pilot_gate_permits_reruns")
    return {
        "ok": not problems,
        "package_id": package.get("package_id"),
        "package_hash": computed,
        "problems": problems,
        "package_errors": package_result["errors"],
        "handoff_errors": handoff_result["errors"],
        "max_credit_consuming_jobs": 1 if not problems else 0,
    }


def reservation_path(ledger_dir: Path, package_hash: str) -> Path:
    """One reservation per package hash, inside one authoritative ledger directory.

    The key is the thing being spent, not the file the receipt happens to live in. Copying a
    receipt to another folder therefore maps to the same reservation instead of a fresh one.
    """
    return ledger_dir / ("%s.reservation.json" % package_hash)


def reserve_once(  # internal: the executor and the tests, never a public command
    package: dict[str, Any], handoff: dict[str, Any],
    consumed_at: str | None = None, receipt_path: Path | None = None,
) -> Path:
    """Atomically reserve this package's single paid job before the provider call.

    Deliberately not a command. A public `consume` let an operator reserve by hand and then type
    their own generate call, which is the divergence the executor exists to prevent. Reservation
    now happens inside the same process that builds and runs the argument vector.

    Reservation happens before spending. A failed provider call stays consumed: retrying is a new
    external action and needs a newly approved package, not an automatic second attempt.

    The mutual exclusion this provides is exactly one thing: within one authoritative ledger
    directory on one filesystem that honours O_EXCL, a given package hash can be reserved once.
    See the module docstring for what it does not cover.
    """
    result = verify_handoff(package, handoff)
    if not result["ok"]:
        raise ValueError("generation handoff failed verification: %s" % ", ".join(result["problems"]))
    package_hash = result["package_hash"]
    ledger = reservation_path(LEDGER_DIR, package_hash)
    record = {
        "package_id": package.get("package_id"),
        "package_hash": package_hash,
        "receipt_digest": sha256_text(
            json.dumps(handoff, ensure_ascii=False, sort_keys=True, separators=(",", ":"))),
        "receipt_path_seen": str(receipt_path) if receipt_path is not None else None,
        "consumed_at": consumed_at or utc_now(),
        "state": "reserved_for_one_credit_consuming_call",
        "remaining_credit_consuming_jobs": 0,
    }
    ledger.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(str(ledger), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise ValueError(
            "this package's one paid job was already reserved at %s; a copy of the receipt does "
            "not buy a second job" % ledger
        ) from exc
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(record, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
    except Exception:
        try:
            os.unlink(ledger)
        except OSError:
            pass
        raise
    return ledger


def write_json_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".%s." % path.name, suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("hash", "summary"):
        child = subparsers.add_parser(command)
        child.add_argument("--package", required=True)
    issue = subparsers.add_parser("issue")
    issue.add_argument("--package", required=True)
    issue.add_argument("--output", required=True)
    verify = subparsers.add_parser("verify")
    verify.add_argument("--package", required=True)
    verify.add_argument("--receipt", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        package = load_json(Path(args.package))
        if args.command == "hash":
            print(canonical_package_hash(package))
            return 0
        if args.command == "summary":
            print(json.dumps(candidate_summary(package), ensure_ascii=False, indent=2))
            return 0
        if args.command == "issue":
            handoff = build_handoff(package)
            write_json_atomic(Path(args.output), handoff)
            print(json.dumps({"ok": True, "output": str(Path(args.output)), "package_hash": handoff["package_hash"]}, ensure_ascii=False))
            return 0
        handoff = load_json(Path(args.receipt))
        result = verify_handoff(package, handoff)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1
    except ValueError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    except OSError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
