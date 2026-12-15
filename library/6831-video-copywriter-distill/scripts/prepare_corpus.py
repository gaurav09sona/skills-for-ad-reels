#!/usr/bin/env python3
"""Merge transcript files into a single Markdown corpus for analysis."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


SUPPORTED_SUFFIXES = {".txt", ".md", ".json"}


def read_sample(path: Path) -> str:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            for key in ("corrected_transcript", "transcript", "text", "content"):
                value = data.get(key)
                if isinstance(value, str) and value.strip():
                    return value.strip()
            return json.dumps(data, ensure_ascii=False, indent=2)
        return json.dumps(data, ensure_ascii=False, indent=2)
    return path.read_text(encoding="utf-8").strip()


def collect_files(input_dir: Path) -> list[Path]:
    return sorted(
        path
        for path in input_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Merge .txt, .md, and .json transcripts into a Markdown corpus."
    )
    parser.add_argument("input_dir", type=Path, help="Directory containing transcript files.")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("corpus.md"),
        help="Output Markdown file path. Defaults to corpus.md.",
    )
    args = parser.parse_args()

    input_dir = args.input_dir.resolve()
    if not input_dir.exists() or not input_dir.is_dir():
        raise SystemExit(f"Input directory does not exist: {input_dir}")

    files = collect_files(input_dir)
    if not files:
        raise SystemExit(f"No supported files found in: {input_dir}")

    sections = ["# Video Copywriting Corpus", ""]
    for index, path in enumerate(files, start=1):
        text = read_sample(path)
        if not text:
            continue
        sections.extend(
            [
                f"## Sample {index}: {path.name}",
                "",
                f"Source file: `{path}`",
                "",
                text,
                "",
            ]
        )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text("\n".join(sections).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote {args.output} with {len(files)} sample file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
