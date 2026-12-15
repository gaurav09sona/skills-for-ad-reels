#!/usr/bin/env python3
"""Validate the mechanical constraints of a generated storyboard."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


GROUP_PATTERN = re.compile(r"【第(?P<number>\d+)组｜(?P<start>\d+)-(?P<end>\d+)秒】【(?P<duration>\d+)秒】")
SHOT_PATTERN = re.compile(r"【镜头(?P<number>\d+)】\|\s*时长：(?P<duration>\d+)秒(?P<exception>（例外：(穿越机视角|一镜到底)）)?")
ASPECT_PATTERN = re.compile(r"画面比例：(竖版 9:16|横版 16:9)")
REQUIRED_FIELDS = ("【场景锚点卡】", "【全局视觉圣经】", "【空间构图与人物位置】")


@dataclass
class Group:
    number: int
    start: int
    end: int
    duration: int
    body: str


def parse_groups(content: str) -> list[Group]:
    matches = list(GROUP_PATTERN.finditer(content))
    groups: list[Group] = []
    for index, match in enumerate(matches):
        body_end = matches[index + 1].start() if index + 1 < len(matches) else content.find("_::~OUTPUT_END::~_", match.end())
        if body_end == -1:
            body_end = len(content)
        groups.append(
            Group(
                number=int(match["number"]),
                start=int(match["start"]),
                end=int(match["end"]),
                duration=int(match["duration"]),
                body=content[match.end() : body_end],
            )
        )
    return groups


def validate_shell(content: str, errors: list[str]) -> None:
    stripped = content.lstrip("\ufeff").strip()
    if not stripped.startswith("_::~OUTPUT_START::~_") or not stripped.endswith("_::~OUTPUT_END::~_"):
        errors.append("输出必须完整包含 _::~OUTPUT_START::~_ 与 _::~OUTPUT_END::~_ 外壳。")
        return
    body = stripped.removeprefix("_::~OUTPUT_START::~_").lstrip()
    first_line = body.splitlines()[0] if body else ""
    if not ASPECT_PATTERN.fullmatch(first_line):
        errors.append("输出开始标记后的第一行必须是合法画面比例。")


def validate_group(group: Group, expected_start: int, errors: list[str]) -> None:
    if group.number < 1:
        errors.append("分组编号必须从 1 开始。")
    if group.start != expected_start:
        errors.append(f"第 {group.number} 组开始时间为 {group.start} 秒，应为 {expected_start} 秒。")
    if group.end - group.start != group.duration:
        errors.append(f"第 {group.number} 组标题时长与起止时间不一致。")
    if group.duration > 15:
        errors.append(f"第 {group.number} 组为 {group.duration} 秒，超过 15 秒上限。")
    positions = [group.body.find(field) for field in REQUIRED_FIELDS]
    if any(position == -1 for position in positions):
        errors.append(f"第 {group.number} 组缺少场景锚点卡、视觉圣经或空间构图字段。")
    elif positions != sorted(positions):
        errors.append(f"第 {group.number} 组的场景字段顺序不正确。")

    shots = list(SHOT_PATTERN.finditer(group.body))
    if not shots:
        errors.append(f"第 {group.number} 组没有可识别的镜头时长。")
        return
    if [int(shot["number"]) for shot in shots] != list(range(1, len(shots) + 1)):
        errors.append(f"第 {group.number} 组的镜头编号必须从 1 连续编号。")
    total_duration = 0
    exception_count = 0
    for shot in shots:
        duration = int(shot["duration"])
        total_duration += duration
        if shot["exception"]:
            exception_count += 1
        elif duration > 4:
            errors.append(f"第 {group.number} 组镜头 {shot['number']} 超过 4 秒但未标注例外。")
    if exception_count > 1:
        errors.append(f"第 {group.number} 组使用了超过一个超时例外镜头。")
    if total_duration != group.duration:
        errors.append(f"第 {group.number} 组镜头累计为 {total_duration} 秒，与标题 {group.duration} 秒不一致。")


def validate(content: str) -> list[str]:
    errors: list[str] = []
    validate_shell(content, errors)
    groups = parse_groups(content)
    if not groups:
        errors.append("未找到任何合法分组标题。")
        return errors
    expected_start = 0
    for expected_number, group in enumerate(groups, start=1):
        if group.number != expected_number:
            errors.append(f"分组编号应为 {expected_number}，实际为 {group.number}。")
        validate_group(group, expected_start, errors)
        expected_start = group.end
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="校验分镜的格式和时长硬约束。")
    parser.add_argument("--file", required=True, help="UTF-8 storyboard file.")
    args = parser.parse_args()
    content = Path(args.file).read_text(encoding="utf-8")
    errors = validate(content)
    if errors:
        print("校验失败:")
        for error in errors:
            print(f"- {error}")
        return 1
    print("校验通过：输出外壳、字段顺序、镜头编号与时长均符合硬约束。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
