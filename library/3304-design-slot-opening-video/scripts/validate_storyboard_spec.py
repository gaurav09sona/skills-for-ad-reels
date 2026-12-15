#!/usr/bin/env python3
"""Validate the deterministic format of a slot-opening storyboard Markdown file.

This script intentionally does not judge creativity, causality, or attention design.
Those remain semantic review tasks defined in SKILL.md.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path


PANEL_RE = re.compile(
    r"(?m)^\s*(?:#{1,6}\s*)?"
    r"(?P<panel>\d{2})\s*"
    r"[（(]\s*(?P<start>\d+(?:\.\d+)?)\s*"
    r"[–—-]\s*(?P<end>\d+(?:\.\d+)?)\s*s?\s*[）)]"
)

FINAL_STATE_RE = re.compile(
    r"slot|gameplay|hero|reel|盤面|盘面|遊戲啟動|游戏启动|轉輪|转轮",
    re.IGNORECASE,
)

ATTENTION_SLOT_RE = re.compile(
    r"(?m)^\s*(?:#{1,6}\s*)?(?:第一|第二|第三)注意力\s*[:：]?\s*$"
)


@dataclass
class Result:
    valid: bool
    panels_found: int
    errors: list[str]
    warnings: list[str]


def validate_text(text: str, duration: float = 6.0, panels: int = 12) -> Result:
    matches = list(PANEL_RE.finditer(text))
    errors: list[str] = []
    warnings: list[str] = []

    ids = [int(match.group("panel")) for match in matches]
    expected_ids = list(range(1, panels + 1))

    if len(matches) != panels:
        errors.append(f"Expected {panels} panels, found {len(matches)}.")

    if ids != expected_ids:
        errors.append(
            "Panel IDs must appear once in order as "
            f"01-{panels:02d}; found: " + ", ".join(f"{value:02d}" for value in ids)
        )

    step = duration / panels
    tolerance = 0.03
    previous_end: float | None = None

    for index, match in enumerate(matches):
        start = float(match.group("start"))
        end = float(match.group("end"))
        expected_start = index * step
        expected_end = (index + 1) * step

        if end <= start:
            errors.append(f"Panel {index + 1:02d} has a non-positive interval.")
        if abs(start - expected_start) > tolerance or abs(end - expected_end) > tolerance:
            errors.append(
                f"Panel {index + 1:02d} should cover "
                f"{expected_start:.1f}-{expected_end:.1f}s, found {start:g}-{end:g}s."
            )
        if previous_end is not None and abs(start - previous_end) > tolerance:
            errors.append(
                f"Timeline gap or overlap before panel {index + 1:02d}: "
                f"previous end {previous_end:g}s, next start {start:g}s."
            )
        previous_end = end

    if matches:
        final_start = matches[-1].start()
        final_section = text[final_start:]
        if not FINAL_STATE_RE.search(final_section):
            errors.append(
                "Final panel must mention a playable Slot/gameplay/hero/reel state."
            )

    attention_slots = ATTENTION_SLOT_RE.findall(text)
    if len(attention_slots) >= 2:
        warnings.append(
            "Detected fixed first/second/third-attention headings. "
            "Write the event naturally and summarize attention only afterward."
        )

    return Result(
        valid=not errors,
        panels_found=len(matches),
        errors=errors,
        warnings=warnings,
    )


def run_self_test() -> int:
    valid_parts = []
    for index in range(12):
        start = index * 0.5
        end = (index + 1) * 0.5
        suffix = " 遊戲啟動，Slot reels visible." if index == 11 else " causal action."
        valid_parts.append(f"## {index + 1:02d}（{start:.1f}–{end:.1f}s）\n{suffix}")
    valid_result = validate_text("\n\n".join(valid_parts))

    invalid_result = validate_text("## 01（0.0–0.5s）\nOnly one panel.")
    if not valid_result.valid or invalid_result.valid:
        print("Self-test failed.", file=sys.stderr)
        return 1
    print("Self-test passed.")
    return 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a 6-second, 12-panel slot-opening storyboard Markdown file."
    )
    parser.add_argument("path", nargs="?", type=Path, help="Storyboard Markdown path")
    parser.add_argument("--duration", type=float, default=6.0)
    parser.add_argument("--panels", type=int, default=12)
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--self-test", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.self_test:
        return run_self_test()
    if args.path is None:
        print("A storyboard path is required unless --self-test is used.", file=sys.stderr)
        return 2
    if not args.path.is_file():
        print(f"Storyboard file not found: {args.path}", file=sys.stderr)
        return 2

    text = args.path.read_text(encoding="utf-8-sig")
    result = validate_text(text, duration=args.duration, panels=args.panels)

    if args.as_json:
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result.valid else "FAIL"
        print(f"{status}: {result.panels_found} panels found")
        for warning in result.warnings:
            print(f"WARNING: {warning}")
        for error in result.errors:
            print(f"ERROR: {error}")

    return 0 if result.valid else 1


if __name__ == "__main__":
    raise SystemExit(main())

