#!/usr/bin/env python3
"""The only path from an approved package to a paid Higgsfield job.

The problem this closes is narrow and was real: a receipt proved a package had been approved,
but nothing tied that receipt to the command an agent then typed. Verification and execution
lived in different steps, so the argument vector could differ from the thing that was reviewed.

Here the argument vector is *derived from the package*, never supplied. `preview` renders it
without touching the network. `execute` re-derives it inside the same process that verifies the
receipt, validates the same payload through the provider's non-creating cost command, and reserves
the ledger, then hands that exact create vector to the provider with `shell=False`.
There is deliberately no flag to override the prompt, model, parameters, media or ledger: an
operator who wants a different command has to approve a different package.

This is a prepare-and-execute boundary for a *consumer* skill. The EMB creative skill itself
stays prepare-only and never calls this.

Exit codes: 0 success, 1 gate failure, 2 usage or input error.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path
from typing import Any

from generation_gate import load_json, reserve_once, verify_handoff
from validate_payload import (
    HIGGSFIELD_PINNED_CLI_VERSION,
    JSON_FILE_PREFIX,
    SCHEMA_DIR,
    TERMINAL_FLAGS,
    ArgvError,
    as_dict,
    as_list,
    build_argv,
    canonical_package_hash,
    encode_parameter,
    request_digest,
    required_cli_version,
    sha256_text,
    validate_payload,
)

# The provider CLI surface this contract was tested against. A newer release is not assumed to
# be compatible: its parser or parameter rules must be reviewed before this pin is moved.
PROVIDER_EXECUTABLE = "higgsfield"


class GateFailure(Exception):
    """A refusal that must stop the run before anything is spent."""


# --------------------------------------------------------------------------- #
# Deterministic argument vector
# --------------------------------------------------------------------------- #


def preview(package: dict[str, Any]) -> dict[str, Any]:
    """Render the exact request without network, generation or reservation."""
    platform = as_dict(package.get("adapter")).get("platform")
    if platform != PROVIDER_EXECUTABLE:
        raise GateFailure(
            "this executor only accepts platform %r; package declares %r"
            % (PROVIDER_EXECUTABLE, platform)
        )
    result = validate_payload(package, "production-package", SCHEMA_DIR)
    if not result["ok"]:
        raise GateFailure("production package is invalid: %s" % json.dumps(result["errors"], ensure_ascii=False))
    try:
        argv = build_argv(package)
    except ArgvError as exc:
        raise GateFailure(str(exc)) from exc
    # Defence in depth. The validator rejects a wrong declaration too, but the executor must not
    # depend on someone else having run first: this is the value execute compares the binary to.
    declared = as_dict(package.get("exact_client_request")).get("cli_version")
    pinned = required_cli_version(package)
    if pinned is not None and declared != pinned:
        raise GateFailure(
            "this package declares CLI %r but this platform's serialization is defined against "
            "%s; the parameter shapes are not interchangeable" % (declared, pinned))
    recorded = [t for t in as_list(as_dict(package.get("exact_client_request")).get("argv")) if isinstance(t, str)]
    if argv != recorded:
        raise GateFailure(
            "the package's recorded argument vector is not what this executor derives from it; "
            "the reviewed command and the runnable command have diverged")
    return {
        "package_id": package.get("package_id"),
        "package_hash": canonical_package_hash(package),
        "argv": argv,
        "request_digest": request_digest(argv),
        # Published so the caller sees the surface this request was serialized against, and so
        # execute compares the binary against it rather than against nothing.
        "cli_version": declared,
        "json_file_manifest": content_manifest(package),
        "shell": False,
        "network_calls": 0,
        "reserved": False,
    }


def structured_parameters(package: dict[str, Any]) -> dict[str, Any]:
    """Every parameter whose value must reach the provider as a file."""
    request = as_dict(package.get("exact_client_request"))
    found: dict[str, Any] = {}
    for row in as_list(request.get("runtime_parameters")):
        if isinstance(row, dict) and as_dict(row.get("cli")).get("encoding") == "json_file":
            found[str(row.get("name"))] = row.get("value")
    return found


def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


@contextlib.contextmanager
def materialised_argv(package: dict[str, Any], argv: list[str]):
    """Swap logical json_file placeholders for real 0600 files, and remove them afterwards.

    The logical vector is what was approved and digested. Temporary paths never enter the
    digest, because they do not exist at approval time and would differ on every run. File
    names come from a counter rather than the parameter name, so nothing user-controlled
    reaches the filesystem.
    """
    values = structured_parameters(package)
    directory = tempfile.mkdtemp(prefix="emb-generation-")
    os.chmod(directory, 0o700)
    try:
        resolved: list[str] = []
        used: set[str] = set()
        for token in argv:
            if not token.startswith(JSON_FILE_PREFIX):
                resolved.append(token)
                continue
            name = token[len(JSON_FILE_PREFIX):]
            if name not in values:
                raise GateFailure("json_file placeholder %r has no matching parameter value" % token)
            if token in used:
                raise GateFailure("json_file placeholder %r appears more than once" % token)
            used.add(token)
            path = Path(directory) / ("param-%d.json" % len(used))
            handle = os.open(str(path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(handle, "w", encoding="utf-8") as stream:
                stream.write(canonical_json(values[name]))
            resolved.append("@%s" % path)
        missing = set(values) - {t[len(JSON_FILE_PREFIX):] for t in used}
        if missing:
            raise GateFailure(
                "parameter(s) %s are encoded as json_file but no placeholder reached the "
                "command" % ", ".join(sorted(missing)))
        yield resolved
    finally:
        shutil.rmtree(directory, ignore_errors=True)


def content_manifest(package: dict[str, Any]) -> list[dict[str, Any]]:
    """What each json_file parameter will contain, hashed, without naming a path."""
    return [
        {"name": name, "sha256": sha256_text(canonical_json(value)), "bytes": len(canonical_json(value).encode())}
        for name, value in sorted(structured_parameters(package).items())
    ]


# --------------------------------------------------------------------------- #
# Runtime gate
# --------------------------------------------------------------------------- #


def parse_version(text: str) -> tuple[int, ...]:
    for token in str(text).split():
        parts = token.split(".")
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            return tuple(int(p) for p in parts)
    raise GateFailure("could not read a version from %r" % text)


def check_cli_version(runner: Any = None, executable: str | None = None,
                      declared: str | None = None) -> tuple[int, ...]:
    """Refuse every provider CLI except the exact surface this contract was tested against.

    Two comparisons, not one. The binary must satisfy the contract pin, and it must also match
    the version the approved package was serialized against - a package approved against one
    command surface and run against another is a different request even when both are recent.
    """
    run = runner or (lambda argv: subprocess.run(argv, capture_output=True, text=True, shell=False))
    executable = executable or shutil.which(PROVIDER_EXECUTABLE)
    if executable is None:
        raise GateFailure("%s is not on PATH" % PROVIDER_EXECUTABLE)
    completed = run([executable, "--version"])
    if completed.returncode != 0:
        raise GateFailure("could not determine the provider CLI version")
    version = parse_version(completed.stdout or completed.stderr)
    actual = ".".join(map(str, version))
    if actual != HIGGSFIELD_PINNED_CLI_VERSION:
        raise GateFailure(
            "provider CLI %s is not the pinned %s this contract's serialization is defined "
            "against; nothing was costed or reserved" % (actual, HIGGSFIELD_PINNED_CLI_VERSION))
    if declared is not None and actual != declared:
        raise GateFailure(
            "the approved package was serialized against CLI %s but the binary on PATH is %s; "
            "nothing was costed or reserved" % (declared, actual))
    return version


def build_cost_preflight_argv(create_argv: list[str]) -> list[str]:
    """Use the identical model/prompt/media/params in the provider's non-creating validator."""
    if len(create_argv) < 6 or create_argv[1:3] != ["generate", "create"]:
        raise GateFailure("the derived provider command is not a generate create vector")
    if create_argv[-2:] != TERMINAL_FLAGS:
        raise GateFailure("the derived provider command has lost its terminal flags")
    # `generate cost` documents the same params and media flags as `generate create`. It does
    # not accept --wait because it returns immediately; --json remains for a machine-readable
    # credit estimate. All payload-bearing tokens stay byte-for-byte identical.
    return [create_argv[0], "generate", "cost", *create_argv[3:-2], "--json"]


def parse_cost_preflight(stdout: Any) -> dict[str, Any]:
    """Read credits and declared adjustments together, because they mean different things.

    A cost estimate says what the request would cost. An adjustment says the provider intends to
    run something other than what was approved - a coerced resolution, a substituted duration.
    That is not the unknown provider-side rewrite risk this contract tolerates; it is the provider
    stating the approved request is not the request it will run. So it fails closed, before any
    reservation and before any create call.
    """
    try:
        payload = json.loads(str(stdout or ""))
    except json.JSONDecodeError as exc:
        raise GateFailure("provider cost preflight did not return valid JSON") from exc
    if not isinstance(payload, dict):
        raise GateFailure("provider cost preflight JSON is not an object")
    value = payload.get("credits_exact")
    if value is None:
        value = payload.get("credits")
    if not isinstance(value, (int, float)) or isinstance(value, bool) or value < 0:
        raise GateFailure("provider cost preflight returned no non-negative numeric credit cost")

    adjustments = payload.get("adjustments")
    state: str = "absent"
    detail: Any = None
    if "adjustments" in payload:
        if adjustments is None:
            state = "null"
        elif isinstance(adjustments, (dict, list)):
            state = "declared" if adjustments else "empty"
            detail = adjustments if adjustments else None
        else:
            # A scalar here is a shape nobody documented. Guessing what it means would be the
            # same mistake as ignoring it.
            raise GateFailure(
                "provider cost preflight returned an unrecognised adjustments value %r; nothing "
                "was reserved or created" % (adjustments,))
    return {"credits": float(value), "adjustments_state": state, "adjustments": detail}


def enforce_no_adjustments(preflight: dict[str, Any]) -> None:
    """A declared coercion voids the approval it would have silently altered."""
    if preflight.get("adjustments_state") == "declared":
        raise GateFailure(
            "the provider declared it would adjust the approved request (%s); nothing was "
            "reserved or created, and a new package, hash and approval are required"
            % json.dumps(preflight.get("adjustments"), ensure_ascii=False, sort_keys=True))


def enforce_approved_cost(package: dict[str, Any], credits: float) -> float:
    gate = as_dict(as_dict(package.get("gates")).get("cost_gate"))
    limit, unit = gate.get("approved_max_cost"), str(gate.get("cost_unit") or "")
    if "credit" not in unit.lower():
        raise GateFailure(
            "the approved cost unit %r cannot be compared with the provider's credit estimate" % unit)
    if not isinstance(limit, (int, float)) or isinstance(limit, bool) or limit <= 0:
        raise GateFailure("the package carries no positive approved maximum credit cost")
    if credits > float(limit):
        raise GateFailure(
            "provider cost %.6g credits exceeds the approved maximum %.6g; no reservation was made"
            % (credits, float(limit)))
    return float(limit)


# --------------------------------------------------------------------------- #
# Execution
# --------------------------------------------------------------------------- #


def execute(
    package: dict[str, Any], handoff: dict[str, Any],
    runner: Any = None, version_runner: Any = None,
) -> dict[str, Any]:
    """Verify, re-derive, gate, reserve and run - in that order, in one process."""
    verification = verify_handoff(package, handoff)
    if not verification["ok"]:
        raise GateFailure("handoff failed verification: %s" % ", ".join(verification["problems"]))
    rendered = preview(package)
    argv = list(rendered["argv"])
    if argv[0] != PROVIDER_EXECUTABLE:
        raise GateFailure(
            "this executor only runs %s packages; the package targets %r"
            % (PROVIDER_EXECUTABLE, argv[0]))
    executable = shutil.which(PROVIDER_EXECUTABLE)
    if executable is None:
        raise GateFailure("%s is not on PATH" % PROVIDER_EXECUTABLE)
    argv[0] = executable
    run = runner or (lambda tokens: subprocess.run(tokens, capture_output=True, text=True, shell=False))
    # Materialise, version-check and run the provider's non-creating cost validator before
    # consuming the receipt. Local/schema preparation failures must not burn the approved attempt;
    # reservation is the final step before the one provider create call.
    with materialised_argv(package, argv) as resolved:
        version = check_cli_version(version_runner, executable, rendered.get("cli_version"))
        cost_argv = build_cost_preflight_argv(resolved)
        cost = run(cost_argv)
        if cost.returncode != 0:
            raise GateFailure(
                "provider cost preflight rejected the exact request before reservation: %s"
                % (cost.stderr or cost.stdout or "unknown provider error"))
        preflight = parse_cost_preflight(cost.stdout)
        enforce_no_adjustments(preflight)
        cost_credits = preflight["credits"]
        approved_max_credits = enforce_approved_cost(package, cost_credits)
        ledger = reserve_once(package, handoff)
        completed = run(resolved)
    return {
        "ok": completed.returncode == 0,
        "package_id": package.get("package_id"),
        "package_hash": rendered["package_hash"],
        "request_digest": rendered["request_digest"],
        "argv": rendered["argv"],
        "cli_version": ".".join(map(str, version)),
        "cost_preflight": {
            "ok": True,
            "argv": build_cost_preflight_argv(rendered["argv"]),
            "credits": cost_credits,
            "approved_max_credits": approved_max_credits,
            "adjustments_state": preflight["adjustments_state"],
            "adjustments": preflight["adjustments"],
            "stdout": cost.stdout,
            "stderr": cost.stderr,
        },
        "reservation": str(ledger),
        "returncode": completed.returncode,
        "stdout": completed.stdout,
        "stderr": completed.stderr,
        "retry_permitted": False,
        "remaining_credit_consuming_jobs": 0,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    show = sub.add_parser("preview", help="render the exact request; no network, no reservation")
    show.add_argument("--package", required=True)
    run = sub.add_parser("execute", help="verify, reserve and run the one approved job")
    run.add_argument("--package", required=True)
    run.add_argument("--receipt", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        package = load_json(Path(args.package))
        if args.command == "preview":
            print(json.dumps(preview(package), ensure_ascii=False, indent=2))
            return 0
        result = execute(package, load_json(Path(args.receipt)))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1
    except (GateFailure, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    except OSError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
