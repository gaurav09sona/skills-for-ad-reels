#!/usr/bin/env python3
"""Build one-line Qwen input; never change the confirmed Chinese source."""
from __future__ import annotations
import argparse
import json
import re
import unicodedata
from pathlib import Path
from production_choices import load_story_choices

SAFETY_PREFIX = "尾部缓冲"
SAFETY_SUFFIX = "尾部缓冲到此结束。" * 3
FENCE = chr(96) * 3
PINYIN = re.compile(r"[a-züāáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜêếềểễḿńňǹ]+")
TONE_MARKS = set("āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜếềểễḿńňǹ")
QUOTES = set('"\'“”‘’「」『』《》〈〉‹›«»〝〞＂＇')
PAUSE_MARKS = set("，,。．.!！?？;；:：、…‥—–―-‐‑()（）[]［］【】〔〕{}｛｝")

def punctuation_fragment(source: str, start: int, end: int) -> str:
    """Convert only model punctuation, using original neighbours across mappings."""
    result: list[str] = []
    for i in range(start, end):
        char = source[i]
        before = source[i - 1] if i else ""
        after = source[i + 1] if i + 1 < len(source) else ""
        apostrophe = (char in "'’＇" and before.isascii() and before.isalpha()
                      and after.isascii() and after.isalpha())
        decimal = char in ".．" and before.isdecimal() and after.isdecimal()
        hyphen = char in "-‐‑" and before.isalnum() and after.isalnum()
        negative = char == "-" and after.isdecimal() and not before.isalnum()
        if apostrophe or decimal or hyphen or negative:
            result.append(char)
        elif char in QUOTES:
            continue
        elif char in PAUSE_MARKS:
            result.append("，")
        else:
            result.append(char)
    return "".join(result)

def finish_tts_body(text: str) -> str:
    """Collapse pause runs and end the model body with its only Chinese period."""
    text = re.sub(r"，(?:\s*，)+", "，", text).strip().strip("，").strip()
    if not any(char.isalnum() for char in text):
        raise ValueError("标点转换后正文没有可朗读内容")
    return text + "。"

def read_utf8(path: Path) -> str:
    with path.open(encoding="utf-8", newline="") as stream:
        return stream.read()

def section(document: str, title_pattern: str, *, required: bool = True) -> str | None:
    headings = list(re.finditer(
        rf"^##[ \t]+(?:{title_pattern})[ \t]*(?:\r?\n|$)", document, re.MULTILINE))
    if not headings and not required:
        return None
    if len(headings) != 1:
        raise ValueError("需唯一的 Markdown 区块：" + title_pattern)
    following = re.search(r"^#{1,2}[ \t]+", document[headings[0].end():], re.MULTILINE)
    end = headings[0].end() + following.start() if following else len(document)
    return document[headings[0].end():end].strip("\r\n")

def check_controls(text: str, label: str, *, allow_newlines: bool = False) -> None:
    for char in text:
        if unicodedata.category(char) in {"Cf", "Cs", "Cc", "Zl", "Zp"}:
            if allow_newlines and char in "\r\n":
                continue
            raise ValueError(f"{label}含隐藏或控制字符 U+{ord(char):04X}")

def extract_body(script: str) -> str:
    body = section(script, "朗读正文")
    assert body is not None
    check_controls(body, "朗读正文", allow_newlines=True)
    if not body.strip():
        raise ValueError("朗读正文应非空")
    if SAFETY_PREFIX in body:
        raise ValueError("朗读正文含保留前缀“尾部缓冲”")
    if section(script, r"尾部安全生成段(?:（[^\r\n]*）)?") != SAFETY_SUFFIX:
        raise ValueError("尾部安全生成段须为固定保护句连续三遍")
    return body

def load_reading_map(plan: str) -> list[dict]:
    content = section(plan, r"(?:本期|本轮)?配音读法映射", required=False)
    if content is None:
        return []
    blocks = re.findall(rf"^{FENCE}json[ \t]*\r?\n(.*?)^{FENCE}[ \t]*$",
                        content, re.MULTILINE | re.DOTALL)
    if len(blocks) != 1:
        raise ValueError("配音读法映射区块须含唯一 JSON 数组")
    rows = json.loads(blocks[0])
    if not isinstance(rows, list):
        raise ValueError("配音读法映射必须是数组")
    return rows

def is_han(char: str) -> bool:
    code = ord(char)
    return char == "〇" or any(a <= code <= b for a, b in (
        (0x3400, 0x4DBF), (0x4E00, 0x9FFF), (0xF900, 0xFAFF),
        (0x20000, 0x2FA1F), (0x30000, 0x323AF)))

def normalize_reading(value: object, source: str) -> str:
    if not isinstance(value, str) or not value.strip(" "):
        raise ValueError("ttsText须为非空拼音")
    check_controls(value, "ttsText")
    syllables = [s for s in unicodedata.normalize("NFC", value).lower().split(" ") if s]
    if any(not PINYIN.fullmatch(s) or sum(c in TONE_MARKS for c in s) > 1
           for s in syllables):
        raise ValueError("ttsText仅允许分隔的汉语拼音音节，不接受数字调号、注音说明或装饰")
    if len(syllables) != len(source):
        raise ValueError("此逐字映射须一字一音节；请分隔拼音，特殊读法不得猜配")
    return " ".join(syllables)

def build_input(body: str, rows: list[dict]) -> str:
    """Offsets always refer to the segmented source, not the expanded TTS text."""
    if not isinstance(rows, list):
        raise ValueError("配音读法映射必须是数组")
    check_controls(body, "朗读正文", allow_newlines=True)
    if not body.strip():
        raise ValueError("朗读正文应非空")
    if SAFETY_PREFIX in body:
        raise ValueError("朗读正文含保留前缀“尾部缓冲”")
    chunks: list[tuple[str, bool]] = []
    last = 0
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("映射项须为对象")
        span = row.get("sourceTextRange")
        if (not isinstance(span, list) or len(span) != 2
                or any(type(i) is not int for i in span)):
            raise ValueError("sourceTextRange须为两个整数码点索引")
        a, b = span
        if not 0 <= a < b <= len(body) or a < last:
            raise ValueError("映射区间越界、重叠或未按原文顺序排列")
        source = row.get("sourceText")
        if not isinstance(source, str) or body[a:b] != source:
            raise ValueError("sourceText与原文切片不一致")
        if not source or not all(is_han(c) for c in source):
            raise ValueError("映射只替换汉字词段，不得吞掉标点、空白或其他内容")
        chunks.extend(((punctuation_fragment(body, last, a), False),
                       (normalize_reading(row.get("ttsText"), source), True)))
        last = b
    chunks.append((punctuation_fragment(body, last, len(body)), False))
    result: list[str] = []
    previous_pinyin = False
    for text, pinyin in chunks:
        text = text.replace("\r", "").replace("\n", "")
        if not text:
            continue
        if pinyin and previous_pinyin:
            result.append(" ")
        result.append(text)
        previous_pinyin = pinyin
    full = finish_tts_body("".join(result)) + SAFETY_SUFFIX
    if "\n" in full or "\r" in full:
        raise ValueError("完整TTS输入必须只有一行")
    return full

def build_from_story(root: Path, plan_path: Path | None = None, *, require_production_choices: bool = False) -> tuple[str, int]:
    load_story_choices(root, required=require_production_choices)
    body = extract_body(read_utf8(root / "story/配音稿.md"))
    rows = load_reading_map(read_utf8(plan_path if plan_path is not None else root / "voice/配音方案.md"))
    return build_input(body, rows), len(rows)

def write_input(root: Path, output: Path, text: str) -> None:
    root, output = root.resolve(), output.resolve()
    if output.is_relative_to(root):
        raise ValueError("输入文件须放在故事目录外的临时位置，不能覆盖生产资料")
    with output.open("x", encoding="utf-8", newline="") as stream:
        stream.write(text)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="故事目录")
    parser.add_argument("--output", type=Path, required=True, help="故事目录外的新临时文件")
    parser.add_argument("--plan", type=Path, help="本轮临时配音方案；默认读取故事内正式方案")
    parser.add_argument("--require-production-choices", action="store_true", help="本轮G3必用；声线与CTA未选定时不构造输入")
    args = parser.parse_args()
    try:
        text, count = build_from_story(args.root, args.plan, require_production_choices=args.require_production_choices)
        write_input(args.root, args.output, text)
    except (ValueError, OSError) as error:
        parser.exit(2, f"输入构造失败：{error}\n")
    print(f"TTS输入已写入临时文件：{count}处映射，{len(text)}码点，全文单行；未调用模型。")

if __name__ == "__main__":
    main()
