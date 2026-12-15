"""Copy the bundled Remotion starter and workflow scripts into a target directory."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, default=Path.cwd())
    parser.add_argument(
        "--force",
        action="store_true",
        help="Allow files in the bundled template to replace existing files.",
    )
    return parser.parse_args()


def copy_file(source: Path, destination: Path, force: bool) -> None:
    if destination.exists() and not force:
        raise FileExistsError(
            f"Refusing to replace {destination}. Re-run with --force only if replacement is intended."
        )
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def main() -> None:
    args = parse_args()
    skill_root = Path(__file__).resolve().parent.parent
    template_root = skill_root / "assets" / "remotion-template"
    target = args.target.resolve()

    if not template_root.is_dir():
        raise FileNotFoundError(f"Bundled Remotion template is missing: {template_root}")

    target.mkdir(parents=True, exist_ok=True)
    excluded = {"node_modules", ".venv", ".git", "out", "__pycache__"}
    for source in sorted(template_root.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(template_root)
        if any(part in excluded for part in relative.parts):
            continue
        copy_file(source, target / relative, args.force)

    project_scripts = target / "scripts"
    for source in sorted((skill_root / "scripts").glob("*.py")):
        if source.name == "bootstrap_project.py":
            continue
        copy_file(source, project_scripts / source.name, args.force)

    print(f"Created the Remotion starter in {target}")
    print("Next: npm install")
    print("Then: python scripts/doctor.py --project .")


if __name__ == "__main__":
    main()
