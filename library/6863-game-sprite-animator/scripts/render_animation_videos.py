#!/usr/bin/env python3
"""Render configured sprite animation videos from an atlas using ffmpeg."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from sprite_config import load_request, request_animations, request_atlas


def checker(size: tuple[int, int], square: int = 16) -> Image.Image:
    image = Image.new("RGB", size, "#ffffff")
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], square):
        for x in range(0, size[0], square):
            if (x // square + y // square) % 2:
                draw.rectangle((x, y, x + square - 1, y + square - 1), fill="#e8e8e8")
    return image


def shell_quote_for_concat(path: Path) -> str:
    return "'" + str(path).replace("'", "'\\''") + "'"


def render_animation(
    atlas_image: Image.Image,
    animation: dict[str, object],
    atlas: dict[str, int],
    output_dir: Path,
    loops: int,
    scale: int,
    ffmpeg: str,
) -> None:
    animation_id = str(animation["id"])
    row = int(animation["row"])
    durations = [int(value) for value in animation["durations_ms"]]
    with tempfile.TemporaryDirectory(prefix=f"sprite-{animation_id}-") as temp_raw:
        temp = Path(temp_raw)
        frame_paths: list[Path] = []
        for column in range(len(durations)):
            crop = atlas_image.crop(
                (
                    column * atlas["cell_width"],
                    row * atlas["cell_height"],
                    (column + 1) * atlas["cell_width"],
                    (row + 1) * atlas["cell_height"],
                )
            ).convert("RGBA")
            bg = checker((atlas["cell_width"], atlas["cell_height"]))
            bg.paste(crop, (0, 0), crop)
            frame_path = temp / f"{animation_id}-{column:02d}.png"
            bg.save(frame_path)
            frame_paths.append(frame_path)

        concat_path = temp / f"{animation_id}.ffconcat"
        lines = ["ffconcat version 1.0"]
        sequence: list[tuple[Path, int]] = []
        for _ in range(loops):
            sequence.extend(zip(frame_paths, durations, strict=True))
        for frame_path, duration_ms in sequence:
            lines.append(f"file {shell_quote_for_concat(frame_path)}")
            lines.append(f"duration {duration_ms / 1000:.3f}")
        lines.append(f"file {shell_quote_for_concat(sequence[-1][0])}")
        concat_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

        output = output_dir / f"{animation_id}.mp4"
        command = [
            ffmpeg,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_path),
            "-vf",
            f"scale={atlas['cell_width'] * scale}:{atlas['cell_height'] * scale}:flags=lanczos,format=yuv420p",
            "-movflags",
            "+faststart",
            str(output),
        ]
        subprocess.run(command, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--loops", type=int, default=4)
    parser.add_argument("--scale", type=int, default=2)
    parser.add_argument("--ffmpeg", default=shutil.which("ffmpeg") or "ffmpeg")
    args = parser.parse_args()

    request = load_request(Path(args.run_dir).expanduser().resolve())
    atlas = request_atlas(request)
    animations = request_animations(request)
    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    with Image.open(Path(args.atlas).expanduser().resolve()) as opened:
        atlas_image = opened.convert("RGBA")

    for animation in animations:
        render_animation(atlas_image, animation, atlas, output_dir, args.loops, args.scale, args.ffmpeg)
    print(f"wrote videos to {output_dir}")


if __name__ == "__main__":
    main()
