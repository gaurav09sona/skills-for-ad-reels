#!/usr/bin/env python3
"""Run portable structural and deterministic self-tests for this Skill."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
from pathlib import Path


def main() -> int:
    scripts = Path(__file__).resolve().parent
    skill = scripts.parent
    failures: list[dict[str, str | int]] = []

    for path in sorted(scripts.glob("*.py")):
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (SyntaxError, UnicodeError) as error:
            failures.append({"test": f"ast:{path.name}", "code": 1, "error": str(error)})

    commands = [
        [sys.executable, str(scripts / "validate_style_bible.py"), "--self-test"],
        [sys.executable, str(scripts / "validate_layer_pack.py"), "--self-test"],
        [sys.executable, str(scripts / "validate_shot_manifest.py"), "--self-test"],
        [sys.executable, str(scripts / "approval_state.py"), "self-test"],
        [sys.executable, str(scripts / "render_deterministic_delivery.py"), "--self-test"],
        [sys.executable, str(scripts / "build_workflow_showcase_plan.py"), "--self-test"],
    ]
    environment = dict(os.environ)
    environment["PYTHONUTF8"] = "1"
    for command in commands:
        result = subprocess.run(command, text=True, capture_output=True, env=environment)
        if result.returncode != 0:
            failures.append(
                {
                    "test": Path(command[1]).name,
                    "code": result.returncode,
                    "error": (result.stderr or result.stdout)[-2000:],
                }
            )

    for path in sorted((skill / "assets").glob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeError) as error:
            failures.append({"test": f"json:{path.name}", "code": 1, "error": str(error)})

    report = {
        "ok": not failures,
        "python": sys.version.split()[0],
        "script_count": len(list(scripts.glob("*.py"))),
        "failures": failures,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
