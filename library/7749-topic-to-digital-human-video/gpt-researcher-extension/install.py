#!/usr/bin/env python3
"""Install the fast topic-video routes into a GPT Researcher checkout."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path


MARKER = "# topic-to-digital-human-video extension"
APP_ANCHOR = "app = FastAPI(lifespan=lifespan)"
APP_INTEGRATION = f"""{MARKER}
from server.topic_video_router import router as topic_video_router

app.include_router(topic_video_router)
"""
SERVER_FILES = ("fast_script.py", "script_package.py", "topic_video_router.py")
TEST_FILES = (
    "test_fast_script.py",
    "test_script_package.py",
    "test_topic_video_router.py",
)
BROKEN_TYPING_IMPORT = "from typing import Any, List, Dict"
FIXED_TYPING_IMPORT = "from typing import Any, Dict, List"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", type=Path, required=True, help="GPT Researcher checkout")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing")
    parser.add_argument("--with-tests", action="store_true", help="Copy extension tests")
    return parser.parse_args()


def install(target: Path, *, dry_run: bool, with_tests: bool) -> dict[str, object]:
    target = target.expanduser().resolve()
    app_path = target / "backend/server/app.py"
    pyproject_path = target / "pyproject.toml"
    if not app_path.is_file() or not pyproject_path.is_file():
        raise ValueError(f"Not a GPT Researcher checkout: {target}")

    source_root = Path(__file__).resolve().parent
    server_source = source_root / "server"
    app_text = app_path.read_text(encoding="utf-8")
    query_processing_path = target / "gpt_researcher/actions/query_processing.py"
    query_processing_text = query_processing_path.read_text(encoding="utf-8")
    typing_position = query_processing_text.find(BROKEN_TYPING_IMPORT)
    function_position = query_processing_text.find("def _normalize_sub_queries")
    compatibility_fix_required = (
        function_position >= 0 and typing_position > function_position
    )
    already_installed = MARKER in app_text
    if not already_installed and '"/api/script/package"' in app_text:
        raise ValueError(
            "The target already defines /api/script/package without this installer's marker. "
            "Review the existing customization instead of registering duplicate routes."
        )
    if not already_installed and APP_ANCHOR not in app_text:
        raise ValueError(
            "Could not find the supported FastAPI app anchor. "
            "Use the tested GPT Researcher revision or integrate the router manually."
        )

    planned_files = [str(target / "backend/server" / name) for name in SERVER_FILES]
    if with_tests:
        planned_files.extend(str(target / "tests" / name) for name in TEST_FILES)

    if not dry_run:
        for name in SERVER_FILES:
            shutil.copy2(server_source / name, target / "backend/server" / name)
        if with_tests:
            for name in TEST_FILES:
                shutil.copy2(source_root / "tests" / name, target / "tests" / name)
        if not already_installed:
            app_text = app_text.replace(
                APP_ANCHOR,
                f"{APP_ANCHOR}\n\n{APP_INTEGRATION.rstrip()}",
                1,
            )
            app_path.write_text(app_text, encoding="utf-8")
        if compatibility_fix_required:
            query_processing_text = query_processing_text.replace(
                "import json_repair\n",
                f"import json_repair\n{FIXED_TYPING_IMPORT}\n",
                1,
            )
            query_processing_text = query_processing_text.replace(
                f"\n{BROKEN_TYPING_IMPORT}\n",
                "\n",
                1,
            )
            query_processing_path.write_text(query_processing_text, encoding="utf-8")

    return {
        "ok": True,
        "target": str(target),
        "dry_run": dry_run,
        "already_installed": already_installed,
        "app_integration_required": not already_installed,
        "upstream_typing_compatibility_fix_required": compatibility_fix_required,
        "files": planned_files,
    }


def main() -> int:
    args = parse_args()
    result = install(args.target, dry_run=args.dry_run, with_tests=args.with_tests)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
