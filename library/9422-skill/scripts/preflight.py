#!/usr/bin/env python3
"""Check local dependencies and ElevenLabs configuration without exposing secrets."""

import argparse
import json
import os
import shutil
from pathlib import Path


def env_has_key(project: Path) -> bool:
    if os.environ.get("ELEVENLABS_API_KEY"):
        return True
    env_file = project / ".env"
    if not env_file.exists():
        return False
    for raw in env_file.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and line.startswith("ELEVENLABS_API_KEY="):
            return bool(line.split("=", 1)[1].strip().strip("\"'"))
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--strict", action="store_true", help="also require ElevenLabs credentials")
    args = parser.parse_args()
    tools = {name: bool(shutil.which(name)) for name in ("node", "npm", "ffmpeg", "ffprobe")}
    result = {
        "project": str(args.project.resolve()),
        "tools": tools,
        "elevenlabsConfigured": env_has_key(args.project),
    }
    missing = [name for name, available in tools.items() if not available]
    result["readyForRender"] = not missing
    result["readyForVoice"] = not missing and result["elevenlabsConfigured"]
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("Dependencies: " + ("ready" if not missing else "missing " + ", ".join(missing)))
        print("ElevenLabs: " + ("configured" if result["elevenlabsConfigured"] else "not configured (add ELEVENLABS_API_KEY to project .env)"))
    raise SystemExit(1 if missing or (args.strict and not result["elevenlabsConfigured"]) else 0)


if __name__ == "__main__":
    main()
