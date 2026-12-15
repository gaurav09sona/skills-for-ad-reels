#!/usr/bin/env python3
"""Create a game sprite run folder, prompts, layout guides, and imagegen jobs."""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw

from sprite_config import load_plan, slugify, write_json

CANONICAL_BASE_PATH = "references/canonical-base.png"
LAYOUT_GUIDE_DIR = "references/layout-guides"
LAYOUT_GUIDE_SAFE_MARGIN_X = 18
LAYOUT_GUIDE_SAFE_MARGIN_Y = 16

CHROMA_KEY_CANDIDATES = [
    ("magenta", "#FF00FF"),
    ("cyan", "#00FFFF"),
    ("yellow", "#FFFF00"),
    ("blue", "#0000FF"),
    ("orange", "#FF7F00"),
    ("green", "#00FF00"),
]

DEFAULT_STYLE = (
    "Game-ready 2D sprite style: clear readable silhouette, consistent character identity, "
    "limited palette, crisp edges, flat or lightly cel-shaded forms, transparent-output friendly, "
    "and animation poses readable at the requested cell size. Preserve the game's established "
    "art direction when context or references provide one."
)

TRANSPARENCY_ARTIFACT_RULES = [
    "Prefer pose, expression, silhouette, and attached prop motion over decorative effects.",
    "Effects are allowed only when they are state-relevant, opaque, hard-edged, fully inside one frame slot, and physically touching or overlapping the character silhouette.",
    "Do not draw detached effects such as loose sparkles, floating icons, separated smoke clouds, loose dust, disconnected outline bits, or stray pixels.",
    "Do not draw motion blur, smears, shadows, glows, floor patches, contact shadows, landing marks, or impact bursts unless the user explicitly requested them and they remain attached/readable.",
    "Do not include text, labels, frame numbers, visible grids, guide marks, UI panels, scenery, checkerboard transparency, white backgrounds, or black backgrounds.",
    "Do not use the chroma-key color or chroma-key-adjacent colors in the character, prop, effects, highlights, shadows, or outlines.",
    "Reject any pose that is cropped, overlaps another pose, crosses into a neighboring frame slot, or creates a separate disconnected component that is not part of the character/action.",
]


def display_from_slug(value: str) -> str:
    words = [word for word in re.split(r"[^a-zA-Z0-9]+", value.strip()) if word]
    return " ".join(word.capitalize() for word in words)


def sentence(value: str) -> str:
    value = " ".join(value.strip().split())
    if value and value[-1] not in ".!?":
        value += "."
    return value


def default_output_dir(asset_id: str) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return Path.cwd() / "output" / "game-sprite-animator" / f"{asset_id}-{timestamp}"


def rel(path: Path, root: Path) -> str:
    return str(path.resolve().relative_to(root.resolve()))


def image_metadata(path: Path) -> dict[str, object]:
    with Image.open(path) as image:
        return {
            "path": str(path),
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "format": image.format,
        }


def parse_hex_color(value: str) -> tuple[int, int, int]:
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        raise SystemExit(f"invalid chroma key color: {value}; expected #RRGGBB")
    return tuple(int(value[index : index + 2], 16) for index in (1, 3, 5))


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"


def color_distance(left: tuple[int, int, int], right: tuple[int, int, int]) -> float:
    return math.sqrt(sum((left[index] - right[index]) ** 2 for index in range(3)))


def sampled_reference_pixels(paths: list[Path]) -> list[tuple[int, int, int]]:
    pixels: list[tuple[int, int, int]] = []
    for path in paths:
        with Image.open(path) as opened:
            image = opened.convert("RGBA")
            image.thumbnail((128, 128), Image.Resampling.LANCZOS)
            data = image.tobytes()
            for index in range(0, len(data), 4):
                red, green, blue, alpha = data[index : index + 4]
                if alpha > 16:
                    pixels.append((red, green, blue))
    return [pixel for pixel in pixels if not all(channel > 244 for channel in pixel)] or pixels


def choose_chroma_key(reference_paths: list[Path], requested: str) -> dict[str, object]:
    if requested.lower() != "auto":
        rgb = parse_hex_color(requested)
        return {"hex": rgb_to_hex(rgb), "rgb": list(rgb), "name": "user-selected", "selection": "manual"}

    pixels = sampled_reference_pixels(reference_paths)
    if not pixels:
        rgb = parse_hex_color("#FF00FF")
        return {"hex": "#FF00FF", "rgb": list(rgb), "name": "magenta", "selection": "fallback"}

    scored: list[tuple[float, int, str, tuple[int, int, int]]] = []
    for preference_index, (name, hex_color) in enumerate(CHROMA_KEY_CANDIDATES):
        rgb = parse_hex_color(hex_color)
        distances = sorted(color_distance(rgb, pixel) for pixel in pixels)
        percentile_index = max(0, min(len(distances) - 1, int(len(distances) * 0.01)))
        scored.append((distances[percentile_index], -preference_index, name, rgb))
    score, _preference, name, rgb = max(scored)
    return {"hex": rgb_to_hex(rgb), "rgb": list(rgb), "name": name, "selection": "auto", "score": round(score, 2)}


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def resolved_style_notes(raw_style_notes: str) -> str:
    raw_style_notes = raw_style_notes.strip()
    if not raw_style_notes:
        return DEFAULT_STYLE
    return f"{DEFAULT_STYLE} Additional user/game style notes: {raw_style_notes}."


def draw_dashed_line(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int], *, fill: str) -> None:
    x1, y1 = start
    x2, y2 = end
    dash = 8
    gap = 6
    if x1 == x2:
        for y in range(min(y1, y2), max(y1, y2), dash + gap):
            draw.line((x1, y, x2, min(y + dash, max(y1, y2))), fill=fill)
        return
    for x in range(min(x1, x2), max(x1, x2), dash + gap):
        draw.line((x, y1, min(x + dash, max(x1, x2)), y2), fill=fill)


def create_layout_guide(path: Path, animation: dict[str, object], atlas: dict[str, int]) -> dict[str, object]:
    frames = int(animation["frames"])
    cell_width = atlas["cell_width"]
    cell_height = atlas["cell_height"]
    image = Image.new("RGB", (frames * cell_width, cell_height), "#f7f7f7")
    draw = ImageDraw.Draw(image)

    for index in range(frames):
        left = index * cell_width
        right = left + cell_width - 1
        draw.rectangle((left, 0, right, cell_height - 1), outline="#111111", width=2)
        safe_left = left + LAYOUT_GUIDE_SAFE_MARGIN_X
        safe_top = LAYOUT_GUIDE_SAFE_MARGIN_Y
        safe_right = right - LAYOUT_GUIDE_SAFE_MARGIN_X
        safe_bottom = cell_height - 1 - LAYOUT_GUIDE_SAFE_MARGIN_Y
        draw.rectangle((safe_left, safe_top, safe_right, safe_bottom), outline="#2f80ed", width=2)
        draw_dashed_line(draw, (left + cell_width // 2, safe_top), (left + cell_width // 2, safe_bottom), fill="#b8b8b8")
        draw_dashed_line(draw, (safe_left, cell_height // 2), (safe_right, cell_height // 2), fill="#b8b8b8")

    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return {
        "id": animation["id"],
        "path": str(path),
        "width": image.width,
        "height": image.height,
        "frames": frames,
        "cell_width": cell_width,
        "cell_height": cell_height,
        "usage": "layout guide input only; do not copy visible guide lines into generated sprite strips",
    }


def base_prompt(args: argparse.Namespace, atlas: dict[str, int]) -> str:
    asset_notes = args.asset_notes or "the character shown in the reference image(s)"
    return f"""Create a single clean canonical base sprite for the game asset `{args.asset_id}`.

Asset: {asset_notes}.
Style contract: {resolved_style_notes(args.style_notes)}

Use this prompt as an authoritative sprite-production spec. Preserve the game context and reference identity. Output one centered full-body character/object sprite pose only, on a perfectly flat pure {args.chroma_key["name"]} {args.chroma_key["hex"]} chroma-key background. The sprite must be fully visible, readable at {atlas["cell_width"]}x{atlas["cell_height"]}, and suitable as the canonical reference for animation rows. Do not include scenery, text, labels, borders, checkerboard transparency, detached effects, shadows, glows, or extra props not present in the reference unless explicitly requested. Do not use {args.chroma_key["hex"]} or colors close to that chroma key in the sprite."""


def row_prompt(args: argparse.Namespace, animation: dict[str, object], atlas: dict[str, int]) -> str:
    frames = int(animation["frames"])
    artifact_text = "\n".join(f"- {rule}" for rule in TRANSPARENCY_ARTIFACT_RULES)
    return f"""Create a single horizontal sprite strip for the game asset `{args.asset_id}` and animation `{animation["id"]}`.

Use the attached reference image(s) for asset identity and the attached base sprite image as the canonical design. Use the attached layout guide image only for frame count, slot spacing, centering, and safe padding. Do not copy the guide pixels. Do not simply repeat the still reference pose. Generate distinct animation poses that create a readable cycle.

Identity lock:
- Do not redesign the asset. Only change pose/action for the `{animation["id"]}` animation.
- Preserve the exact face/design language, proportions, markings, palette, outline treatment, equipment, props, and overall silhouette from the canonical base sprite.
- Keep every frame recognizably the same individual asset, not a related variant.
- Prefer a subtler animation over any change that mutates identity.

Output exactly {frames} separate animation frames arranged left-to-right in one single row.

Style contract: {resolved_style_notes(args.style_notes)}

Animation action: {animation["purpose"]}.
Looping behavior: {"loop cleanly" if animation.get("loop", True) else "play as a finite one-shot animation"}.

Transparency and artifact rules:
{artifact_text}

Layout requirements:
- Exactly {frames} complete frames, left to right, in one horizontal row.
- The attached layout guide shows the {frames} frame boxes and inner safe area. Follow its slot count, spacing, centering, and padding.
- Do not reproduce guide boxes, guide lines, center marks, labels, guide colors, or guide background.
- Treat the image as {frames} equal-width invisible frame slots. Each slot must contain exactly one complete pose.
- Use a perfectly flat pure {args.chroma_key["name"]} {args.chroma_key["hex"]} chroma-key background across the whole image.
- Keep every frame self-contained with safe padding. No body part, equipment, or effect should be clipped by the frame slot.
- Avoid motion blur. Use clear pose changes readable at {atlas["cell_width"]}x{atlas["cell_height"]}.
- Preserve the same silhouette, face/design, proportions, palette, material, equipment, and props across every frame."""


def make_jobs(run_dir: Path, copied_refs: list[dict[str, object]], animations: list[dict[str, object]]) -> list[dict[str, object]]:
    reference_inputs = [
        {"path": rel(Path(str(ref["copied_path"])), run_dir), "role": "sprite reference"}
        for ref in copied_refs
    ]
    jobs: list[dict[str, object]] = [
        {
            "id": "base",
            "kind": "base-sprite",
            "status": "pending",
            "prompt_file": "prompts/base-sprite.md",
            "input_images": reference_inputs,
            "output_path": "decoded/base.png",
            "depends_on": [],
            "generation_skill": "$imagegen",
            "requires_grounded_generation": bool(reference_inputs),
            "allow_prompt_only_generation": not reference_inputs,
            "recording_owner": "parent",
        }
    ]
    for animation in animations:
        animation_id = str(animation["id"])
        depends_on = ["base"]
        extra_inputs: list[dict[str, str]] = []
        mirror_policy: dict[str, object] = {}
        mirror = animation.get("mirror")
        if isinstance(mirror, dict):
            source_id = str(mirror["may_derive_from"])
            depends_on.append(source_id)
            extra_inputs.append({"path": f"decoded/{source_id}.png", "role": f"source animation reference for {animation_id}"})
            mirror_policy = dict(mirror)

        jobs.append(
            {
                "id": animation_id,
                "kind": "row-strip",
                "status": "pending",
                "prompt_file": f"prompts/rows/{animation_id}.md",
                "input_images": [
                    *reference_inputs,
                    {
                        "path": f"{LAYOUT_GUIDE_DIR}/{animation_id}.png",
                        "role": f"layout guide for {animation['frames']} frame slots; use for spacing only, do not copy guide lines",
                    },
                    {"path": CANONICAL_BASE_PATH, "role": "canonical identity reference"},
                    {"path": "decoded/base.png", "role": "approved base sprite"},
                    *extra_inputs,
                ],
                "output_path": f"decoded/{animation_id}.png",
                "depends_on": depends_on,
                "generation_skill": "$imagegen",
                "requires_grounded_generation": True,
                "allow_prompt_only_generation": False,
                "identity_reference_paths": [CANONICAL_BASE_PATH, "decoded/base.png"],
                "parallelizable_after": depends_on,
                "mirror_policy": mirror_policy,
                "recording_owner": "parent",
            }
        )
    return jobs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset-name", default="")
    parser.add_argument("--asset-id", default="")
    parser.add_argument("--display-name", default="")
    parser.add_argument("--description", default="")
    parser.add_argument("--reference", action="append", default=[])
    parser.add_argument("--output-dir", default="")
    parser.add_argument("--asset-notes", default="")
    parser.add_argument("--style-notes", default="")
    parser.add_argument("--animation-plan", default="")
    parser.add_argument("--cell-width", type=int)
    parser.add_argument("--cell-height", type=int)
    parser.add_argument("--columns", type=int)
    parser.add_argument("--chroma-key", default="auto")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    raw_reference_paths = [Path(raw_path).expanduser().resolve() for raw_path in args.reference]
    display_name = (args.display_name or args.asset_name or "").strip()
    if not display_name and args.asset_id:
        display_name = display_from_slug(args.asset_id)
    if not display_name and raw_reference_paths:
        display_name = display_from_slug(raw_reference_paths[0].stem)
    if not display_name:
        display_name = "Game Sprite"
    args.asset_id = slugify(args.asset_id or args.asset_name or display_name)
    if not args.asset_id:
        raise SystemExit("asset id must contain at least one letter or digit")
    args.display_name = display_name
    args.description = sentence(args.description or args.asset_notes or f"A game sprite asset for {display_name}.")
    args.asset_notes = (args.asset_notes or args.description.rstrip(".")).strip()

    plan = load_plan(
        args.animation_plan,
        cell_width=args.cell_width,
        cell_height=args.cell_height,
        columns=args.columns,
    )
    atlas = plan["atlas"]
    animations = plan["animations"]
    if not isinstance(atlas, dict) or not isinstance(animations, list):
        raise SystemExit("normalized animation plan is invalid")

    run_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else default_output_dir(args.asset_id).resolve()
    if run_dir.exists() and any(run_dir.iterdir()) and not args.force:
        raise SystemExit(f"{run_dir} already exists and is not empty; pass --force to reuse it")
    run_dir.mkdir(parents=True, exist_ok=True)

    ref_dir = run_dir / "references"
    row_prompt_dir = run_dir / "prompts" / "rows"
    for directory in [ref_dir, run_dir / "prompts", row_prompt_dir, run_dir / "decoded", run_dir / "qa"]:
        directory.mkdir(parents=True, exist_ok=True)

    copied_refs: list[dict[str, object]] = []
    copied_ref_paths: list[Path] = []
    for index, source in enumerate(raw_reference_paths, start=1):
        if not source.is_file():
            raise SystemExit(f"reference not found: {source}")
        suffix = source.suffix.lower() or ".png"
        copied = ref_dir / f"reference-{index:02d}{suffix}"
        shutil.copy2(source, copied)
        meta = image_metadata(copied)
        meta["source_path"] = str(source)
        meta["copied_path"] = str(copied)
        copied_refs.append(meta)
        copied_ref_paths.append(copied)

    args.chroma_key = choose_chroma_key(copied_ref_paths, args.chroma_key)
    layout_guides = [
        create_layout_guide(run_dir / LAYOUT_GUIDE_DIR / f"{animation['id']}.png", animation, atlas)
        for animation in animations
        if isinstance(animation, dict)
    ]

    request = {
        "schema_version": 1,
        "asset_id": args.asset_id,
        "display_name": args.display_name,
        "description": args.description,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "atlas": atlas,
        "animations": animations,
        "layout_guides": [{**guide, "path": rel(Path(str(guide["path"])), run_dir)} for guide in layout_guides],
        "references": copied_refs,
        "chroma_key": args.chroma_key,
        "asset_notes": args.asset_notes,
        "style_notes": args.style_notes,
        "default_style": DEFAULT_STYLE,
        "primary_generation_skill": "$imagegen",
    }
    write_json(run_dir / "sprite_request.json", request)
    write_json(run_dir / "animation_plan.json", plan)

    write_text(run_dir / "prompts" / "base-sprite.md", base_prompt(args, atlas))
    for animation in animations:
        if isinstance(animation, dict):
            write_text(row_prompt_dir / f"{animation['id']}.md", row_prompt(args, animation, atlas))

    jobs = {
        "schema_version": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "run_dir": str(run_dir),
        "primary_generation_skill": "$imagegen",
        "jobs": make_jobs(run_dir, copied_refs, [animation for animation in animations if isinstance(animation, dict)]),
    }
    write_json(run_dir / "imagegen-jobs.json", jobs)

    print(
        json.dumps(
            {
                "ok": True,
                "run_dir": str(run_dir),
                "request": str(run_dir / "sprite_request.json"),
                "animation_plan": str(run_dir / "animation_plan.json"),
                "jobs": str(run_dir / "imagegen-jobs.json"),
                "ready_jobs": ["base"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
