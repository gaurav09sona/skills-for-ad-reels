"""Helpers for importing and connecting to DaVinci Resolve's Python API."""

from __future__ import annotations

import os
import platform
import sys
from pathlib import Path
from typing import Iterable


def _candidate_api_roots() -> Iterable[Path]:
    env_root = os.environ.get("RESOLVE_SCRIPT_API")
    if env_root:
        yield Path(env_root)

    system = platform.system()
    if system == "Windows":
        program_data = os.environ.get("PROGRAMDATA", r"C:\ProgramData")
        yield Path(program_data) / "Blackmagic Design" / "DaVinci Resolve" / "Support" / "Developer" / "Scripting"
    elif system == "Darwin":
        yield Path("/Library/Application Support/Blackmagic Design/DaVinci Resolve/Developer/Scripting")
        yield Path("/Library/Application Support/Blackmagic Design/Developer/Scripting")
    else:
        yield Path("/opt/resolve/Developer/Scripting")
        yield Path("/home/resolve/Developer/Scripting")


def configure_resolve_pythonpath() -> Path:
    """Add Resolve's Modules folder to sys.path and return the scripting API root."""

    checked = []
    for root in _candidate_api_roots():
        modules = root / "Modules"
        checked.append(str(modules))
        if modules.exists():
            modules_str = str(modules)
            if modules_str not in sys.path:
                sys.path.insert(0, modules_str)
            os.environ.setdefault("RESOLVE_SCRIPT_API", str(root))
            return root

    raise FileNotFoundError(
        "Could not find DaVinci Resolve scripting Modules folder. Checked: "
        + "; ".join(checked)
    )


def connect_resolve():
    """Return the Resolve scriptapp object or raise a clear error."""

    configure_resolve_pythonpath()
    try:
        import DaVinciResolveScript as dvr_script
    except ImportError as exc:
        raise RuntimeError("Failed to import DaVinciResolveScript from Resolve Modules") from exc

    resolve = dvr_script.scriptapp("Resolve")
    if resolve is None:
        raise RuntimeError(
            "Could not connect to DaVinci Resolve. Start Resolve and enable local scripting access."
        )
    return resolve


def resolve_version_string(resolve) -> str:
    getter = getattr(resolve, "GetVersionString", None)
    if getter is None:
        return "unknown"
    try:
        return getter()
    except Exception:
        return "unknown"
