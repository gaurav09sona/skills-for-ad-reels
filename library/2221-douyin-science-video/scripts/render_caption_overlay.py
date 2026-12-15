#!/usr/bin/env python3
"""Overlay one confirmed caption on a caption-free completion image.

Remotion uses an SVG stroke centered on the glyph with paint-order="stroke fill".
Pillow's stroke_width is an *outward* radius, so SVG strokeWidth=4 is rendered
here with Pillow stroke_width=2. The production style remains 4 px.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captions", type=Path, help="captions/语义字幕.json")
    parser.add_argument("base", type=Path, help="Caption-free 1080×1920 completion PNG")
    parser.add_argument("cue_id", help="Caption cue actually visible after completion")
    parser.add_argument("output", type=Path, help="1080×1920 PNG with caption")
    parser.add_argument("--manifest", type=Path, help="启用统一标题时的assets/镜头图层清单.json")
    parser.add_argument("--frame", type=int, help="此完成态的真实全局帧，与--manifest成对提供")
    # Accept legacy callers without creating a second image or directory.
    parser.add_argument("--thumbnail", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if (args.manifest is None) != (args.frame is None):
        parser.error('--manifest与--frame须成对提供')

    if args.base.resolve() == args.output.resolve():
        raise ValueError("字幕叠加输出不能覆盖无字幕底图")

    captions = json.loads(args.captions.read_text(encoding="utf-8"))
    for item in captions["cues"]:
        item_style = captions["textStyles"][item["style"]]
        if item_style["strokeWidth"] != 4:
            raise ValueError(f'{item["id"]} 当前固定字幕样式要求 SVG 4 px 描边')
        item_font = ImageFont.truetype(item_style["fontFile"], item["fontSize"])
        item_bbox = item_font.getbbox(item["text"], stroke_width=2)
        actual_size = (item_bbox[2] - item_bbox[0], item_bbox[3] - item_bbox[1])
        saved_size = (item["measuredWidthPx"], item["measuredHeightPx"])
        if actual_size != saved_size:
            raise ValueError(
                f'{item["id"]} 可见字形度量与 SVG 描边不一致：'
                f'实际 {actual_size}，记录 {saved_size}'
            )
        if actual_size[0] > item["maxWidth"] or item["y"] != 1420:
            raise ValueError(f'{item["id"]} 宽度或固定底边错误')
    cue = next((item for item in captions["cues"] if item["id"] == args.cue_id), None)
    if cue is None:
        raise ValueError(f"字幕 cue 不存在：{args.cue_id}")
    style = captions["textStyles"][cue["style"]]
    if style["fill"] != "#FFFFFF" or style["strokeColor"] != "#000000":
        raise ValueError("正文字幕必须为白字黑描边")
    if style.get("background") is not None or style.get("shadow") != "none":
        raise ValueError("正文字幕不得使用底板或阴影")

    svg_stroke_width = style["strokeWidth"]
    if svg_stroke_width != 4:
        raise ValueError("当前固定字幕样式要求 SVG 4 px 描边")
    outward_radius = svg_stroke_width // 2

    font = ImageFont.truetype(style["fontFile"], cue["fontSize"])
    glyph_bbox = font.getbbox(cue["text"], stroke_width=outward_radius)
    visible_width = glyph_bbox[2] - glyph_bbox[0]
    visible_height = glyph_bbox[3] - glyph_bbox[1]
    if (visible_width, visible_height) != (
        cue["measuredWidthPx"], cue["measuredHeightPx"]
    ):
        raise ValueError(
            f'{args.cue_id} 可见字形度量与 SVG 描边不一致：'
            f'实际 {visible_width}×{visible_height}，'
            f'记录 {cue["measuredWidthPx"]}×{cue["measuredHeightPx"]}'
        )
    if visible_width > cue["maxWidth"]:
        raise ValueError(f"{args.cue_id} 字幕超过最大宽度")
    if cue["y"] != 1420:
        raise ValueError(f"{args.cue_id} 字幕底边必须为 y=1420")

    with Image.open(args.base) as source:
        if source.size != (1080, 1920):
            raise ValueError(f"无字幕底图尺寸应为 1080×1920，实际为 {source.size}")
        image = source.convert("RGB")

    if args.manifest is not None:
        from story_title import overlay_header
        manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
        image = overlay_header(image,manifest,args.manifest.resolve().parents[1],args.frame).convert('RGB')

    left = round(cue["x"] - visible_width / 2)
    top = cue["y"] - visible_height
    if left < 0 or top < 0 or left + visible_width > 1080 or top + visible_height > 1920:
        raise ValueError(f"{args.cue_id} 可见字形越出画布")

    draw = ImageDraw.Draw(image)
    draw.text(
        (left - glyph_bbox[0], top - glyph_bbox[1]),
        cue["text"],
        font=font,
        fill=style["fill"],
        stroke_width=outward_radius,
        stroke_fill=style["strokeColor"],
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    image.save(args.output)


if __name__ == "__main__":
    main()
