#!/usr/bin/env python3
"""Read-only preflight check for the local topic-to-video stack."""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import urllib.error
import urllib.request
from pathlib import Path


REQUIRED_COMMANDS = ("uv", "ffmpeg", "ffprobe", "node", "npm")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--workspace",
        type=Path,
        help="Workspace root; defaults to TOPIC_VIDEO_WORKSPACE or the current directory",
    )
    parser.add_argument("--research-dir", type=Path)
    parser.add_argument("--qwen-dir", type=Path)
    parser.add_argument("--remotion-dir", type=Path)
    parser.add_argument(
        "--api-base",
        default=os.getenv("TOPIC_VIDEO_RESEARCH_API", "http://127.0.0.1:8000"),
    )
    parser.add_argument("--timeout", type=float, default=3.0)
    return parser.parse_args()


def api_status(base: str, timeout: float) -> dict[str, object]:
    url = base.rstrip("/") + "/openapi.json"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            payload = json.load(response)
        paths = payload.get("paths", {}) if isinstance(payload, dict) else {}
        found = "/api/script/package" in paths
        return {"ok": found, "url": url, "script_package_route": found}
    except (OSError, ValueError, urllib.error.URLError) as exc:
        return {"ok": False, "url": url, "error": str(exc)}


def main() -> int:
    args = parse_args()
    workspace = (
        args.workspace or Path(os.getenv("TOPIC_VIDEO_WORKSPACE", Path.cwd()))
    ).expanduser().resolve()
    research_dir = (
        args.research_dir
        or Path(os.getenv("GPT_RESEARCHER_DIR", workspace / "gpt-researcher"))
    ).expanduser().resolve()
    qwen_dir = (
        args.qwen_dir
        or Path(
            os.getenv(
                "QWEN_TTS_PROJECT_DIR",
                workspace / "digital-human/qwen3-tts-pilot",
            )
        )
    ).expanduser().resolve()
    remotion_dir = (
        args.remotion_dir
        or Path(
            os.getenv(
                "REMOTION_CAPTION_PROJECT_DIR",
                workspace / "digital-human/caption-pipeline",
            )
        )
    ).expanduser().resolve()

    voice_reference = Path(
        os.getenv(
            "TOPIC_VIDEO_VOICE_REFERENCE",
            qwen_dir / "inputs/reference/reference.wav",
        )
    ).expanduser()
    voice_transcript = Path(
        os.getenv(
            "TOPIC_VIDEO_VOICE_TRANSCRIPT",
            qwen_dir / "inputs/reference/reference.txt",
        )
    ).expanduser()
    presenter = Path(
        os.getenv(
            "TOPIC_VIDEO_PRESENTER_IMAGE",
            qwen_dir / "inputs/avatar/portrait.png",
        )
    ).expanduser()
    paths = {
        "research_api": research_dir / "backend/server/app.py",
        "research_server": research_dir / "backend/run_server.py",
        "voice_script": qwen_dir / "scripts/generate_voiceover.py",
        "asr_script": qwen_dir / "scripts/verify_transcript.py",
        "heygen_script": qwen_dir / "scripts/generate_heygen_preview.py",
        "voice_reference": voice_reference,
        "voice_transcript": voice_transcript,
        "presenter": presenter,
        "remotion_package": remotion_dir / "package.json",
    }

    file_results = {
        name: {"ok": path.is_file(), "path": str(path)} for name, path in paths.items()
    }
    command_results = {
        name: {"ok": shutil.which(name) is not None, "path": shutil.which(name)}
        for name in REQUIRED_COMMANDS
    }
    api_result = api_status(args.api_base, args.timeout)
    research_files_ok = all(
        file_results[name]["ok"] for name in ("research_api", "research_server")
    )
    all_files_ok = all(item["ok"] for item in file_results.values())
    all_commands_ok = all(item["ok"] for item in command_results.values())

    if not research_files_ok:
        prerequisite = {
            "state": "install_required",
            "message": (
                "Install the customized GPT Researcher service with the "
                "/api/script/package endpoint before producing a topic video."
            ),
        }
    elif not all_commands_ok:
        prerequisite = {
            "state": "dependencies_missing",
            "message": "Install the missing command-line dependencies listed above.",
        }
    elif not all_files_ok:
        prerequisite = {
            "state": "stack_restore_required",
            "message": "Restore the missing Qwen, HeyGen, or Remotion files listed above.",
        }
    elif api_result.get("error"):
        prerequisite = {
            "state": "service_start_required",
            "message": "GPT Researcher is installed but its local API is not reachable.",
            "command": (
                f"cd {shlex.quote(str(research_dir))} && uv run python backend/run_server.py"
            ),
        }
    elif not api_result.get("script_package_route"):
        prerequisite = {
            "state": "custom_api_required",
            "message": (
                "The running API lacks /api/script/package; update or restore the "
                "customized GPT Researcher backend."
            ),
        }
    else:
        prerequisite = {
            "state": "ready",
            "message": "The local topic-to-video stack is ready.",
        }

    ok = (
        all_files_ok
        and all_commands_ok
        and bool(api_result.get("ok"))
    )

    result = {
        "ok": ok,
        "workspace": str(workspace),
        "files": file_results,
        "commands": command_results,
        "research_api": api_result,
        "prerequisite": prerequisite,
        "optional": {
            "heygen_env_exists": (
                qwen_dir / ".env"
            ).is_file(),
            "heygen_registry_exists": (
                qwen_dir / "work/heygen-assets.json"
            ).is_file(),
        },
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
