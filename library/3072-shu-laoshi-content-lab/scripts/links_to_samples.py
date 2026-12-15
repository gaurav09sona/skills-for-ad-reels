#!/usr/bin/env python3
"""Create or extend samples.csv from a plain text list of video links."""

from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path


FIELDS = [
    "id",
    "source_url",
    "title",
    "cover_text",
    "transcript",
    "likes",
    "comments",
    "shares",
    "saves",
    "published_at",
    "tags",
    "top_comments",
    "user_notes",
]


def read_links(path: Path) -> list[str]:
    links: list[str] = []
    seen: set[str] = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.search(r"https?://\S+", line)
        link = match.group(0).rstrip("，,。)") if match else line
        if link not in seen:
            seen.add(link)
            links.append(link)
    return links


def read_existing(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def next_id(index: int) -> str:
    return f"shu-{index:03d}"


def write_rows(path: Path, rows: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in FIELDS})


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("links", help="Text file with one video link per line.")
    parser.add_argument("--out", default="data/samples.csv", help="CSV file to create or extend.")
    parser.add_argument("--replace", action="store_true", help="Replace the output CSV instead of appending.")
    args = parser.parse_args()

    link_path = Path(args.links)
    output_path = Path(args.out)
    links = read_links(link_path)
    existing = [] if args.replace else read_existing(output_path)
    existing_urls = {row.get("source_url", "") for row in existing}

    rows = list(existing)
    next_index = len(rows) + 1
    for link in links:
        if link in existing_urls:
            continue
        rows.append(
            {
                "id": next_id(next_index),
                "source_url": link,
                "title": "",
                "cover_text": "",
                "transcript": "",
                "likes": "",
                "comments": "",
                "shares": "",
                "saves": "",
                "published_at": "",
                "tags": "",
                "top_comments": "",
                "user_notes": "link imported; needs extraction",
            }
        )
        next_index += 1

    write_rows(output_path, rows)
    print(f"Wrote {len(rows)} sample rows to {output_path}")


if __name__ == "__main__":
    main()
