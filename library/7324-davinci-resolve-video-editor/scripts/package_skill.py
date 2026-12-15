#!/usr/bin/env python3
"""Package a validated skill folder into a portable ZIP archive."""

from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path


EXCLUDED_PARTS = {"__pycache__", ".git", ".pytest_cache", ".mypy_cache"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".tmp"}


def validate_skill(skill_dir: Path) -> None:
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.exists():
        raise ValueError("SKILL.md is missing")
    text = skill_file.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
    if not match:
        raise ValueError("SKILL.md frontmatter is invalid")
    frontmatter = match.group(1)
    name_match = re.search(r"^name:\s*([^\n]+)$", frontmatter, flags=re.MULTILINE)
    description_match = re.search(r"^description:\s*([^\n]+)$", frontmatter, flags=re.MULTILINE)
    if not name_match or not description_match:
        raise ValueError("SKILL.md requires name and description")
    name = name_match.group(1).strip()
    if name != skill_dir.name:
        raise ValueError(f"Skill name {name!r} does not match folder {skill_dir.name!r}")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name):
        raise ValueError(f"Invalid skill name: {name}")


def include(path: Path) -> bool:
    if any(part in EXCLUDED_PARTS for part in path.parts):
        return False
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    return path.name not in {".DS_Store", "Thumbs.db"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    skill_dir = args.skill_dir.expanduser().resolve()
    validate_skill(skill_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with zipfile.ZipFile(args.out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted(skill_dir.rglob("*")):
            if not path.is_file() or not include(path.relative_to(skill_dir)):
                continue
            archive.write(path, Path(skill_dir.name) / path.relative_to(skill_dir))
            count += 1
    print(f"Packaged {count} files: {args.out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
