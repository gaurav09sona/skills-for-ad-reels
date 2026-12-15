#!/usr/bin/env python3
"""Run dependency-free structural checks for this skill repository."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "SKILL.md",
    "agents/openai.yaml",
    "references/source-analysis.md",
    "references/story-and-scene-design.md",
    "references/teacherly-narration.md",
    "references/local-tts.md",
    "references/audio-visual-sync.md",
    "references/layout-and-collision.md",
    "references/production-and-qa.md",
    "references/rendering-and-release.md",
    "scripts/manim_layout.py",
    "scripts/assemble_audio.py",
    "scripts/make_contact_sheet.py",
    "scripts/validate_video.py",
    "scripts/verify_release.py",
    "scripts/setup_local_tts.py",
    "scripts/synthesize_local_tts.py",
    "scripts/build_synced_narration.py",
    "scripts/make_sync_review.py",
]


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)


def main() -> int:
    errors = 0
    for relative in REQUIRED:
        if not (ROOT / relative).is_file():
            fail(f"missing required file: {relative}")
            errors += 1

    skill_path = ROOT / "SKILL.md"
    if skill_path.is_file():
        text = skill_path.read_text(encoding="utf-8")
        frontmatter = re.match(r"\A---\n(?P<body>.*?)\n---\n", text, flags=re.DOTALL)
        if not frontmatter:
            fail("SKILL.md is missing YAML frontmatter")
            errors += 1
        else:
            body = frontmatter.group("body")
            name = re.search(r"^name:\s*([^\n]+)$", body, flags=re.MULTILINE)
            description = re.search(r"^description:\s*([^\n]+)$", body, flags=re.MULTILINE)
            if not name or name.group(1).strip() != ROOT.name:
                fail(f"frontmatter name must be {ROOT.name!r}")
                errors += 1
            if not description or not description.group(1).strip():
                fail("frontmatter description is required")
                errors += 1

        for target in re.findall(r"\]\((references/[^)]+|scripts/[^)]+)\)", text):
            if not (ROOT / target).is_file():
                fail(f"SKILL.md links to missing file: {target}")
                errors += 1

    forbidden = ["__pycache__", ".DS_Store"]
    for path in ROOT.rglob("*"):
        if any(part in forbidden for part in path.parts):
            fail(f"generated file should not be committed: {path.relative_to(ROOT)}")
            errors += 1

    if errors:
        return 1
    print("Skill package structure is valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
