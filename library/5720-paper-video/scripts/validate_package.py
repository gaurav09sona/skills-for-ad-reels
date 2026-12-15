#!/usr/bin/env python3
"""Validate a paper-sculpture story video Markdown production package."""

import re
import sys
from pathlib import Path


REQUIRED_SECTIONS = [
    "项目总览", "核心表达与故事链", "完整配音稿", "连续视觉规则",
    "角色与复用素材总表", "逐幕制作方案", "统一声音设计",
    "素材生成整理清单", "素材覆盖核验表", "发布前核验",
]
H3_FIELDS = [
    "subject_definitions:", "summary:", "retention_analysis:",
    "detailed_description:", "overall_soundscape:", "non_diegetic_music:",
]
PLACEHOLDERS = [r"\bTODO\b", r"\bTBD\b", r"待补", r"\{\{", r"\[生成槽位"]
BANNED_H3_NOTES = ["对应配音", "旁白讲到", "旁白说到", "语音稿说到"]
SCENE_RE = re.compile(
    r"^###\s*第(\d+)幕[^\n]*?Ref2VA[^\n]*?[｜|]\s*(\d+(?:\.\d+)?)秒\s*$",
    re.MULTILINE,
)


def code_blocks(text: str):
    return re.findall(r"```(?:text)?\s*\n(.*?)```", text, re.DOTALL)


def validate(text: str):
    errors = []
    for section in REQUIRED_SECTIONS:
        if section not in text:
            errors.append(f"缺少必备章节：{section}")

    for pattern in PLACEHOLDERS:
        if re.search(pattern, text, re.IGNORECASE):
            errors.append(f"存在未替换占位内容：{pattern}")

    if text.count("```") % 2:
        errors.append("代码围栏未闭合")

    matches = list(SCENE_RE.finditer(text))
    if not 4 <= len(matches) <= 6:
        errors.append(f"场景数应为4–6幕，当前识别到{len(matches)}幕")

    for index, match in enumerate(matches):
        number = match.group(1)
        seconds = float(match.group(2))
        if not 4 <= seconds <= 10:
            errors.append(f"第{number}幕时长{seconds:g}秒，不在4–10秒内")

        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        block = text[match.start():end]
        for label in [
            "叙事任务", "对应配音", "初始画面", "结束画面", "上传参考图",
            "动作与镜头", "背景板生成提示词", "元素板生成提示词",
            "H3 Ref2VA生成提示词", "本幕声音",
        ]:
            if label not in block:
                errors.append(f"第{number}幕缺少：{label}")

        if "#00FF00" not in block:
            errors.append(f"第{number}幕元素提示词缺少#00FF00纯绿底")
        if not re.search(r"厚白纸边|厚白边", block):
            errors.append(f"第{number}幕元素提示词缺少厚白纸边")
        if not ("分离" in block and "不接触" in block and "不遮挡" in block):
            errors.append(f"第{number}幕元素提示词缺少分离/不接触/不遮挡规则")

        h3_candidates = [item for item in code_blocks(block) if "subject_definitions:" in item]
        if len(h3_candidates) != 1:
            errors.append(f"第{number}幕应有且仅有一个六字段H3代码块")
            continue
        h3 = h3_candidates[0]
        positions = [h3.find(field) for field in H3_FIELDS]
        missing = [field for field, pos in zip(H3_FIELDS, positions) if pos < 0]
        if missing:
            errors.append(f"第{number}幕H3缺少字段：{', '.join(missing)}")
        elif positions != sorted(positions):
            errors.append(f"第{number}幕H3字段顺序错误")
        for note in BANNED_H3_NOTES:
            if note in h3:
                errors.append(f"第{number}幕H3含制作备注：{note}")

    return errors


def main():
    if len(sys.argv) != 2:
        print("用法：validate_package.py <制作包.md>")
        return 2
    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"ERROR: 文件不存在：{path}")
        return 2
    errors = validate(path.read_text(encoding="utf-8"))
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: 制作包通过检查（{path}）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
