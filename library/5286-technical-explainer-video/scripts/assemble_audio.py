#!/usr/bin/env python3
"""Assemble scene audio files at explicit timeline offsets into a WAV master."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sample-rate", type=int, default=48000)
    parser.add_argument("--channels", type=int, default=2)
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg must be available on PATH")
    if not args.manifest.is_file():
        raise SystemExit(f"manifest not found: {args.manifest}")

    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        raise SystemExit("manifest must contain a non-empty 'entries' list")

    inputs: list[str] = []
    filters: list[str] = []
    labels: list[str] = []
    base = args.manifest.parent
    for index, entry in enumerate(entries):
        if not isinstance(entry, dict) or "path" not in entry or "start" not in entry:
            raise SystemExit(f"invalid entry at index {index}")
        source = Path(entry["path"])
        if not source.is_absolute():
            source = (base / source).resolve()
        if not source.is_file():
            raise SystemExit(f"audio not found: {source}")
        start = float(entry["start"])
        if start < 0:
            raise SystemExit(f"negative start time at index {index}")
        inputs.extend(["-i", str(source)])
        label = f"a{index}"
        filters.append(f"[{index}:a]adelay={round(start * 1000)}:all=1[{label}]")
        labels.append(f"[{label}]")

    mix = (
        "".join(labels)
        + f"amix=inputs={len(labels)}:duration=longest:normalize=0,"
        + f"aresample={args.sample_rate},alimiter=limit=0.95[out]"
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "warning",
            *inputs,
            "-filter_complex",
            ";".join(filters + [mix]),
            "-map",
            "[out]",
            "-ar",
            str(args.sample_rate),
            "-ac",
            str(args.channels),
            "-c:a",
            "pcm_s16le",
            str(args.output),
        ],
        check=True,
    )
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
