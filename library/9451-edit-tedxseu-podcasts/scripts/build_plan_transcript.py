#!/usr/bin/env python3
"""Build a readable Markdown transcript from an episode plan and ASR segments."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


SOURCE_TOKEN_RE = re.compile(r"(DSC_\d+|recording[_-]?\d+|track[_-]?\d+)", re.I)


def stamp(seconds: float) -> str:
    total = max(0, round(seconds))
    hours, remainder = divmod(total, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def source_identity(value: str) -> str:
    name = Path(value).name.lower()
    match = SOURCE_TOKEN_RE.search(name)
    if match:
        return match.group(1).lower().replace("-", "_")
    for suffix in (".denoised_wet80", ".denoised_wet60", ".mono_hp75", ".segments"):
        name = name.replace(suffix, "")
    return Path(name).stem


def load_asr(asr_dir: Path) -> dict[str, list[dict[str, Any]]]:
    index: dict[str, list[dict[str, Any]]] = {}
    for path in sorted(asr_dir.glob("*.segments.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        segments = payload.get("segments")
        if not isinstance(segments, list):
            continue
        identities = {
            source_identity(path.name.replace(".segments.json", "")),
            source_identity(str(payload.get("source_file") or path.name)),
        }
        for identity in identities:
            existing = index.get(identity)
            if existing is None or len(segments) > len(existing):
                index[identity] = segments
    return index


def item_duration(item: dict[str, Any]) -> float:
    return float(item["source_out"]) - float(item.get("source_in", 0))


def matching_segments(
    item: dict[str, Any],
    asr_index: dict[str, list[dict[str, Any]]],
) -> list[dict[str, Any]]:
    identity = source_identity(str(item["source"]))
    segments = asr_index.get(identity)
    if segments is None:
        return []
    source_in = float(item.get("source_in", 0))
    source_out = float(item["source_out"])
    selected = []
    for segment in segments:
        start = float(segment["start"])
        end = float(segment["end"])
        midpoint = (start + end) / 2
        if source_in <= midpoint <= source_out:
            selected.append(segment)
    return selected


def build_markdown(plan: dict[str, Any], asr_index: dict[str, list[dict[str, Any]]]) -> str:
    episode = plan.get("episode") or {}
    dialogue = sorted(
        (item for item in plan["timeline"] if item.get("kind", "dialogue") == "dialogue"),
        key=lambda item: float(item["timeline_start"]),
    )
    total_duration = max(
        (float(item["timeline_start"]) + item_duration(item) for item in plan["timeline"]),
        default=0,
    )
    lines = [
        f"# 剪辑文字版：{episode.get('title', 'Untitled episode')}",
        "",
        f"- 版本：{episode.get('slug', 'unspecified')}",
        f"- 节目：{episode.get('show', 'TEDxSEU Podcast')}",
        f"- 成片预计时长：`{stamp(total_duration)}`",
        "- 时间码说明：标题时间码为成片位置；源片段保留原始录音时间。",
        "",
    ]

    chapters = sorted(
        plan.get("chapters") or [],
        key=lambda chapter: float(
            chapter.get("start_time", chapter.get("timeline_start", chapter.get("start", 0)))
        ),
    )
    if chapters:
        lines.extend(["## 章节", ""])
        for chapter in chapters:
            start = float(
                chapter.get("start_time", chapter.get("timeline_start", chapter.get("start", 0)))
            )
            lines.append(f"- `{stamp(start)}` {chapter.get('title', 'Untitled')}")
        lines.append("")

    missing_asr: set[str] = set()
    for item in dialogue:
        clip_id = str(item.get("id") or "untitled_clip")
        timeline_start = float(item["timeline_start"])
        source_in = float(item.get("source_in", 0))
        source_out = float(item["source_out"])
        source_name = Path(str(item["source"])).name
        lines.extend(
            [
                f"## {stamp(timeline_start)} · {clip_id}",
                "",
                f"- 源片段：`{source_name}` `{source_in:.2f}-{source_out:.2f}s`",
                f"- 编辑作用：{item.get('role', 'dialogue')}",
                "",
            ]
        )
        segments = matching_segments(item, asr_index)
        if not segments:
            identity = source_identity(str(item["source"]))
            missing_asr.add(identity)
            lines.append("_未找到对应 ASR 文本。_")
            lines.append("")
            continue
        for segment in segments:
            clipped_start = max(source_in, float(segment["start"]))
            clipped_end = min(source_out, float(segment["end"]))
            if clipped_end <= clipped_start:
                continue
            final_start = timeline_start + clipped_start - source_in
            final_end = timeline_start + clipped_end - source_in
            speaker = str(segment.get("speaker") or item.get("speaker") or "UNKNOWN")
            text = str(segment.get("text") or "").strip()
            if text:
                lines.append(
                    f"[{stamp(final_start)} - {stamp(final_end)}] **{speaker}：** {text}"
                )
        lines.append("")

    if missing_asr:
        lines.extend(
            [
                "## 生成警告",
                "",
                "- 以下源文件未匹配到 ASR："
                + "、".join(f"`{identity}`" for identity in sorted(missing_asr)),
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--asr-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    markdown = build_markdown(plan, load_asr(args.asr_dir))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(markdown, encoding="utf-8")
    print(args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
