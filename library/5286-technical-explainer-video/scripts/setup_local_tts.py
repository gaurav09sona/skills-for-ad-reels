#!/usr/bin/env python3
"""Plan or install a project-local TTS runtime.

Only the Apple-Silicon Kokoro/MLX backend is automated here. Run without
--execute to inspect the plan. Installation downloads packages and may also
download a Python runtime through uv.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def command_plan(runtime: Path, python_version: str, mlx_version: str, misaki_version: str) -> list[list[str]]:
    uv = shutil.which("uv") or "uv"
    venv = runtime / ".venv"
    python = venv / "bin" / "python"
    return [
        [uv, "venv", str(venv), "--python", python_version],
        [
            uv,
            "pip",
            "install",
            "--python",
            str(python),
            f"mlx-audio=={mlx_version}",
            f"misaki[zh]=={misaki_version}",
        ],
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=["kokoro-mlx"], default="kokoro-mlx")
    parser.add_argument("--runtime-dir", type=Path, default=Path(".local-tts/kokoro-mlx"))
    parser.add_argument("--python-version", default="3.12")
    parser.add_argument("--mlx-audio-version", default="0.5.4")
    parser.add_argument("--misaki-version", default="0.9.4")
    parser.add_argument("--execute", action="store_true", help="perform installation instead of printing the plan")
    args = parser.parse_args()

    runtime = args.runtime_dir.expanduser().resolve()
    commands = command_plan(runtime, args.python_version, args.mlx_audio_version, args.misaki_version)
    plan = {
        "backend": args.backend,
        "runtime_dir": str(runtime),
        "platform": platform.system(),
        "machine": platform.machine(),
        "downloads_required": True,
        "commands": commands,
    }
    if not args.execute:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        print("Plan only. Re-run with --execute after download/install permission is granted.")
        return 0

    if platform.system() != "Darwin" or platform.machine() not in {"arm64", "aarch64"}:
        raise SystemExit("kokoro-mlx automated setup requires an Apple Silicon Mac")
    if not shutil.which("uv"):
        raise SystemExit("uv is required and was not found on PATH")

    runtime.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["UV_CACHE_DIR"] = str(runtime / "uv-cache")
    env["UV_PYTHON_INSTALL_DIR"] = str(runtime / "uv-python")
    for command in commands:
        subprocess.run(command, check=True, env=env)

    executable = runtime / ".venv" / "bin" / "mlx_audio.tts.generate"
    subprocess.run([str(executable), "--help"], check=True, env=env, stdout=subprocess.DEVNULL)
    metadata = {
        **plan,
        "installed_at": datetime.now(timezone.utc).isoformat(),
        "generator": str(executable),
        "model": "mlx-community/Kokoro-82M-bf16",
        "note": "Model weights are downloaded on first generation unless offline mode is used.",
    }
    (runtime / "install.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(metadata, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

