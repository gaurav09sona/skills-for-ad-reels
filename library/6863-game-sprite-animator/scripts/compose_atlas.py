#!/usr/bin/env python3
"""Compose a configured game sprite atlas from extracted frames."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image

from sprite_config import load_request, request_animations, request_atlas

IMAGE_SUFFIXES = {".png", ".webp", ".jpg", ".jpeg"}


def image_files(path: Path) -> list[Path]:
    return sorted(p for p in path.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)


def find_row_frames(root: Path, animation_id: str, row_index: int) -> list[Path]:
    candidates = [
        root / animation_id,
        root / f"row-{row_index}",
        root / f"row{row_index}",
        root / f"{row_index}-{animation_id}",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            files = image_files(candidate)
            if files:
                return files
    files: list[Path] = []
    for pattern in (f"{animation_id}_*", f"{animation_id}-*", f"row{row_index}_*", f"row-{row_index}-*"):
        files.extend(p for p in root.glob(pattern) if p.suffix.lower() in IMAGE_SUFFIXES)
    return sorted(set(files))


def paste_centered(
    atlas_image: Image.Image,
    source: Image.Image,
    *,
    row: int,
    column: int,
    cell_width: int,
    cell_height: int,
) -> None:
    frame = source.convert("RGBA")
    if frame.size != (cell_width, cell_height):
        frame.thumbnail((cell_width, cell_height), Image.Resampling.LANCZOS)
    left = column * cell_width + (cell_width - frame.width) // 2
    top = row * cell_height + (cell_height - frame.height) // 2
    atlas_image.alpha_composite(frame, (left, top))


def compose_from_frames(root: Path, request: dict[str, object]) -> Image.Image:
    atlas = request_atlas(request)
    animations = request_animations(request)
    output = Image.new("RGBA", (atlas["width"], atlas["height"]), (0, 0, 0, 0))
    for animation in animations:
        animation_id = str(animation["id"])
        row = int(animation["row"])
        frame_count = int(animation["frames"])
        files = find_row_frames(root, animation_id, row)
        if len(files) < frame_count:
            raise SystemExit(
                f"{animation_id} row needs {frame_count} frames, found {len(files)} under {root}"
            )
        for column, frame_path in enumerate(files[:frame_count]):
            with Image.open(frame_path) as frame:
                paste_centered(
                    output,
                    frame,
                    row=row,
                    column=column,
                    cell_width=atlas["cell_width"],
                    cell_height=atlas["cell_height"],
                )
    return output


def save_outputs(atlas: Image.Image, output: Path, webp_output: Path | None) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(output)
    if webp_output is not None:
        webp_output.parent.mkdir(parents=True, exist_ok=True)
        atlas.save(webp_output, format="WEBP", lossless=True, quality=100, method=6)


def write_manifest(path: Path, request: dict[str, object], spritesheet: Path) -> None:
    atlas = request_atlas(request)
    animations = []
    for animation in request_animations(request):
        row = int(animation["row"])
        frame_count = int(animation["frames"])
        frames = []
        for column in range(frame_count):
            frames.append(
                {
                    "index": column,
                    "x": column * atlas["cell_width"],
                    "y": row * atlas["cell_height"],
                    "width": atlas["cell_width"],
                    "height": atlas["cell_height"],
                    "duration_ms": animation["durations_ms"][column],
                }
            )
        animations.append(
            {
                "id": animation["id"],
                "row": row,
                "frames": frames,
                "loop": animation.get("loop", True),
                "purpose": animation.get("purpose", ""),
            }
        )

    manifest = {
        "schema_version": 1,
        "asset_id": request.get("asset_id"),
        "display_name": request.get("display_name"),
        "spritesheet": spritesheet.name,
        "background": "transparent",
        "atlas": atlas,
        "animations": animations,
    }
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--webp-output")
    parser.add_argument("--manifest-output")
    args = parser.parse_args()

    frames_root = Path(args.frames_root).expanduser().resolve()
    request = load_request(frames_root.parent)
    atlas = compose_from_frames(frames_root, request)
    output = Path(args.output).expanduser().resolve()
    webp_output = Path(args.webp_output).expanduser().resolve() if args.webp_output else None
    save_outputs(atlas, output, webp_output)

    manifest_output = (
        Path(args.manifest_output).expanduser().resolve()
        if args.manifest_output
        else output.parent / "animations.json"
    )
    write_manifest(manifest_output, request, webp_output or output)
    print(f"wrote {output}")
    if webp_output:
        print(f"wrote {webp_output}")
    print(f"wrote {manifest_output}")


if __name__ == "__main__":
    main()
