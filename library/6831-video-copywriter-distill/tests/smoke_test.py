#!/usr/bin/env python3
"""Smoke test for the corpus preparation script."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "work" / "smoke-corpus.md"


def main() -> int:
    command = [
        sys.executable,
        str(ROOT / "scripts" / "prepare_corpus.py"),
        str(ROOT / "tests" / "fixtures"),
        "-o",
        str(OUTPUT),
    ]
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    if result.returncode != 0:
        print(result.stdout)
        print(result.stderr, file=sys.stderr)
        return result.returncode

    text = OUTPUT.read_text(encoding="utf-8")
    required = [
        "# Video Copywriting Corpus",
        "## Sample 1: sample-1.txt",
        "## Sample 2: sample-2.json",
        "repeatable workflow",
        "wrong first question",
    ]
    missing = [item for item in required if item not in text]
    if missing:
        print(f"Missing expected content: {missing}", file=sys.stderr)
        return 1

    extract_command = [
        sys.executable,
        str(ROOT / "scripts" / "extract_copy.py"),
        "--url",
        "https://example.com/video.mp4",
        "--mode",
        "parse",
    ]
    extract_result = subprocess.run(extract_command, cwd=ROOT, text=True, capture_output=True)
    if extract_result.returncode != 0:
        print(extract_result.stdout)
        print(extract_result.stderr, file=sys.stderr)
        return extract_result.returncode

    if "https://example.com/video.mp4" not in extract_result.stdout:
        print("Direct media URL parse did not include the source URL.", file=sys.stderr)
        return 1

    skill_text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    guardrails = [
        "full spoken-audio transcription",
        "Do not ask the user to paste transcripts before attempting bundled link extraction.",
        "For link-only inputs, run `scripts/extract_copy.py` first. Do not ask for pasted copy before this attempt.",
        "Do not treat `title`, `caption`, `description`, hashtags, series names, or platform labels as the extracted copy.",
        "A successful extract output must include a non-empty `corrected_transcript` or `transcript` field produced from the audio.",
        "Do not automatically retry with a larger Whisper model just because the first transcript has ASR noise.",
        "Do not run `--mode both` more than once for the same URL in one task unless the user explicitly asks for a higher-quality word-for-word transcript.",
    ]
    missing_guardrails = [item for item in guardrails if item not in skill_text]
    if missing_guardrails:
        print(f"Missing extraction guardrails: {missing_guardrails}", file=sys.stderr)
        return 1

    extract_script = (ROOT / "scripts" / "extract_copy.py").read_text(encoding="utf-8")
    script_guardrails = [
        "from parse_video_py.utils import extract_url",
        "url = extract_url(text)",
    ]
    missing_script_guardrails = [item for item in script_guardrails if item not in extract_script]
    if missing_script_guardrails:
        print(f"Missing script guardrails: {missing_script_guardrails}", file=sys.stderr)
        return 1

    print("Smoke test passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
