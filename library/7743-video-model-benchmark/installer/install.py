#!/usr/bin/env python3
"""Video Model Benchmark Skill installer.

Copies SKILL.md, references/, and IDE templates to target folders.
This package does not include a CLI, MCP server, hosted receiver, or SDK.

用法:
    python installer/install.py --ai claude
    python installer/install.py --ai cursor
    python installer/install.py --ai codex
    python installer/install.py --ai all
    python installer/install.py --ai claude --global
    python installer/install.py --uninstall --ai claude
"""

import argparse
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
TEMPLATES_DIR = PROJECT_ROOT / "templates"
ROOT_SKILL = PROJECT_ROOT / "SKILL.md"
REFERENCES_DIR = PROJECT_ROOT / "references"

PROJECT_TARGETS = {
    "claude": ".claude/skills/videomodelbenchmark",
    "cursor": ".cursor/commands",
    "codex": ".codex/skills/videomodelbenchmark",
    "windsurf": ".windsurf/workflows",
    "gemini": ".gemini/skills/videomodelbenchmark",
    "kiro": ".kiro/skills/videomodelbenchmark",
    "trae": ".trae/skills/videomodelbenchmark",
    "opencode": ".agents/skills/videomodelbenchmark",
    "antigravity": ".agent/skills/videomodelbenchmark",
}

GLOBAL_TARGETS = {
    "claude": Path.home() / ".claude" / "skills" / "videomodelbenchmark",
    "codex": Path.home() / ".codex" / "skills" / "videomodelbenchmark",
    "gemini": Path.home() / ".gemini" / "skills" / "videomodelbenchmark",
    "kiro": Path.home() / ".kiro" / "skills" / "videomodelbenchmark",
}


def _copy_skill_bundle(dest_skill_dir: Path) -> None:
    """Copy root SKILL.md and references/ into a skill directory."""
    if not ROOT_SKILL.is_file():
        raise FileNotFoundError(f"Missing {ROOT_SKILL}")
    dest_skill_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT_SKILL, dest_skill_dir / "SKILL.md")
    ref_dest = dest_skill_dir / "references"
    if ref_dest.exists():
        shutil.rmtree(ref_dest)
    if REFERENCES_DIR.is_dir():
        shutil.copytree(REFERENCES_DIR, ref_dest)


def install_platform(platform: str, global_install: bool = False, cwd: Path = None) -> None:
    if cwd is None:
        cwd = Path.cwd()

    if platform == "cursor":
        if global_install:
            print("Cursor installs only the command template to .cursor/commands/; --global ignored.")
        commands_dir = cwd / PROJECT_TARGETS["cursor"]
        commands_dir.mkdir(parents=True, exist_ok=True)
        template_dir = TEMPLATES_DIR / "cursor" / "commands"
        if template_dir.is_dir():
            for f in template_dir.glob("*.md"):
                shutil.copy2(f, commands_dir / f.name)
                print(f"  Copied: {f.name} -> {commands_dir}")
        else:
            print("  No cursor command templates, skipping")
        print(f"  Done: {platform}\n")
        return

    if global_install:
        target = GLOBAL_TARGETS.get(platform)
    else:
        rel = PROJECT_TARGETS.get(platform, f".{platform}/skills/videomodelbenchmark")
        target = cwd / rel

    if target is None:
        print(f"Unsupported platform: {platform}")
        return

    print(f"Installing for {platform} -> {target}")
    _copy_skill_bundle(target)

    nested = TEMPLATES_DIR / platform / "skills" / "videomodelbenchmark"
    if nested.is_dir():
        for f in nested.iterdir():
            if f.is_file() and f.name != "SKILL.md":
                shutil.copy2(f, target / f.name)
                print(f"  Copied template: {f.name}")
    else:
        print(f"  No extra template files for {platform}")

    print(f"  Done: {platform}\n")


def uninstall_platform(platform: str, global_install: bool = False, cwd: Path = None) -> None:
    if cwd is None:
        cwd = Path.cwd()

    if platform == "cursor":
        cmd_file = cwd / PROJECT_TARGETS["cursor"] / "videomodelbenchmark.md"
        if cmd_file.exists():
            cmd_file.unlink()
            print(f"Uninstalled cursor command: removed {cmd_file}")
        return

    if global_install:
        target = GLOBAL_TARGETS.get(platform)
    else:
        target = cwd / PROJECT_TARGETS.get(platform, f".{platform}/skills/videomodelbenchmark")

    if target and target.exists():
        shutil.rmtree(target)
        print(f"Uninstalled {platform}: removed {target}")
    else:
        print(f"Not installed: {platform}")


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="benchmark-installer",
        description="Video Model Benchmark Skill installer (skill-only public contract)",
    )
    parser.add_argument(
        "--ai",
        choices=[
            "claude",
            "cursor",
            "codex",
            "windsurf",
            "gemini",
            "kiro",
            "trae",
            "opencode",
            "antigravity",
            "all",
        ],
        required=True,
        help="目标 AI 工具",
    )
    parser.add_argument("--global", action="store_true", dest="global_install", help="全局安装（用户目录）")
    parser.add_argument("--uninstall", action="store_true", help="卸载")
    parser.add_argument("--path", type=Path, default=Path.cwd(), help="目标项目路径（默认当前目录）")

    args = parser.parse_args()

    platforms = [
        "claude",
        "cursor",
        "codex",
        "windsurf",
        "gemini",
        "kiro",
        "trae",
        "opencode",
        "antigravity",
    ]
    targets = platforms if args.ai == "all" else [args.ai]

    for platform in targets:
        if args.uninstall:
            uninstall_platform(platform, args.global_install, args.path)
        else:
            install_platform(platform, args.global_install, args.path)

    if not args.uninstall:
        print("Install complete!")
        print("Next: configure your host receiver and emit events following SKILL.md and references/event-schema.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
