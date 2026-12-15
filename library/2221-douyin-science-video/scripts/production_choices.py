"""Read per-story voice and CTA choices; never infer human approval from defaults."""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path

DEFAULT_INSTRUCT = "这是一个温润如玉的青年男声。其声线清澈柔和，说话节奏舒缓从容、充满诗意。"
DEFAULT_CTA_LINES = ["关注我", "带你了解更多 AI 知识"]

# Previously confirmed stories keep the exact defaults they recorded.
PREVIOUS_DEFAULT_INSTRUCT = "年轻亲切的中国女性知识故事讲解员，普通话标准清晰，声音明亮柔和但不过分甜。"
PREVIOUS_DEFAULT_CTA_LINES = ["关注我", "带你了解更多有趣知识"]
CHOICES_HEADING = "本期制作选择"


def text_value(value, label, *, allow_linebreaks=False):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    if any(unicodedata.category(c) in {"Cf", "Cs", "Cc", "Zl", "Zp"}
           and not (allow_linebreaks and c in "\r\n") for c in value):
        raise ValueError(f"{label} contains hidden/control characters or line breaks")
    return value


def validate_cta_lines(lines):
    if not isinstance(lines, list) or len(lines) != 2:
        raise ValueError("CTA requires exactly two non-empty lines")
    for line in lines:
        text_value(line, "CTA line")
    return lines


def validate_choices(choices):
    if not isinstance(choices, dict) or type(choices.get("productionChoicesVersion")) is not int or choices["productionChoicesVersion"] != 1:
        raise ValueError("productionChoicesVersion must be 1")
    for key in ("voice", "cta"):
        selected = choices.get(key)
        if not isinstance(selected, dict) or selected.get("mode") not in ("default", "custom"):
            raise ValueError(f"{key} choice is pending; ask the user before production")
    voice, cta = choices["voice"], choices["cta"]
    text_value(voice.get("instruct"), "voice instruct", allow_linebreaks=True)
    validate_cta_lines(cta.get("lines"))
    if voice["mode"] == "default" and voice["instruct"] not in (DEFAULT_INSTRUCT, PREVIOUS_DEFAULT_INSTRUCT):
        raise ValueError("default voice instruct differs from the documented default")
    if cta["mode"] == "default" and cta["lines"] not in (DEFAULT_CTA_LINES, PREVIOUS_DEFAULT_CTA_LINES):
        raise ValueError("default CTA differs from the documented default")
    return choices


def parse_story_choices(document, required=True):
    headers = list(re.finditer(r"^##[ \t]+本期制作选择[ \t]*(?:\r?\n|$)", document, re.M))
    if not headers and not required:
        return None
    if len(headers) != 1:
        raise ValueError("story design requires one 本期制作选择 section")
    following = document[headers[0].end():]
    next_heading = re.search(r"^#{1,2}[ \t]+", following, re.M)
    section = following[:next_heading.start()] if next_heading else following
    blocks = re.findall(r"^```json[ \t]*\r?\n(.*?)^```[ \t]*$", section, re.M | re.S)
    if len(blocks) != 1:
        raise ValueError("本期制作选择 requires exactly one JSON object")
    return validate_choices(json.loads(blocks[0]))


def load_story_choices(root, required=True):
    path = Path(root) / "story/故事设计.md"
    if not path.exists() and not required:
        return None
    return parse_story_choices(path.read_text(encoding="utf-8"), required=required)


def validate_manifest_choices(manifest, root):
    version = manifest.get("productionChoicesVersion")
    choices = load_story_choices(root, required=version is not None)
    if choices is None:
        if version is not None:
            raise ValueError("manifest choices require the story choices section")
        return
    if type(version) is not int or version != 1:
        raise ValueError("manifest productionChoicesVersion must be 1 for this story")
    cta = manifest.get("fixedCta")
    if not isinstance(cta, dict) or cta.get("lines") != choices["cta"]["lines"]:
        raise ValueError("manifest CTA differs from the selected story CTA")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args()
    try:
        choices = load_story_choices(args.root)
    except (ValueError, OSError) as error:
        parser.exit(2, f"制作选择未就绪：{error}\n")
    print(json.dumps(choices, ensure_ascii=False))


if __name__ == "__main__":
    main()
