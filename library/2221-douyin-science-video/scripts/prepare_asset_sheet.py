#!/usr/bin/env python3
"""Validate and crop single/3/6/9-cell source art without touching the source sheet."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


MIN_CLEARANCE_PX = 16
ALLOWED_LAYOUTS = {
    1: {(1, 1)},
    3: {(1, 3), (3, 1)},
    6: {(2, 3), (3, 2)},
    9: {(3, 3)},
}


def integer(value, name, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name}: expected integer >= {minimum}")
    return value


def resolve(root, name):
    path = Path(name)
    return path if path.is_absolute() else root / path


def rgb(value):
    if not isinstance(value, str) or len(value) != 7 or not value.startswith("#"):
        raise ValueError("backgroundColor must be #RRGGBB")
    try:
        return tuple(int(value[index:index + 2], 16) for index in (1, 3, 5))
    except ValueError as exc:
        raise ValueError("backgroundColor must be #RRGGBB") from exc


def crop_rects(width, height, rows, columns, outer, gutter):
    usable_width = width - 2 * outer - (columns - 1) * gutter
    usable_height = height - 2 * outer - (rows - 1) * gutter
    if usable_width <= 0 or usable_height <= 0:
        raise ValueError("source sheet padding and gutters leave no cell area")
    if usable_width % columns or usable_height % rows:
        raise ValueError("source sheet dimensions must divide into equal cells")
    cell_width, cell_height = usable_width // columns, usable_height // rows
    return {
        (row, column): [
            outer + column * (cell_width + gutter),
            outer + row * (cell_height + gutter),
            cell_width,
            cell_height,
        ]
        for row in range(rows)
        for column in range(columns)
    }


def read_binary_mask(path, expected_size):
    with Image.open(path) as image:
        if image.size != expected_size:
            raise ValueError(f"{path}: content mask must match source sheet")
        mask = np.array(image.convert("L"))
    values = set(np.unique(mask).tolist())
    if not values.issubset({0, 255}):
        raise ValueError(f"{path}: content mask must be binary grayscale")
    return mask > 0


def validate_source_assets(manifest, root, write_outputs=False):
    assets = manifest.get("sourceAssets")
    if not isinstance(assets, list) or not assets:
        raise ValueError("sourceAssets must be a nonempty list")
    asset_ids, cell_ids, output_paths = set(), set(), set()
    input_paths = set()
    for asset in assets:
        input_paths.add(resolve(root, asset["file"]).resolve())
        for cell in asset.get("cells") or []:
            input_paths.add(resolve(root, cell["contentMaskFile"]).resolve())
    pending, written = [], []
    for asset in assets:
        asset_id = asset.get("id")
        if not isinstance(asset_id, str) or not asset_id or asset_id in asset_ids:
            raise ValueError("source asset IDs must be nonempty and unique")
        asset_ids.add(asset_id)
        source_path = resolve(root, asset["file"])
        with Image.open(source_path) as source_image:
            source = source_image.convert("RGBA")
            width, height = source.size
        source_pixels = np.array(source)
        if asset.get("size") != [width, height]:
            raise ValueError(f"{asset_id}: declared size differs from source sheet")
        rows = integer(asset["rows"], f"{asset_id}.rows", 1)
        columns = integer(asset["columns"], f"{asset_id}.columns", 1)
        cells = asset.get("cells")
        if not isinstance(cells, list) or len(cells) not in ALLOWED_LAYOUTS:
            raise ValueError(f"{asset_id}: only 1, 3, 6 or 9 cells are allowed")
        if (rows, columns) not in ALLOWED_LAYOUTS[len(cells)]:
            raise ValueError(f"{asset_id}: invalid {rows}x{columns} layout for {len(cells)} cells")
        expected_mode = "single" if len(cells) == 1 else "grid"
        if asset.get("mode") != expected_mode:
            raise ValueError(f"{asset_id}: mode must be {expected_mode}")
        outer = integer(asset["outerPaddingPx"], f"{asset_id}.outerPaddingPx", MIN_CLEARANCE_PX)
        gutter = integer(asset["gutterPx"], f"{asset_id}.gutterPx", MIN_CLEARANCE_PX)
        safe = integer(asset["cellSafeInsetPx"], f"{asset_id}.cellSafeInsetPx", MIN_CLEARANCE_PX)
        expected_rects = crop_rects(width, height, rows, columns, outer, gutter)
        occupied = np.zeros((height, width), bool)
        seen_positions = set()
        for cell in cells:
            cell_id = cell.get("id")
            if not isinstance(cell_id, str) or not cell_id or cell_id in cell_ids:
                raise ValueError("source asset cell IDs must be nonempty and globally unique")
            cell_ids.add(cell_id)
            row = integer(cell["row"], f"{cell_id}.row")
            column = integer(cell["column"], f"{cell_id}.column")
            position = (row, column)
            if position not in expected_rects or position in seen_positions:
                raise ValueError(f"{cell_id}: duplicate or out-of-range grid position")
            seen_positions.add(position)
            rect = cell.get("cropRect")
            if rect != expected_rects[position]:
                raise ValueError(f"{cell_id}: cropRect must match the regular grid cell")
            x, y, cell_width, cell_height = rect
            if cell_width <= 2 * safe or cell_height <= 2 * safe:
                raise ValueError(f"{cell_id}: safe inset leaves no usable content area")
            mask_path = resolve(root, cell["contentMaskFile"])
            content = read_binary_mask(mask_path, (width, height))
            inside = np.zeros_like(content)
            inside[y:y + cell_height, x:x + cell_width] = True
            if np.any(content & ~inside):
                raise ValueError(f"{cell_id}: content mask crosses its crop cell")
            safe_area = np.zeros_like(content)
            safe_area[y + safe:y + cell_height - safe, x + safe:x + cell_width - safe] = True
            if not np.any(content):
                raise ValueError(f"{cell_id}: content mask is empty")
            if np.any(content & ~safe_area):
                raise ValueError(f"{cell_id}: visible content enters the {safe}px cell safety inset")
            if np.any(occupied & content):
                raise ValueError(f"{cell_id}: content mask overlaps another cell")
            occupied |= content
            for field in ("semanticObjectId", "targetPanelId", "targetRegionId"):
                if not isinstance(cell.get(field), str) or not cell[field]:
                    raise ValueError(f"{cell_id}: {field} is required")
            output_path = resolve(root, cell["outputFile"]).resolve()
            output_mask_path = resolve(root, cell["outputMaskFile"]).resolve()
            for output in (output_path, output_mask_path):
                if output in output_paths or output in input_paths:
                    raise ValueError(f"{cell_id}: output paths must be unique and not overwrite inputs")
                output_paths.add(output)
            if write_outputs:
                cell_image = source.crop((x, y, x + cell_width, y + cell_height))
                cell_mask = (content[y:y + cell_height, x:x + cell_width] * 255).astype(np.uint8)
                rgba = np.array(cell_image)
                rgba[:, :, 3] = np.minimum(rgba[:, :, 3], cell_mask)
                pending.append((output_path, output_mask_path, rgba, cell_mask))
        if seen_positions != set(expected_rects):
            raise ValueError(f"{asset_id}: every grid position must have exactly one cell")
        background = np.array(rgb(asset["backgroundColor"]), np.uint8)
        outside = ~occupied
        opaque_outside = outside & (source_pixels[:, :, 3] > 0)
        non_background = np.any(source_pixels[:, :, :3] != background, axis=2)
        if np.any(opaque_outside & non_background):
            raise ValueError(f"{asset_id}: unmasked visible content exists in padding, gutters or cell background")
    for output_path, output_mask_path, rgba, cell_mask in pending:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_mask_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(rgba, "RGBA").save(output_path)
        Image.fromarray(cell_mask, "L").save(output_mask_path)
        written.extend([output_path, output_mask_path])
    return written


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--check", action="store_true", help="validate without writing cell files")
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text())
        written = validate_source_assets(manifest, args.root, write_outputs=not args.check)
        if args.check:
            print("MECHANICALLY VALID: source asset sheets, gutters, safety insets and crop rectangles")
        else:
            print(f"MECHANICALLY VALID: wrote {len(written)} cropped asset files")
    except (ValueError, KeyError, TypeError, OSError, json.JSONDecodeError) as exc:
        parser.exit(1, f"asset-sheet: {exc}\n")


if __name__ == "__main__":
    main()
