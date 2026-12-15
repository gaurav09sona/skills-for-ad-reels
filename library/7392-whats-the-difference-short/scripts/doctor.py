"""Check the local requirements for the comparison Shorts workflow."""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--skip-kokoro", action="store_true")
    return parser.parse_args()


def command_version(command: str, args: list[str]) -> str | None:
    # On Windows, npm is commonly exposed through npm.cmd. Resolving the bare
    # name may return npm.ps1, which CreateProcess cannot launch directly.
    executable = (
        shutil.which(f"{command}.cmd") or shutil.which(command)
        if sys.platform == "win32"
        else shutil.which(command)
    )
    if not executable:
        return None
    result = subprocess.run(
        [executable, *args], capture_output=True, text=True, check=False
    )
    output = (result.stdout or result.stderr).strip().splitlines()
    return output[0] if output else executable


def main() -> None:
    args = parse_args()
    project = args.project.resolve()
    failures: list[str] = []

    checks = {
        "node": command_version("node", ["--version"]),
        "npm": command_version("npm", ["--version"]),
        "git": command_version("git", ["--version"]),
        "ffmpeg (optional)": command_version("ffmpeg", ["-version"]),
    }
    for label, result in checks.items():
        state = result or "not found"
        print(f"{label}: {state}")
        if label in {"node", "npm", "git"} and result is None:
            failures.append(f"Required command is missing: {label}")

    print(f"python: {sys.version.split()[0]}")
    if not args.skip_kokoro and not ((3, 10) <= sys.version_info[:2] <= (3, 12)):
        failures.append("Kokoro requires Python 3.10-3.12.")

    if not args.skip_kokoro:
        kokoro_found = importlib.util.find_spec("kokoro") is not None
        print(f"kokoro package: {'installed' if kokoro_found else 'not installed'}")
        if not kokoro_found:
            failures.append("Install requirements-kokoro.txt inside a Python 3.10-3.12 venv.")

    for required in ("package.json", "src", "public"):
        if not (project / required).exists():
            failures.append(f"Project item is missing: {project / required}")

    if failures:
        print("\nDoctor found problems:")
        for failure in failures:
            print(f"- {failure}")
        raise SystemExit(1)

    print("\nRequired checks passed.")


if __name__ == "__main__":
    main()
