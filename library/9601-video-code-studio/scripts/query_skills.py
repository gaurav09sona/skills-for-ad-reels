#!/usr/bin/env python3
"""
Local CLI query & filter helper for the video-code-studio skill catalog (662 video skills).
Zero external dependencies — runs with macOS/Linux system Python 3.
"""

import argparse
import json
import os
import sys
from collections import Counter

CATALOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "resources",
    "skills_catalog.json",
)


def fmt_stars(n: int) -> str:
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


def load_catalog():
    with open(CATALOG_PATH, encoding="utf-8") as f:
        return json.load(f)


def cmd_stats(cat):
    print(f"数据源: {cat['source_repo']} (快照: {cat['snapshot_date']})")
    print(f"总技能数: {cat['total_skills']} | 安全分布: {cat['security_summary']}")
    print("\n10 大分类统计:")
    for c in cat["categories"]:
        print(f"  {c['icon']} {c['id']:10s} | {c['zh']:10s} | {c['count']:3d} 个 | references/{c['file']}")
    langs = Counter(s["language"] for s in cat["skills"] if s.get("language") and s["language"] != "-")
    print("\n主要编程语言 Top 8:")
    for lang, cnt in langs.most_common(8):
        print(f"  {lang:16s}: {cnt}")


def filter_skills(cat, args):
    items = cat["skills"]
    if args.category:
        wanted = {c.strip().lower() for c in args.category.split(",")}
        items = [s for s in items if s["kind"].lower() in wanted]
    if args.safe_only:
        items = [s for s in items if s["security_grade"] == "safe"]
    if args.caution_only:
        items = [s for s in items if s["security_grade"] != "safe"]
    if args.min_stars > 0:
        items = [s for s in items if s["stars"] >= args.min_stars]
    if args.lang:
        lw = args.lang.lower()
        items = [s for s in items if lw in (s.get("language") or "").lower()]
    if args.tested:
        items = [s for s in items if s.get("tested")]
    if args.opus:
        items = [s for s in items if s.get("opus_showcase")]
    if args.query:
        tokens = [t.lower() for t in args.query.split() if t.strip()]
        def match(s):
            hay = " ".join([
                s.get("id", ""),
                s.get("description_zh", ""),
                s.get("description_en", ""),
                s.get("kind", ""),
                s.get("language", ""),
            ]).lower()
            return all(tok in hay for tok in tokens)
        items = [s for s in items if match(s)]
    return items


def print_results(items, total_matched, args):
    if args.format == "json":
        print(json.dumps({"matched": total_matched, "shown": len(items), "results": items}, ensure_ascii=False, indent=2))
        return

    print(f"共匹配 {total_matched} 个技能（展示前 {len(items)} 条，按 Star 降序）：\n")
    if args.format == "detail":
        for idx, s in enumerate(items, 1):
            grade = "SAFE" if s["security_grade"] == "safe" else "⚠️ CAUTION"
            extra = ""
            if s.get("benchmark"):
                b = s["benchmark"]
                extra = f"\n   实测: 耗时 {b['duration']} | 声音: {b['has_audio']} | 观感: {b['visual_verdict']}"
            print(f"{idx}. {s['id']} (★{fmt_stars(s['stars'])} | {s['kind']} | {s['language']} | {grade})")
            print(f"   URL: {s['url']}")
            print(f"   中文: {s['description_zh']}")
            if s.get("description_en"):
                print(f"   EN:  {s['description_en']}")
            if extra:
                print(extra)
            print()
        return

    # Compact markdown table output
    print("| # | 仓库 / Skill | 分类 | 星数 | 语言 | 安全 | 中文简介 |")
    print("|---:|---|:---:|---:|:---:|:---:|---|")
    for idx, s in enumerate(items, 1):
        grade = "SAFE" if s["security_grade"] == "safe" else "**CAUTION**"
        desc = (s.get("description_zh") or s.get("description_en") or "").replace("|", "\\|")
        print(f"| {idx} | [{s['id']}]({s['url']}) | `{s['kind']}` | {fmt_stars(s['stars'])} | {s['language']} | {grade} | {desc} |")


def main():
    p = argparse.ArgumentParser(description="检索 video-code-studio 全量 662 个 AI 视频技能库")
    p.add_argument("--stats", action="store_true", help="输出 10 大分类统计与语言分布")
    p.add_argument("-c", "--category", help="按分类过滤（逗号分隔），可选: general,promo,explainer,editing,shorts,avatar,story,motion,craft,music")
    p.add_argument("-q", "--query", help="关键词搜索（空格分隔多词为 AND 匹配，同时搜中英文简介与仓库名）")
    p.add_argument("--min-stars", type=int, default=0, help="最低 GitHub Star 过滤")
    p.add_argument("--lang", help="按编程语言过滤（如 TypeScript / Python / JavaScript）")
    p.add_argument("--safe-only", action="store_true", help="仅显示安全评级为 SAFE 的技能")
    p.add_argument("--caution-only", action="store_true", help="仅显示安全评级为 CAUTION 的技能")
    p.add_argument("--tested", action="store_true", help="仅显示 16 个端到端实测通过的技能")
    p.add_argument("--opus", action="store_true", help="仅显示 Claude Opus 5.5 标杆样片项目")
    p.add_argument("-n", "--limit", type=int, default=20, help="返回条数上限（默认 20，传 0 返回全部）")
    p.add_argument("--format", choices=["table", "detail", "json"], default="table", help="输出格式")
    args = p.parse_args()

    cat = load_catalog()
    if args.stats:
        cmd_stats(cat)
        return

    matched = filter_skills(cat, args)
    shown = matched if args.limit <= 0 else matched[: args.limit]
    print_results(shown, len(matched), args)


if __name__ == "__main__":
    main()
