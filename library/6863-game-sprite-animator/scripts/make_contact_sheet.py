#!/usr/bin/env python3
"""Create a labeled contact sheet from a configured sprite atlas."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from sprite_config import load_request, request_animations, request_atlas

LABEL_HEIGHT = 22


def checker(size: tuple[int, int], square: int = 16) -> Image.Image:
    image = Image.new("RGB", size, "#ffffff")
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], square):
        for x in range(0, size[0], square):
            if (x // square + y // square) % 2:
                draw.rectangle((x, y, x + square - 1, y + square - 1), fill="#e8e8e8")
    return image


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atlas")
    parser.add_argument("--output", required=True)
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--scale", type=float, default=0.5)
    args = parser.parse_args()

    request = load_request(Path(args.run_dir).expanduser().resolve())
    atlas_config = request_atlas(request)
    animations = request_animations(request)
    with Image.open(Path(args.atlas).expanduser().resolve()) as opened:
        atlas = opened.convert("RGBA")

    cell_w = max(1, round(atlas_config["cell_width"] * args.scale))
    cell_h = max(1, round(atlas_config["cell_height"] * args.scale))
    width = atlas_config["columns"] * cell_w
    height = atlas_config["rows"] * (cell_h + LABEL_HEIGHT)
    sheet = Image.new("RGB", (width, height), "#f7f7f7")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    for animation in animations:
        row = int(animation["row"])
        used_count = int(animation["frames"])
        y = row * (cell_h + LABEL_HEIGHT)
        draw.rectangle((0, y, width, y + LABEL_HEIGHT - 1), fill="#111111")
        draw.text((6, y + 5), f"row {row}: {animation['id']}", fill="#ffffff", font=font)
        draw.text((max(6, width - 92), y + 5), f"{used_count} frames", fill="#ffffff", font=font)
        for column in range(atlas_config["columns"]):
            crop = atlas.crop(
                (
                    column * atlas_config["cell_width"],
                    row * atlas_config["cell_height"],
                    (column + 1) * atlas_config["cell_width"],
                    (row + 1) * atlas_config["cell_height"],
                )
            )
            crop = crop.resize((cell_w, cell_h), Image.Resampling.LANCZOS)
            bg = checker((cell_w, cell_h))
            bg.paste(crop, (0, 0), crop)
            x = column * cell_w
            sheet.paste(bg, (x, y + LABEL_HEIGHT))
            outline = "#18a058" if column < used_count else "#cc3344"
            draw.rectangle((x, y + LABEL_HEIGHT, x + cell_w - 1, y + LABEL_HEIGHT + cell_h - 1), outline=outline)
            draw.text((x + 4, y + LABEL_HEIGHT + 4), str(column), fill="#111111", font=font)

    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
