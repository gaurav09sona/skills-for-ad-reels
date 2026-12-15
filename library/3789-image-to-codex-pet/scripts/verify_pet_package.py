#!/usr/bin/env python3
"""Validate the outer package contract of a Codex Pet.

This intentionally complements rather than replaces the official hatch-pet
validation pipeline. It uses only the Python standard library for manifest and
image-dimension checks, and performs alpha/cell checks when Pillow is present.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

EXPECTED_WIDTH = 1536
EXPECTED_HEIGHT = 1872
CELL_WIDTH = 192
CELL_HEIGHT = 208
ROWS = 9
COLUMNS = 8
USED_FRAMES = (6, 8, 8, 4, 5, 8, 6, 6, 6)
REQUIRED_MANIFEST_KEYS = ("id", "displayName", "description", "spritesheetPath")


@dataclass
class Result:
    errors: list[str]
    warnings: list[str]
    details: dict[str, Any]

    @property
    def ok(self) -> bool:
        return not self.errors


def _read_png_size(data: bytes) -> tuple[int, int]:
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a valid PNG header")
    if data[12:16] != b"IHDR":
        raise ValueError("PNG IHDR chunk is missing")
    return struct.unpack(">II", data[16:24])


def _u24_le(data: bytes) -> int:
    if len(data) != 3:
        raise ValueError("expected exactly three bytes")
    return data[0] | (data[1] << 8) | (data[2] << 16)


def _read_webp_size(data: bytes) -> tuple[int, int]:
    if len(data) < 16 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("not a valid WebP RIFF header")

    offset = 12
    while offset + 8 <= len(data):
        fourcc = data[offset : offset + 4]
        chunk_size = struct.unpack("<I", data[offset + 4 : offset + 8])[0]
        payload_start = offset + 8
        payload_end = payload_start + chunk_size
        if payload_end > len(data):
            raise ValueError("truncated WebP chunk")
        payload = data[payload_start:payload_end]

        if fourcc == b"VP8X":
            if len(payload) < 10:
                raise ValueError("truncated VP8X header")
            width = 1 + _u24_le(payload[4:7])
            height = 1 + _u24_le(payload[7:10])
            return width, height

        if fourcc == b"VP8 ":
            if len(payload) < 10 or payload[3:6] != b"\x9d\x01\x2a":
                raise ValueError("invalid VP8 frame header")
            width = struct.unpack("<H", payload[6:8])[0] & 0x3FFF
            height = struct.unpack("<H", payload[8:10])[0] & 0x3FFF
            return width, height

        if fourcc == b"VP8L":
            if len(payload) < 5 or payload[0] != 0x2F:
                raise ValueError("invalid VP8L frame header")
            packed = int.from_bytes(payload[1:5], "little")
            width = 1 + (packed & 0x3FFF)
            height = 1 + ((packed >> 14) & 0x3FFF)
            return width, height

        offset = payload_end + (chunk_size & 1)

    raise ValueError("WebP image chunk not found")


def read_image_size(path: Path) -> tuple[int, int, str]:
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        width, height = _read_png_size(data)
        return width, height, "PNG"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        width, height = _read_webp_size(data)
        return width, height, "WebP"
    raise ValueError("unsupported image format; expected PNG or WebP")


def validate_with_pillow(path: Path, result: Result) -> None:
    try:
        from PIL import Image  # type: ignore
    except Exception:
        result.warnings.append(
            "Pillow is unavailable; skipped per-cell alpha and non-empty checks. "
            "The official hatch-pet validator must still be used."
        )
        return

    try:
        with Image.open(path) as image:
            rgba = image.convert("RGBA")
            if rgba.size != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                return

            for row, used_count in enumerate(USED_FRAMES):
                for col in range(COLUMNS):
                    left = col * CELL_WIDTH
                    top = row * CELL_HEIGHT
                    cell = rgba.crop((left, top, left + CELL_WIDTH, top + CELL_HEIGHT))
                    alpha = cell.getchannel("A")
                    alpha_min, alpha_max = alpha.getextrema()
                    if col < used_count:
                        if alpha_max == 0:
                            result.errors.append(
                                f"row {row} col {col} is a used cell but is fully transparent"
                            )
                    else:
                        if alpha_max != 0 or alpha_min != 0:
                            result.errors.append(
                                f"row {row} col {col} is unused but is not fully transparent"
                            )
    except Exception as exc:
        result.errors.append(f"Pillow could not inspect atlas pixels: {exc}")


def validate_package(pet_dir: Path) -> Result:
    result = Result(errors=[], warnings=[], details={})
    pet_dir = pet_dir.expanduser().resolve()
    result.details["package_dir"] = str(pet_dir)

    if not pet_dir.is_dir():
        result.errors.append(f"package directory does not exist: {pet_dir}")
        return result

    manifest_path = pet_dir / "pet.json"
    if not manifest_path.is_file():
        result.errors.append(f"missing manifest: {manifest_path}")
        return result

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        result.errors.append(f"pet.json is not valid UTF-8 JSON: {exc}")
        return result

    if not isinstance(manifest, dict):
        result.errors.append("pet.json root must be a JSON object")
        return result

    for key in REQUIRED_MANIFEST_KEYS:
        value = manifest.get(key)
        if not isinstance(value, str) or not value.strip():
            result.errors.append(f"pet.json field {key!r} must be a non-empty string")

    pet_id = manifest.get("id")
    if isinstance(pet_id, str) and pet_id and pet_id != pet_dir.name:
        result.errors.append(
            f"manifest id {pet_id!r} does not match package folder {pet_dir.name!r}"
        )

    sprite_rel = manifest.get("spritesheetPath")
    if not isinstance(sprite_rel, str) or not sprite_rel.strip():
        return result

    sprite_candidate = Path(sprite_rel)
    if sprite_candidate.is_absolute():
        result.errors.append("spritesheetPath must be relative to the package directory")
        return result

    sprite_path = (pet_dir / sprite_candidate).resolve()
    try:
        sprite_path.relative_to(pet_dir)
    except ValueError:
        result.errors.append("spritesheetPath escapes the package directory")
        return result

    if not sprite_path.is_file():
        result.errors.append(f"spritesheet file does not exist: {sprite_path}")
        return result

    result.details["manifest"] = str(manifest_path)
    result.details["spritesheet"] = str(sprite_path)
    result.details["pet_id"] = pet_id
    result.details["display_name"] = manifest.get("displayName")

    try:
        width, height, image_format = read_image_size(sprite_path)
        result.details["image_format"] = image_format
        result.details["dimensions"] = [width, height]
        if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
            result.errors.append(
                f"atlas dimensions are {width}x{height}; expected "
                f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
            )
    except Exception as exc:
        result.errors.append(f"could not read sprite atlas dimensions: {exc}")
        return result

    validate_with_pillow(sprite_path, result)
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a Codex Pet package directory."
    )
    parser.add_argument("pet_dir", type=Path, help="Path containing pet.json and spritesheet")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print machine-readable JSON instead of a human summary.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    result = validate_package(args.pet_dir)
    payload = {
        "ok": result.ok,
        "errors": result.errors,
        "warnings": result.warnings,
        "details": result.details,
    }

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print("PASS" if result.ok else "FAIL")
        for key, value in result.details.items():
            print(f"{key}: {value}")
        for warning in result.warnings:
            print(f"warning: {warning}", file=sys.stderr)
        for error in result.errors:
            print(f"error: {error}", file=sys.stderr)

    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
