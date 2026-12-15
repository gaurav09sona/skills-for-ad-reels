#!/usr/bin/env python3
"""Analyze collected short-video samples and emit a Markdown summary."""

from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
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

TOPIC_HINTS = {
    "counterintuitive": ["不是", "反而", "其实", "真正", "误会", "以为", "看不起"],
    "hidden_cost": ["成本", "代价", "贵", "便宜", "浪费", "亏"],
    "product_personality": ["商品", "产品", "说话", "像个人", "人格", "品牌"],
    "copywriting": ["文案", "标题", "句子", "表达", "文字", "命名"],
    "creator_business": ["创业", "个体", "工作室", "老板", "生意", "赚钱"],
    "marketing_thinking": ["营销", "定位", "用户", "转化", "传播", "流量"],
}


def normalize_int(value: Any) -> int:
    if value is None:
        return 0
    text = str(value).strip().lower().replace(",", "")
    if not text:
        return 0
    multiplier = 1
    if text.endswith("w") or text.endswith("万"):
        multiplier = 10000
        text = text[:-1]
    elif text.endswith("k"):
        multiplier = 1000
        text = text[:-1]
    try:
        return int(float(text) * multiplier)
    except ValueError:
        return 0


def split_tags(value: Any) -> list[str]:
    if isinstance(value, list):
        raw = value
    else:
        raw = re.split(r"[,，#\s]+", str(value or ""))
    return [item.strip() for item in raw if item and item.strip()]


def read_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return [dict(row) for row in csv.DictReader(handle)]


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def read_markdown(path: Path) -> list[dict[str, Any]]:
    text = path.read_text(encoding="utf-8")
    blocks = [block.strip() for block in re.split(r"\n-{3,}\n|\n#{2,}\s+", text) if block.strip()]
    rows = []
    for index, block in enumerate(blocks, start=1):
        first_line = block.splitlines()[0].strip()
        rows.append(
            {
                "id": f"md-{index:03d}",
                "title": first_line[:80],
                "transcript": block,
                "tags": "",
                "user_notes": "",
            }
        )
    return rows


def read_samples(path: Path) -> list[dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return read_csv(path)
    if suffix == ".jsonl":
        return read_jsonl(path)
    if suffix in {".md", ".markdown", ".txt"}:
        return read_markdown(path)
    raise SystemExit(f"Unsupported input type: {path.suffix}")


def classify(row: dict[str, Any]) -> list[str]:
    text = " ".join(
        str(row.get(key, ""))
        for key in ("title", "cover_text", "transcript", "tags", "top_comments", "user_notes")
    )
    labels = []
    for label, hints in TOPIC_HINTS.items():
        if any(hint in text for hint in hints):
            labels.append(label)
    return labels or ["unclassified"]


def first_sentence(text: str, limit: int = 80) -> str:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    if not cleaned:
        return ""
    match = re.split(r"[。！？!?；;]\s*", cleaned, maxsplit=1)[0]
    return match[:limit]


def engagement(row: dict[str, Any]) -> int:
    return (
        normalize_int(row.get("likes"))
        + normalize_int(row.get("comments")) * 3
        + normalize_int(row.get("shares")) * 4
        + normalize_int(row.get("saves")) * 5
    )


def write_template(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerow(
            {
                "id": "shu-001",
                "source_url": "",
                "title": "",
                "cover_text": "",
                "transcript": "",
                "likes": "",
                "comments": "",
                "shares": "",
                "saves": "",
                "published_at": "",
                "tags": "文案,营销思维",
                "top_comments": "",
                "user_notes": "",
            }
        )


def render_report(rows: list[dict[str, Any]]) -> str:
    tag_counter: Counter[str] = Counter()
    label_counter: Counter[str] = Counter()
    hooks: list[str] = []
    enriched = []

    for row in rows:
        tags = split_tags(row.get("tags"))
        labels = classify(row)
        tag_counter.update(tags)
        label_counter.update(labels)
        hook = first_sentence(str(row.get("cover_text") or row.get("transcript") or row.get("title") or ""))
        if hook:
            hooks.append(hook)
        enriched.append((engagement(row), row, labels, hook))

    enriched.sort(key=lambda item: item[0], reverse=True)

    lines = [
        "# Sample Analysis",
        "",
        f"- Samples: {len(rows)}",
        f"- Classified patterns: {', '.join(f'{k}({v})' for k, v in label_counter.most_common()) or 'none'}",
        f"- Frequent tags: {', '.join(f'{k}({v})' for k, v in tag_counter.most_common(12)) or 'none'}",
        "",
        "## High-Signal Samples",
        "",
    ]

    for score, row, labels, hook in enriched[:12]:
        lines.extend(
            [
                f"### {row.get('id') or row.get('title') or 'sample'}",
                "",
                f"- Title: {row.get('title', '')}",
                f"- Score: {score}",
                f"- Labels: {', '.join(labels)}",
                f"- Hook candidate: {hook}",
                f"- Tags: {', '.join(split_tags(row.get('tags')))}",
                f"- Notes: {row.get('user_notes', '')}",
                "",
            ]
        )

    lines.extend(["## Hook Bank", ""])
    for hook in hooks[:30]:
        lines.append(f"- {hook}")

    lines.extend(
        [
            "",
            "## Next Distillation Questions",
            "",
            "- Which labels dominate high-engagement samples?",
            "- Which hooks create conflict without needing context?",
            "- Which samples show reusable method rather than creator-specific personality?",
            "- Which topics connect naturally to the user's offer or account positioning?",
        ]
    )

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="CSV, JSONL, Markdown, or text sample file.")
    parser.add_argument("--out", default="reports/sample-analysis.md", help="Markdown report path.")
    parser.add_argument("--init-csv", help="Create an empty sample CSV template and exit.")
    args = parser.parse_args()

    if args.init_csv:
        write_template(Path(args.init_csv))
        return

    if not args.input:
        parser.error("input is required unless --init-csv is used")

    rows = read_samples(Path(args.input))
    output = Path(args.out)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(render_report(rows), encoding="utf-8")


if __name__ == "__main__":
    main()
