#!/usr/bin/env python3
"""Create or reuse the single production directory for a concrete topic."""

from __future__ import annotations

import argparse
import json
import os
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path


SUBDIRECTORIES = ("final", "audio", "scripts", "sources", "editable", "qa")


def safe_folder_name(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).strip()
    normalized = re.sub(r"[\\/:*?\"<>|\x00-\x1f]", "-", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip(" .-")
    if not normalized or normalized in {".", ".."}:
        raise ValueError("Topic does not produce a safe folder name")
    return normalized[:80].rstrip(" .-")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topic", required=True, help="Concrete topic as written by the user")
    parser.add_argument(
        "--workspace",
        type=Path,
        help="Workspace root; defaults to TOPIC_VIDEO_WORKSPACE or the current directory",
    )
    parser.add_argument("--folder-name", help="Optional stable folder name; defaults to sanitized topic")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    topic = args.topic.strip()
    if not topic:
        raise ValueError("Topic must not be empty")

    folder_name = safe_folder_name(args.folder_name or topic)
    workspace = args.workspace or Path(os.getenv("TOPIC_VIDEO_WORKSPACE", Path.cwd()))
    production_root = Path(
        os.getenv("TOPIC_VIDEO_PRODUCTIONS_DIR", workspace / "productions")
    ).expanduser().resolve()
    production_dir = (production_root / folder_name).resolve()
    if production_dir.parent != production_root:
        raise ValueError("Resolved production path escaped the productions directory")

    production_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, str] = {}
    for name in SUBDIRECTORIES:
        child = production_dir / name
        child.mkdir(exist_ok=True)
        paths[name] = str(child)

    manifest_path = production_dir / "production.json"
    created = False
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        existing_topic = str(manifest.get("topic", "")).strip()
        if existing_topic and existing_topic != topic:
            raise ValueError(
                f"Existing production topic mismatch: {existing_topic!r} != {topic!r}"
            )
    else:
        manifest = {
            "schema_version": 1,
            "topic": topic,
            "folder_name": folder_name,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "status": "initialized",
        }
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        created = True

    result = {
        "created": created,
        "topic": topic,
        "production_dir": str(production_dir),
        "manifest": str(manifest_path),
        "paths": paths,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
