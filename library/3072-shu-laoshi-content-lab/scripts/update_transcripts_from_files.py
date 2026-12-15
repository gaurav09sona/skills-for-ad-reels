#!/usr/bin/env python3
"""Fill samples.csv transcript fields from transcript text files."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


def video_id(url: str) -> str:
    match = re.search(r"/(?:video|note)/(\d+)", url or "")
    return match.group(1) if match else ""


def plain_text(text: str) -> str:
    lines = []
    for line in text.splitlines():
        line = re.sub(r"^\[[^\]]+\]\s*", "", line).strip()
        if line:
            lines.append(line)
    return " ".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path", help="samples.csv path.")
    parser.add_argument("--transcripts-dir", default="transcripts")
    parser.add_argument("--suffix", default=".small.txt")
    args = parser.parse_args()

    csv_path = Path(args.csv_path)
    transcript_dir = Path(args.transcripts_dir)
    rows = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = reader.fieldnames or []
        for row in reader:
            vid = video_id(row.get("source_url", ""))
            path = transcript_dir / f"{vid}{args.suffix}"
            if vid and path.exists():
                row["transcript"] = plain_text(path.read_text(encoding="utf-8"))
                notes = row.get("user_notes", "")
                if "asr_transcript=" not in notes:
                    row["user_notes"] = (notes + "; " if notes else "") + f"asr_transcript={path.name}"
            rows.append(row)

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Updated {csv_path}")


if __name__ == "__main__":
    main()
