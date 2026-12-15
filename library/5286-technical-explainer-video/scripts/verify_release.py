#!/usr/bin/env python3
"""Verify release freshness against sources and write a SHA-256 lineage report."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def iso_time(timestamp: float) -> str:
    return datetime.fromtimestamp(timestamp, timezone.utc).isoformat()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--source", type=Path, action="append", default=[])
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    if not args.output.is_file():
        raise SystemExit(f"output not found: {args.output}")
    missing = [str(path) for path in args.source if not path.is_file()]
    if missing:
        raise SystemExit("source not found: " + ", ".join(missing))

    output_stat = args.output.stat()
    source_rows = []
    newer_sources = []
    for source in args.source:
        stat = source.stat()
        row = {
            "path": str(source.resolve()),
            "modified_at": iso_time(stat.st_mtime),
            "size": stat.st_size,
        }
        source_rows.append(row)
        if stat.st_mtime > output_stat.st_mtime:
            newer_sources.append(str(source.resolve()))

    report = {
        "passed": not newer_sources,
        "output": {
            "path": str(args.output.resolve()),
            "modified_at": iso_time(output_stat.st_mtime),
            "size": output_stat.st_size,
            "sha256": sha256(args.output),
        },
        "sources": source_rows,
        "newer_sources": newer_sources,
    }
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered + "\n", encoding="utf-8")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
