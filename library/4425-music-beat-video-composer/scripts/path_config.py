from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from common import (
    configure_runtime_environment,
    path_config_file,
    resolved_path_settings,
    save_path_config,
)

PATH_KEYS = {
    "runtime_dir": "MVC_RUNTIME_DIR",
    "offline_root": "MVC_OFFLINE_ROOT",
    "ffmpeg_bin_dir": "MVC_FFMPEG_BIN_DIR",
    "python_executable": "MVC_PYTHON_EXE",
    "torch_home": "TORCH_HOME",
    "hf_home": "HF_HOME",
    "numba_cache_dir": "NUMBA_CACHE_DIR",
    "output_root": "MVC_OUTPUT_ROOT",
}


def _norm(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.strip()
    if not value:
        return None
    return str(Path(value).expanduser())


def configure(args: argparse.Namespace) -> int:
    updates = {
        "runtime_dir": _norm(args.runtime_dir),
        "offline_root": _norm(args.offline_root),
        "ffmpeg_bin_dir": _norm(args.ffmpeg_bin_dir),
        "python_executable": _norm(args.python_executable),
        "torch_home": _norm(args.torch_home),
        "hf_home": _norm(args.hf_home),
        "numba_cache_dir": _norm(args.numba_cache_dir),
        "output_root": _norm(args.output_root),
    }
    updates = {k: v for k, v in updates.items() if v is not None}
    if not updates:
        raise SystemExit("No path settings supplied. Use show-paths to inspect the current configuration.")

    cfg = save_path_config(updates)
    print(json.dumps({"saved": str(path_config_file()), "config": cfg}, ensure_ascii=False, indent=2))
    return 0


def show(_: argparse.Namespace) -> int:
    configure_runtime_environment()
    payload = resolved_path_settings()
    payload["environment_overrides"] = {k: os.environ.get(v) for k, v in PATH_KEYS.items() if os.environ.get(v)}
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Persist non-default runtime/dependency paths for future skill runs")
    sub = ap.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("show")
    sp.set_defaults(func=show)

    cp = sub.add_parser("configure")
    cp.add_argument("--runtime-dir")
    cp.add_argument("--offline-root")
    cp.add_argument("--ffmpeg-bin-dir")
    cp.add_argument("--python-executable")
    cp.add_argument("--torch-home")
    cp.add_argument("--hf-home")
    cp.add_argument("--numba-cache-dir")
    cp.add_argument("--output-root")
    cp.set_defaults(func=configure)

    args = ap.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
