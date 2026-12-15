#!/usr/bin/env python3
"""Select representative homepage candidates and write sample CSV rows."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any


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

CATEGORY_HINTS = {
    "foundation": ["三招", "情绪", "故事", "倒", "第一性原理", "形容词", "防御战"],
    "premium": ["高端", "高级", "克制", "不直说", "性价比"],
    "product": ["产品", "商品", "卖点", "代言人", "优势", "净水器", "空调", "牙刷"],
    "business": ["赚钱", "利润", "乙方", "创业", "卖货", "生意"],
    "language": ["贬义词", "人话", "小话", "明朗", "乖", "情诗"],
    "case": ["vivo", "今麦郎", "米家", "谷雨", "海尔", "SKG", "胡歌", "鲁豫", "史密斯"],
}


def parse_count(text: str) -> int:
    match = re.search(r"(?:置顶\s*)?([0-9]+(?:\.[0-9]+)?)(万)?", text)
    if not match:
        return 0
    value = float(match.group(1))
    if match.group(2):
        value *= 10000
    return int(value)


def split_tags(title: str) -> tuple[str, str]:
    parts = re.split(r"\s*#", title)
    cover = parts[0].strip()
    tags = [part.strip() for part in parts[1:] if part.strip()]
    return cover, ",".join(tags)


def categories_for(title: str) -> list[str]:
    labels = []
    for label, hints in CATEGORY_HINTS.items():
        if any(hint.lower() in title.lower() for hint in hints):
            labels.append(label)
    return labels or ["general"]


def select(rows: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
    clean = []
    for row in rows:
        title = str(row.get("title") or "").strip()
        if not title:
            continue
        score = parse_count(str(row.get("text") or ""))
        cats = categories_for(title)
        clean.append({**row, "score": score, "categories": cats})

    clean.sort(key=lambda row: row["score"], reverse=True)

    chosen = []
    seen: set[str] = set()

    # Anchor samples: highest signal regardless of category.
    for row in clean[:8]:
        href = row["href"]
        if href not in seen:
            chosen.append(row)
            seen.add(href)

    # Coverage samples: make sure important content types appear.
    for category in CATEGORY_HINTS:
        options = [row for row in clean if category in row["categories"] and row["href"] not in seen]
        if options:
            chosen.append(options[0])
            seen.add(options[0]["href"])

    # Fill with remaining high-signal samples.
    for row in clean:
        if len(chosen) >= limit:
            break
        if row["href"] not in seen:
            chosen.append(row)
            seen.add(row["href"])

    return chosen[:limit]


def to_sample(row: dict[str, Any], index: int) -> dict[str, str]:
    title = re.sub(r"\s+", " ", str(row["title"])).strip()
    cover, tags = split_tags(title)
    notes = [
        "selected from logged-in homepage grid",
        f"homepage_visible_count={row['score']}",
        f"categories={','.join(row['categories'])}",
    ]
    return {
        "id": f"shu-{index:03d}",
        "source_url": str(row["href"]),
        "title": title,
        "cover_text": cover,
        "transcript": "",
        "likes": str(row["score"]),
        "comments": "",
        "shares": "",
        "saves": "",
        "published_at": "",
        "tags": tags,
        "top_comments": "",
        "user_notes": "; ".join(notes),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="homepage-candidates.json from browser extraction.")
    parser.add_argument("--out", default="data/samples.csv")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()

    rows = json.loads(Path(args.input).read_text(encoding="utf-8"))
    chosen = select(rows, args.limit)
    samples = [to_sample(row, i) for i, row in enumerate(chosen, start=1)]

    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(samples)

    print(f"Wrote {len(samples)} selected samples to {output}")


if __name__ == "__main__":
    main()
