#!/usr/bin/env python3
"""Create a Pixel Spritesheet Slicer cut plan from Forge pipeline metadata."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


DIRECTION_ROWS = ["down", "left", "right", "up"]


def slug(value: str) -> str:
    text = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip().lower())
    return text.strip("-") or "animation"


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def choose_source(meta_path: Path, meta: dict[str, Any], override: str | None) -> str:
    if override:
        return override

    base = meta_path.parent
    for name in ("raw-sheet-clean.png", "raw-sheet.png"):
        candidate = base / name
        if candidate.exists():
            return str(candidate)

    input_path = meta.get("input")
    if isinstance(input_path, str) and input_path.strip():
        return input_path

    raise SystemExit("Could not infer source. Pass --source explicitly.")


def frame_rect(frame_info: dict[str, Any], keep_distance: float, keep_all: bool) -> dict[str, Any]:
    box = frame_info.get("source_box")
    if not isinstance(box, list) or len(box) != 4:
        raise SystemExit("Metadata frame is missing source_box; cannot build a cut plan.")

    left, top, right, bottom = [int(round(float(value))) for value in box]
    rect: dict[str, Any] = {
        "left": left,
        "top": top,
        "width": max(1, right - left),
        "height": max(1, bottom - top),
    }
    if keep_all:
        rect["keepAll"] = True
    else:
        rect["keepDistance"] = keep_distance
    return rect


def build_groups(
    meta: dict[str, Any],
    action: str | None,
    action_map: dict[str, Any] | None,
) -> dict[str, list[int]]:
    frames = meta.get("frames")
    if not isinstance(frames, list) or not frames:
        raise SystemExit("Metadata does not contain frame records.")

    if action_map:
        groups: dict[str, list[int]] = {}
        for name, indexes in action_map.items():
            if not isinstance(indexes, list) or not indexes:
                raise SystemExit(f"Action map entry {name!r} must be a non-empty list.")
            groups[slug(name)] = [int(index) for index in indexes]
        return groups

    rows = int(meta.get("rows", 0) or 0)
    cols = int(meta.get("cols", 0) or 0)
    mode = str(meta.get("mode", "") or "animation")

    if mode == "player_sheet" and rows == 4 and cols > 0 and action is None:
        return {
            direction: [row * cols + col for col in range(cols)]
            for row, direction in enumerate(DIRECTION_ROWS)
        }

    return {slug(action or mode): list(range(len(frames)))}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--meta", required=True, type=Path, help="Forge pipeline-meta.json")
    parser.add_argument("--source", help="Source sheet for Slicer. Defaults to raw-sheet-clean.png near metadata.")
    parser.add_argument("--output", required=True, type=Path, help="Output cut-plan JSON")
    parser.add_argument("--action", help="Action name when all frames belong to one action")
    parser.add_argument("--action-map", type=Path, help='JSON map like {"idle":[0,1,2],"attack":[3,4]}')
    parser.add_argument("--speed", type=int, default=160, help="Default milliseconds per frame")
    parser.add_argument("--padding", type=int, default=8, help="Transparent padding in exported frames")
    parser.add_argument("--keep-distance", type=float, default=58.0, help="Slicer component keep distance")
    parser.add_argument("--keep-all", action="store_true", help="Keep all visible components in every crop")
    parser.add_argument("--once", action="store_true", help="Mark generated actions as one-shot")
    args = parser.parse_args()

    meta = load_json(args.meta)
    if not isinstance(meta, dict):
        raise SystemExit("Metadata root must be a JSON object.")

    action_map = load_json(args.action_map) if args.action_map else None
    if action_map is not None and not isinstance(action_map, dict):
        raise SystemExit("--action-map must point to a JSON object.")

    frames: list[dict[str, Any]] = meta["frames"]
    groups = build_groups(meta, args.action, action_map)

    actions: dict[str, Any] = {}
    for action_name, indexes in groups.items():
        action_frames = []
        for index in indexes:
            if index < 0 or index >= len(frames):
                raise SystemExit(f"Frame index {index} is outside 0..{len(frames) - 1}.")
            action_frames.append(frame_rect(frames[index], args.keep_distance, args.keep_all))

        action_payload: dict[str, Any] = {
            "speed": args.speed,
            "frames": action_frames,
        }
        if args.once:
            action_payload["once"] = True
        actions[action_name] = action_payload

    plan = {
        "source": choose_source(args.meta, meta, args.source),
        "padding": args.padding,
        "actions": actions,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(plan, indent=2), encoding="utf-8")
    print(args.output)


if __name__ == "__main__":
    main()
