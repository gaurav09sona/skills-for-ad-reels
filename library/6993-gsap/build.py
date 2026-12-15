#!/usr/bin/env python3
"""
Build script for the GSAP Claude Skill.

Usage:
    python3 build.py              # builds gsap.skill in current directory
    python3 build.py --output /path/to/output.skill
    python3 build.py --verify     # verify the .skill file contents after build
"""

import zipfile
import os
import sys
import argparse
from pathlib import Path

SKILL_NAME = "gsap"
SKILL_DIR = "gsap-skill"
REQUIRED_FILES = [
    "SKILL.md",
    "references/plugins-deep.md",
]


def verify_skill_structure():
    """Check that all required files exist before building."""
    missing = []
    for f in REQUIRED_FILES:
        path = Path(SKILL_DIR) / f
        if not path.exists():
            missing.append(str(path))
    if missing:
        print("❌ Missing required files:")
        for f in missing:
            print(f"   - {f}")
        sys.exit(1)
    print(f"✅ All {len(REQUIRED_FILES)} required files found")


def build_skill(output_path: str, verify: bool = False):
    """Package the skill directory into a .skill zip file."""

    verify_skill_structure()

    total_lines = 0
    files_added = []

    with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(SKILL_DIR):
            # Skip hidden directories and __pycache__
            dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]

            for file in sorted(files):
                # Skip hidden files, .pyc, DS_Store
                if file.startswith(".") or file.endswith(".pyc") or file == "DS_Store":
                    continue

                filepath = Path(root) / file
                arcname = str(filepath)  # preserve gsap-skill/ prefix in archive

                zf.write(filepath, arcname)
                files_added.append(arcname)

                # Count lines for stats
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        lines = sum(1 for _ in f)
                    total_lines += lines
                    size_kb = filepath.stat().st_size / 1024
                    print(f"   ✓ {arcname} ({lines:,} lines, {size_kb:.1f}KB)")
                except (UnicodeDecodeError, PermissionError):
                    print(f"   ✓ {arcname} (binary)")

    # Final stats
    output_size_kb = os.path.getsize(output_path) / 1024
    print(f"\n📦 Built: {output_path}")
    print(f"   Files : {len(files_added)}")
    print(f"   Lines : {total_lines:,}")
    print(f"   Size  : {output_size_kb:.1f}KB")

    if verify:
        print("\n🔍 Verifying archive contents:")
        with zipfile.ZipFile(output_path, "r") as zf:
            for info in zf.infolist():
                print(f"   {info.filename} ({info.file_size / 1024:.1f}KB)")

    print("\n✅ Done! Install gsap.skill in Claude.ai → Settings → Skills")


def main():
    parser = argparse.ArgumentParser(description="Build the GSAP Claude Skill")
    parser.add_argument(
        "--output",
        default=f"{SKILL_NAME}.skill",
        help=f"Output path (default: {SKILL_NAME}.skill)",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Show archive contents after building",
    )
    args = parser.parse_args()

    # Make sure we're running from the repo root
    if not Path(SKILL_DIR).exists():
        print(f"❌ Directory '{SKILL_DIR}/' not found.")
        print(f"   Run this script from the repository root:")
        print(f"   cd gsap-skill-repo && python3 build.py")
        sys.exit(1)

    build_skill(args.output, args.verify)


if __name__ == "__main__":
    main()
