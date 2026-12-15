#!/usr/bin/env python3
"""Shared sprite atlas and animation-plan helpers."""

from __future__ import annotations

import json
import re
from pathlib import Path

DEFAULT_ATLAS = {"columns": 8, "cell_width": 192, "cell_height": 208}
DEFAULT_ANIMATIONS = [
    {
        "id": "idle",
        "frames": 6,
        "purpose": "neutral breathing or stance loop",
        "durations_ms": [180, 120, 120, 140, 140, 220],
        "loop": True,
    },
    {
        "id": "move",
        "frames": 8,
        "purpose": "readable locomotion loop suitable for this character and game context",
        "durations_ms": [120, 120, 120, 120, 120, 120, 120, 180],
        "loop": True,
    },
]


def slugify(value: str) -> str:
    value = value.strip().lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    value = re.sub(r"-{2,}", "-", value)
    return value.strip("-")


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def _positive_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise SystemExit(f"{name} must be a positive integer")
    return value


def _durations(raw: object, frames: int) -> list[int]:
    if raw is None:
        return [120] * frames
    if isinstance(raw, int) and raw > 0:
        return [raw] * frames
    if isinstance(raw, list) and len(raw) == frames and all(
        isinstance(item, int) and item > 0 for item in raw
    ):
        return raw
    raise SystemExit(
        f"durations_ms must be a positive integer or a list of {frames} positive integers"
    )


def normalize_plan(
    raw_plan: dict[str, object] | None,
    *,
    cell_width: int | None = None,
    cell_height: int | None = None,
    columns: int | None = None,
) -> dict[str, object]:
    plan = raw_plan or {"atlas": DEFAULT_ATLAS, "animations": DEFAULT_ANIMATIONS}
    raw_atlas = plan.get("atlas") if isinstance(plan.get("atlas"), dict) else {}
    atlas = {
        "cell_width": cell_width
        or _positive_int(raw_atlas.get("cell_width", DEFAULT_ATLAS["cell_width"]), "atlas.cell_width"),
        "cell_height": cell_height
        or _positive_int(raw_atlas.get("cell_height", DEFAULT_ATLAS["cell_height"]), "atlas.cell_height"),
        "columns": columns
        or _positive_int(raw_atlas.get("columns", DEFAULT_ATLAS["columns"]), "atlas.columns"),
    }

    raw_animations = plan.get("animations")
    if not isinstance(raw_animations, list) or not raw_animations:
        raise SystemExit("animation_plan.json must contain a non-empty animations[] list")

    seen: set[str] = set()
    animations: list[dict[str, object]] = []
    for row, item in enumerate(raw_animations):
        if not isinstance(item, dict):
            raise SystemExit("each animation entry must be an object")
        animation_id = slugify(str(item.get("id") or ""))
        if not animation_id:
            raise SystemExit("each animation must include a non-empty id")
        if animation_id in seen:
            raise SystemExit(f"duplicate animation id: {animation_id}")
        seen.add(animation_id)

        frames = _positive_int(item.get("frames"), f"{animation_id}.frames")
        if frames > atlas["columns"]:
            raise SystemExit(
                f"animation '{animation_id}' has {frames} frames, but atlas.columns is "
                f"{atlas['columns']}; increase columns or reduce frames"
            )

        purpose = str(item.get("purpose") or "").strip()
        if not purpose:
            raise SystemExit(f"animation '{animation_id}' must include purpose")

        normalized = {
            "id": animation_id,
            "row": row,
            "frames": frames,
            "purpose": purpose,
            "durations_ms": _durations(item.get("durations_ms"), frames),
            "loop": bool(item.get("loop", True)),
        }
        mirror = item.get("mirror")
        if isinstance(mirror, dict) and mirror.get("may_derive_from"):
            source_id = slugify(str(mirror["may_derive_from"]))
            if source_id == animation_id:
                raise SystemExit(f"animation '{animation_id}' cannot mirror itself")
            normalized["mirror"] = {
                "may_derive_from": source_id,
                "derivation": "horizontal-mirror",
                "requires_explicit_approval": True,
            }
        animations.append(normalized)

    valid_ids = {str(item["id"]) for item in animations}
    for item in animations:
        mirror = item.get("mirror")
        if isinstance(mirror, dict) and mirror["may_derive_from"] not in valid_ids:
            raise SystemExit(
                f"animation '{item['id']}' mirrors unknown source '{mirror['may_derive_from']}'"
            )

    atlas["rows"] = len(animations)
    atlas["width"] = atlas["columns"] * atlas["cell_width"]
    atlas["height"] = atlas["rows"] * atlas["cell_height"]
    return {"schema_version": 1, "atlas": atlas, "animations": animations}


def load_plan(path: str, *, cell_width: int | None, cell_height: int | None, columns: int | None) -> dict[str, object]:
    raw = load_json(Path(path).expanduser().resolve()) if path else None
    return normalize_plan(raw, cell_width=cell_width, cell_height=cell_height, columns=columns)


def load_request(run_dir: Path) -> dict[str, object]:
    request_path = run_dir / "sprite_request.json"
    if not request_path.is_file():
        raise SystemExit(f"sprite_request.json not found: {request_path}")
    return load_json(request_path)


def request_atlas(request: dict[str, object]) -> dict[str, int]:
    atlas = request.get("atlas")
    if not isinstance(atlas, dict):
        raise SystemExit("sprite_request.json is missing atlas")
    return {
        "columns": _positive_int(atlas.get("columns"), "atlas.columns"),
        "rows": _positive_int(atlas.get("rows"), "atlas.rows"),
        "cell_width": _positive_int(atlas.get("cell_width"), "atlas.cell_width"),
        "cell_height": _positive_int(atlas.get("cell_height"), "atlas.cell_height"),
        "width": _positive_int(atlas.get("width"), "atlas.width"),
        "height": _positive_int(atlas.get("height"), "atlas.height"),
    }


def request_animations(request: dict[str, object]) -> list[dict[str, object]]:
    animations = request.get("animations")
    if not isinstance(animations, list) or not animations:
        raise SystemExit("sprite_request.json is missing animations")
    return [item for item in animations if isinstance(item, dict)]

