#!/usr/bin/env python3
"""Build a canonical textless workflow-showcase storyboard and shot manifest."""

from __future__ import annotations

import argparse
import json
import tempfile
from pathlib import Path
from typing import Any


def relative(project: Path, path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(project.resolve())).replace("\\", "/")
    except ValueError:
        return str(resolved)


def require_files(paths: list[Path], label: str) -> None:
    missing = [str(path) for path in paths if not path.exists()]
    if missing:
        raise FileNotFoundError(f"missing {label}: {', '.join(missing)}")


def make_manifest(
    project: Path,
    template: dict[str, Any],
    approved: Path,
    styles: list[Path],
    keyframes: list[Path],
    layers: list[Path],
) -> dict[str, Any]:
    beats = {beat["id"]: beat for beat in template["beats"]}

    def timing(name: str) -> tuple[float, float]:
        beat = beats[name]
        return float(beat["start"]), float(beat["end"])

    def shot(
        shot_id: str,
        beat: str,
        entity: str,
        role: str,
        assets: list[Path],
        transition_in: str,
        transition_out: str,
        *,
        appearance_index: int = 1,
        repeat_allowed: bool = False,
        repeat_reason: str | None = None,
    ) -> dict[str, Any]:
        start, end = timing(beat)
        return {
            "shot_id": shot_id,
            "start": start,
            "end": end,
            "primary_entity": entity,
            "narrative_role": role,
            "appearance_index": appearance_index,
            "repeat_allowed": repeat_allowed,
            "repeat_reason": repeat_reason,
            "transition_in": transition_in,
            "transition_out": transition_out,
            "deletion_duration_policy": "compact",
            "camera": "fixed",
            "assets": [relative(project, path) for path in assets],
        }

    return {
        "schema_version": "1.0",
        "project": project.name,
        "mode": "workflow-showcase",
        "duration_s": float(template["duration_s"]),
        "text_policy": template.get("text_policy", "none"),
        "audio_policy": template.get("audio_policy", "none"),
        "layer_layout": template["layer_layout"],
        "shots": [
            shot(
                "S01-style-confirmation",
                "style-confirmation",
                "approved_master",
                "style_confirmation",
                styles + [approved],
                "paper-reset",
                "shape-match",
            ),
            shot(
                "S02-keyframe-matrix",
                "keyframe-matrix",
                "keyframe_family",
                "keyframe_generation",
                keyframes,
                "shape-match",
                "shape-match",
            ),
            shot(
                "S03-layer-pack-breakdown",
                "layer-pack-breakdown",
                "semantic_layer_pack",
                "layer_pack_breakdown",
                layers,
                "shape-match",
                "layer-reassembly",
            ),
            shot(
                "S04-dynamic-preview",
                "dynamic-preview",
                "approved_motion_event",
                "dynamic_preview",
                layers,
                "layer-reassembly",
                "region-isolation",
            ),
            shot(
                "S05-local-revision",
                "local-revision",
                "editable_local_region",
                "local_revision",
                layers,
                "region-isolation",
                "exact-lock",
            ),
            shot(
                "S06-final-lock",
                "final-lock",
                "approved_master",
                "final_render_lock",
                [approved],
                "exact-lock",
                "stable-final-frame",
                appearance_index=2,
                repeat_allowed=True,
                repeat_reason="Return to the same approved authority frame to close the workflow.",
            ),
        ],
    }


def storyboard(manifest: dict[str, Any]) -> str:
    labels = {
        "S01-style-confirmation": "风格确认",
        "S02-keyframe-matrix": "关键帧生成",
        "S03-layer-pack-breakdown": "真实分层拆解",
        "S04-dynamic-preview": "动态预览",
        "S05-local-revision": "局部修改",
        "S06-final-lock": "最终锁帧",
    }
    lines = [
        "# Workflow Showcase Storyboard",
        "",
        f"- 时长：{manifest['duration_s']} 秒",
        "- 画面文字：无",
        "- 音频：无",
        "- 摄影机：固定轴线",
        "",
    ]
    descriptions = {
        "S01-style-confirmation": "同构风格候选并置，批准母版通过位置、清晰度和尺度获得主导权。",
        "S02-keyframe-matrix": "近景、中景、全景和尺度细节展开为 2×2 关键帧家族。",
        "S03-layer-pack-breakdown": "真实图层进入无文字 3×3 矩阵，完整停留后按原路径与 z-order 精确归位。",
        "S04-dynamic-preview": "归位画面运行一个批准的水墨形成事件，身份锚点保持稳定。",
        "S05-local-revision": "只隔离目标图层或区域，显示修改并回到修订完成态。",
        "S06-final-lock": "清除选择图形，回到批准母版，停止运动并保持。",
    }
    for shot in manifest["shots"]:
        lines.extend(
            [
                f"## {shot['shot_id']}｜{labels[shot['shot_id']]}",
                "",
                f"{shot['start']:.2f}–{shot['end']:.2f} 秒。{descriptions[shot['shot_id']]}",
                "",
            ]
        )
    return "\n".join(lines)


def build(
    project: Path,
    *,
    template_path: Path,
    approved: Path,
    styles: list[Path],
    keyframes: list[Path],
    layers: list[Path],
    output_dir: Path,
) -> tuple[Path, Path]:
    require_files([template_path, approved], "template or approved master")
    require_files(styles, "style candidates")
    require_files(keyframes, "keyframes")
    require_files(layers, "layers")
    if len(styles) != 2:
        raise ValueError("workflow showcase requires exactly two style candidates")
    if len(keyframes) != 4:
        raise ValueError("workflow showcase requires exactly four keyframes")
    if len(layers) < 2:
        raise ValueError("workflow showcase requires at least two real layers")
    template = json.loads(template_path.read_text(encoding="utf-8"))
    manifest = make_manifest(project, template, approved, styles, keyframes, layers)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = output_dir / "workflow-showcase-shot-manifest.json"
    storyboard_path = output_dir / "workflow-showcase-storyboard.md"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    storyboard_path.write_text(storyboard(manifest), encoding="utf-8")
    return storyboard_path, manifest_path


def self_test(template: Path) -> int:
    with tempfile.TemporaryDirectory(prefix="ink-showcase-", ignore_cleanup_errors=True) as temp:
        project = Path(temp)
        files = []
        for index in range(14):
            path = project / f"asset-{index:02d}.png"
            path.write_bytes(b"asset")
            files.append(path)
        storyboard_path, manifest_path = build(
            project,
            template_path=template,
            approved=files[0],
            styles=files[1:3],
            keyframes=files[3:7],
            layers=files[7:14],
            output_dir=project / "plan",
        )
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if len(manifest["shots"]) != 6 or not storyboard_path.exists():
            raise RuntimeError("workflow showcase self-test failed")
    print("OK: build_workflow_showcase_plan self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", type=Path)
    parser.add_argument("--template", type=Path)
    parser.add_argument("--approved-master", type=Path)
    parser.add_argument("--style-candidates", nargs=2, type=Path)
    parser.add_argument("--keyframes", nargs=4, type=Path)
    parser.add_argument("--layers", nargs="+", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    default_template = Path(__file__).resolve().parents[1] / "assets" / "workflow-showcase-template.json"
    template = args.template or default_template
    if args.self_test:
        return self_test(template)
    required = (args.project, args.approved_master, args.style_candidates, args.keyframes, args.layers)
    if any(value is None for value in required):
        parser.error("project and all asset groups are required unless --self-test is used")
    project = args.project.resolve()
    storyboard_path, manifest_path = build(
        project,
        template_path=template,
        approved=args.approved_master,
        styles=args.style_candidates,
        keyframes=args.keyframes,
        layers=args.layers,
        output_dir=args.output_dir or project,
    )
    print(json.dumps({"storyboard": str(storyboard_path), "manifest": str(manifest_path)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
