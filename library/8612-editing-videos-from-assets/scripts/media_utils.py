"""Shared filesystem, JSON, subprocess, and media-value helpers."""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence, Union


PathLike = Union[str, os.PathLike[str]]


def find_executable(name: str) -> str:
    """Return an executable path or raise an actionable error."""
    executable = shutil.which(name)
    if executable is None:
        raise FileNotFoundError(f"Required executable was not found: {name}")
    return executable


def run_command(
    args: Sequence[str],
    *,
    check: bool = True,
    cwd: Optional[PathLike] = None,
) -> subprocess.CompletedProcess[str]:
    """Run an argument-list command without invoking a shell."""
    if not args or isinstance(args, (str, bytes)):
        raise ValueError("args must be a non-empty sequence of strings")
    return subprocess.run(
        [str(arg) for arg in args],
        cwd=None if cwd is None else os.fspath(cwd),
        check=check,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        shell=False,
    )


def read_json(path: PathLike) -> Any:
    """Read a UTF-8 JSON file."""
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def atomic_write_json(path: PathLike, value: Any) -> None:
    """Atomically write indented UTF-8 JSON to ``path``."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary_name: Optional[str] = None
    try:
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temporary_name = handle.name
            json.dump(value, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, destination)
    finally:
        if temporary_name is not None and os.path.exists(temporary_name):
            os.unlink(temporary_name)


def normalize_path(path: PathLike) -> str:
    """Return a normalized absolute local path without requiring existence."""
    return str(Path(path).expanduser().resolve(strict=False))


def file_fingerprint(path: PathLike, chunk_size: int = 65536) -> dict[str, Any]:
    """Fingerprint file identity and sampled content for cache invalidation."""
    source = Path(path)
    stat = source.stat()
    digest = hashlib.sha256()
    with source.open("rb") as handle:
        head = handle.read(chunk_size)
        digest.update(head)
        if stat.st_size > chunk_size:
            handle.seek(max(chunk_size, stat.st_size - chunk_size))
            digest.update(handle.read(chunk_size))
    return {
        "path": normalize_path(source),
        "size": stat.st_size,
        "mtime_ns": stat.st_mtime_ns,
        "content_sha256": digest.hexdigest(),
    }


def parse_fraction(value: Any) -> Optional[float]:
    """Parse FFmpeg-style numeric fractions, returning ``None`` when invalid."""
    if value is None:
        return None
    try:
        text = str(value).strip()
        if "/" in text:
            numerator_text, denominator_text = text.split("/", 1)
            numerator = float(numerator_text)
            denominator = float(denominator_text)
            if denominator == 0:
                return None
            result = numerator / denominator
        else:
            result = float(text)
    except (TypeError, ValueError):
        return None
    return result if math.isfinite(result) else None


def parse_time(value: Any) -> Optional[float]:
    """Parse a finite time value in seconds."""
    parsed = parse_fraction(value)
    if parsed is None or parsed < 0:
        return None
    return parsed


def fingerprint_matches(left: Mapping[str, Any], right: Mapping[str, Any]) -> bool:
    """Return whether two serialized fingerprints identify the same source."""
    keys = ("path", "size", "mtime_ns", "content_sha256")
    return all(left.get(key) == right.get(key) for key in keys)
