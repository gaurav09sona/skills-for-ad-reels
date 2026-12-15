#!/usr/bin/env python3
"""
One-shot installer for the video-analyze Claude Code skill.

Usage:
    python install.py

What it does:
  1. Checks Python 3.9+
  2. Installs yt-dlp and ffmpeg/ffprobe if missing
       macOS  — auto-installs via Homebrew
       Windows — auto-installs via winget
       Linux   — prints exact commands (sudo required, so no auto-install)
  3. Copies skill files to ~/.claude/skills/video-analyze/ and patches script paths
  4. Scaffolds ~/.config/watch/.env for your optional Whisper API key
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


SKILL_NAME = "video-analyze"
REPO_ROOT = Path(__file__).parent.resolve()
REQUIRED_BINARIES = ["yt-dlp", "ffmpeg", "ffprobe"]
CONFIG_DIR = Path.home() / ".config" / "watch"
CONFIG_FILE = CONFIG_DIR / ".env"

ENV_TEMPLATE = """\
# video-analyze Whisper API configuration
#
# Whisper transcription is used when a video has no native captions.
# Groq is preferred — cheaper and faster than OpenAI.
#
# Get a Groq key:    https://console.groq.com/keys
# Get an OpenAI key: https://platform.openai.com/api-keys
#
# Leave both blank to skip transcription. The skill still works —
# videos with native captions get a full transcript. Videos without
# captions come back frames-only.

GROQ_API_KEY=
OPENAI_API_KEY=
"""


# ── Helpers ───────────────────────────────────────────────────────────────────

def step(n: int, msg: str) -> None:
    print(f"\nStep {n}: {msg}")


def ok(msg: str) -> None:
    print(f"  [ok]  {msg}")


def info(msg: str) -> None:
    print(f"        {msg}")


def warn(msg: str) -> None:
    print(f"  [!!]  {msg}")


def abort(msg: str) -> None:
    print(f"\n[FAILED] {msg}")
    sys.exit(1)


# ── Step 1: Python version ────────────────────────────────────────────────────

def check_python() -> None:
    step(1, "Checking Python version")
    if sys.version_info < (3, 9):
        abort(
            f"Python 3.9+ is required. You have {sys.version_info.major}.{sys.version_info.minor}.\n"
            "        Download the latest Python from https://python.org"
        )
    ok(f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")


# ── Step 2: Binary dependencies ───────────────────────────────────────────────

def _missing() -> list[str]:
    return [b for b in REQUIRED_BINARIES if not shutil.which(b)]


def install_binaries() -> None:
    step(2, "Checking dependencies (yt-dlp, ffmpeg, ffprobe)")

    missing = _missing()
    if not missing:
        ok("yt-dlp, ffmpeg, and ffprobe are already installed")
        return

    system = platform.system()

    if system == "Darwin":
        _install_macos(missing)
    elif system == "Windows":
        _install_windows(missing)
    else:
        _hint_linux(missing)


def _brew_packages(missing: list[str]) -> list[str]:
    pkgs: list[str] = []
    if any(b in missing for b in ("ffmpeg", "ffprobe")) and "ffmpeg" not in pkgs:
        pkgs.append("ffmpeg")
    if "yt-dlp" in missing:
        pkgs.append("yt-dlp")
    return pkgs


def _install_macos(missing: list[str]) -> None:
    if not shutil.which("brew"):
        abort(
            "Homebrew is not installed.\n"
            "        Install it from https://brew.sh then re-run this installer.\n"
            "        Or install dependencies manually:\n"
            "          brew install yt-dlp ffmpeg"
        )
    pkgs = _brew_packages(missing)
    info(f"Running: brew install {' '.join(pkgs)}")
    result = subprocess.run(["brew", "install"] + pkgs)
    if result.returncode != 0:
        abort("brew install failed. Check the output above and fix any errors, then re-run.")
    still = _missing()
    if still:
        abort(f"Still missing after install: {', '.join(still)}\nCheck that /usr/local/bin or /opt/homebrew/bin is on your PATH.")
    ok(f"Installed via Homebrew: {', '.join(pkgs)}")


def _install_windows(missing: list[str]) -> None:
    if not shutil.which("winget"):
        warn("winget is not available. Install dependencies manually:")
        if any(b in missing for b in ("ffmpeg", "ffprobe")):
            info("ffmpeg:  winget install Gyan.FFmpeg")
        if "yt-dlp" in missing:
            info("yt-dlp:  winget install yt-dlp.yt-dlp")
        info("Then restart your terminal and re-run: python install.py")
        sys.exit(2)

    errors: list[str] = []

    if any(b in missing for b in ("ffmpeg", "ffprobe")):
        info("Running: winget install Gyan.FFmpeg")
        r = subprocess.run(["winget", "install", "--silent", "Gyan.FFmpeg"])
        if r.returncode not in (0, -1978335189):  # -1978335189 = already installed
            errors.append("ffmpeg (winget install Gyan.FFmpeg failed)")

    if "yt-dlp" in missing:
        info("Running: winget install yt-dlp.yt-dlp")
        r = subprocess.run(["winget", "install", "--silent", "yt-dlp.yt-dlp"])
        if r.returncode not in (0, -1978335189):
            errors.append("yt-dlp (winget install yt-dlp.yt-dlp failed)")

    if errors:
        warn(f"winget install may have failed for: {', '.join(errors)}")
        warn("Try installing manually and restart your terminal, then re-run.")
    else:
        warn("Restart your terminal so the new binaries are on your PATH.")
        warn("Then re-run: python install.py  (to verify and finish setup)")
        ok("winget install completed")


def _hint_linux(missing: list[str]) -> None:
    print("\n  Auto-install is not supported on Linux (requires sudo).")
    print("  Install the missing dependencies manually, then re-run this script.\n")
    if any(b in missing for b in ("ffmpeg", "ffprobe")):
        print("  ffmpeg + ffprobe:")
        print("    sudo apt install ffmpeg          # Debian / Ubuntu")
        print("    sudo dnf install ffmpeg          # Fedora / RHEL")
    if "yt-dlp" in missing:
        print("  yt-dlp:")
        print("    pipx install yt-dlp              # recommended")
        print("    pip install --user yt-dlp        # fallback")
    print()
    sys.exit(2)


# ── Step 3: Install skill files ───────────────────────────────────────────────

def install_skill() -> Path:
    step(3, "Installing skill to ~/.claude/skills/video-analyze/")

    dest = Path.home() / ".claude" / "skills" / SKILL_NAME
    dest.mkdir(parents=True, exist_ok=True)

    scripts_dest = dest / "scripts"
    scripts_dest.mkdir(exist_ok=True)

    # Copy README
    readme = REPO_ROOT / "README.md"
    if readme.exists():
        shutil.copy2(readme, dest / "README.md")

    # Copy all pipeline scripts
    scripts_src = REPO_ROOT / "scripts"
    for script in scripts_src.glob("*.py"):
        shutil.copy2(script, scripts_dest / script.name)

    # Copy SKILL.md and replace the path placeholder with this machine's real path
    skill_src = REPO_ROOT / "SKILL.md"
    skill_text = skill_src.read_text(encoding="utf-8")
    skill_text = skill_text.replace("__SKILL_SCRIPTS_PATH__", str(scripts_dest))
    (dest / "SKILL.md").write_text(skill_text, encoding="utf-8")

    ok(f"Installed to: {dest}")
    return dest


# ── Step 4: Scaffold .env ─────────────────────────────────────────────────────

def scaffold_env() -> None:
    step(4, "Setting up Whisper API key config")

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    if CONFIG_FILE.exists():
        ok(f"Config already exists: {CONFIG_FILE}")
        return

    CONFIG_FILE.write_text(ENV_TEMPLATE, encoding="utf-8")
    try:
        CONFIG_FILE.chmod(0o600)
    except OSError:
        pass

    ok(f"Created: {CONFIG_FILE}")
    info("")
    info("Optional: add a Whisper key to enable transcription on videos without captions.")
    info(f"Open {CONFIG_FILE} and fill in one of:")
    info("  GROQ_API_KEY=your_key_here   (preferred — free tier at console.groq.com/keys)")
    info("  OPENAI_API_KEY=your_key_here (fallback  — platform.openai.com/api-keys)")


# ── Main ──────────────────────────────────────────────────────────────────────

def main() -> None:
    print()
    print("=" * 60)
    print("  video-analyze — Claude Code skill installer")
    print("=" * 60)

    check_python()
    install_binaries()
    install_skill()
    scaffold_env()

    print()
    print("=" * 60)
    print("  Done. The skill is installed and ready.")
    print()
    print("  Open Claude Code in any project and type:")
    print()
    print("    /video-analyze https://www.tiktok.com/@creator/video/...")
    print()
    print("  Or just /video-analyze and Claude will ask for the URL.")
    print("=" * 60)
    print()


if __name__ == "__main__":
    main()
