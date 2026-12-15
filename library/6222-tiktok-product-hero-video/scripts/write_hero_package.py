#!/usr/bin/env python3
"""Write a five-second product Hero Video package."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path


TIMESTAMP_PATTERN = re.compile(r"\d{8}-\d{6}")
ISO_BASE_MEDIA_IMAGE_BRANDS = {
    b"avif",
    b"avis",
    b"heic",
    b"heix",
    b"hevc",
    b"hevx",
    b"mif1",
    b"msf1",
}


def require_text(payload: dict, field: str) -> str:
    value = payload.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a non-empty string")
    return value.strip()


def optional_text(payload: dict, field: str) -> str | None:
    value = payload.get(field)
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"'{field}' must be a string when provided")
    return value.strip() or None


def detect_image_type(path: Path) -> str | None:
    with path.open("rb") as image_file:
        header = image_file.read(64)
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if header.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if header.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    if header.startswith((b"II*\x00", b"MM\x00*")):
        return "tiff"
    if header.startswith(b"BM"):
        return "bmp"
    if header.startswith(b"RIFF") and header[8:12] == b"WEBP":
        return "webp"
    if header[4:8] == b"ftyp":
        brands = {header[index:index + 4] for index in range(8, len(header) - 3, 4)}
        if brands & ISO_BASE_MEDIA_IMAGE_BRANDS:
            return "avif/heif"
    return None


def require_image_path(value: object, field: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{field}' must be a non-empty path")
    path = Path(value).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Asset not found for '{field}': {path}")
    if detect_image_type(path) is None:
        raise ValueError(
            f"'{field}' must be a PNG, JPEG, GIF, TIFF, BMP, WebP, AVIF, or HEIF image: {path}"
        )
    return path


def require_paths(value: object, field: str) -> list[Path]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"'{field}' must be a non-empty list of paths")
    return [require_image_path(item, field) for item in value]


def optional_paths(value: object, field: str) -> list[Path]:
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"'{field}' must be a list of paths")
    return [require_image_path(item, field) for item in value]


def require_int(payload: dict, field: str, minimum: int, maximum: int) -> int:
    value = payload.get(field)
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"'{field}' must be an integer")
    if not minimum <= value <= maximum:
        raise ValueError(f"'{field}' must be between {minimum} and {maximum}")
    return value


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.strip().lower())
    return re.sub(r"-{2,}", "-", slug).strip("-") or "product"


def require_timestamp(value: str) -> str:
    timestamp = value or datetime.now().strftime("%Y%m%d-%H%M%S")
    if TIMESTAMP_PATTERN.fullmatch(timestamp) is None:
        raise ValueError("'--timestamp' must use YYYYMMDD-HHMMSS format")
    return timestamp


def require_output_path(project_root: Path, directory_name: str) -> Path:
    output_root = (project_root / "prompt-outputs").resolve()
    output_dir = (output_root / directory_name).resolve()
    if not output_dir.is_relative_to(output_root):
        raise ValueError("Output directory must remain inside 'prompt-outputs'")
    return output_dir


def copy_asset(source: Path, output_dir: Path, prefix: str = "") -> Path:
    destination = output_dir / f"{prefix}{source.name}"
    if source.resolve() != destination.resolve():
        shutil.copy2(source, destination)
    return destination


def write_markdown(path: Path, heading: str, content: str) -> None:
    path.write_text(f"# {heading}\n\n{content.rstrip()}\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json", help="Path to the package input JSON")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--timestamp", default="")
    args = parser.parse_args()

    input_path = Path(args.input_json).expanduser().resolve()
    payload = json.loads(input_path.read_text(encoding="utf-8"))

    product_name = require_text(payload, "product_name")
    analysis = require_text(payload, "analysis_content")
    hook = require_text(payload, "hook_content")
    hero_prompt = require_text(payload, "hero_prompt_content")
    motion_prompt = require_text(payload, "motion_prompt_content")
    audio_direction = require_text(payload, "audio_direction_content")
    target_model = optional_text(payload, "target_model")
    product_fidelity = optional_text(payload, "product_fidelity") or "strict_fidelity"
    realism_mode = optional_text(payload, "realism_mode") or "real_world_ugc"
    composition_method = optional_text(payload, "composition_method") or "exact_asset_composite"
    if product_fidelity != "strict_fidelity":
        raise ValueError("'product_fidelity' must be 'strict_fidelity'")
    if realism_mode != "real_world_ugc":
        raise ValueError("'realism_mode' must be 'real_world_ugc'")
    interaction_mode = require_text(payload, "interaction_mode")
    interaction_action = require_text(payload, "interaction_action")
    audio_mode = optional_text(payload, "audio_mode") or "native_dialogue"
    if audio_mode != "native_dialogue":
        raise ValueError("'audio_mode' must be 'native_dialogue'")
    dialogue_language = require_text(payload, "dialogue_language")
    accent = require_text(payload, "accent")
    voice_profile = require_text(payload, "voice_profile")
    hero_qc = require_text(payload, "hero_qc_content")
    hero_attempt_count = require_int(payload, "hero_attempt_count", 1, 3)
    allowed_interaction_modes = {
        "held_in_hand",
        "used_by_creator",
        "placed_beside_creator",
        "worn_by_creator",
        "foreground_display",
    }
    if interaction_mode not in allowed_interaction_modes:
        allowed = ", ".join(sorted(allowed_interaction_modes))
        raise ValueError(f"'interaction_mode' must be one of: {allowed}")
    product_images = require_paths(payload.get("product_image_paths"), "product_image_paths")
    hero_image = require_image_path(payload.get("hero_image_path"), "hero_image_path")
    rejected_hero_images = optional_paths(
        payload.get("rejected_hero_image_paths"),
        "rejected_hero_image_paths",
    )
    if hero_attempt_count != len(rejected_hero_images) + 1:
        raise ValueError(
            "'hero_attempt_count' must equal rejected Hero Image count plus one"
        )

    timestamp = require_timestamp(args.timestamp)
    project_root = Path(args.project_root).expanduser().resolve()
    output_dir = require_output_path(
        project_root,
        f"{slugify(product_name)}-hero-{timestamp}",
    )
    output_dir.mkdir(parents=True, exist_ok=False)

    copied_products = [copy_asset(path, output_dir, f"product-reference-{index}-") for index, path in enumerate(product_images, 1)]
    copied_hero = copy_asset(hero_image, output_dir, "hero-image-")
    copied_rejected_heroes = [
        copy_asset(path, output_dir, f"rejected-hero-attempt-{index}-")
        for index, path in enumerate(rejected_hero_images, 1)
    ]

    files = {
        "analysis": output_dir / "analysis.md",
        "hook": output_dir / "hook.md",
        "hero_image_prompt": output_dir / "hero-image-prompt.md",
        "hero_image_qc": output_dir / "hero-image-qc.md",
        "audio_direction": output_dir / "audio-direction.md",
        "video_motion_prompt": output_dir / "video-motion-prompt.md",
    }
    write_markdown(files["analysis"], "Visual and Marketing Analysis", analysis)
    write_markdown(files["hook"], "Five-Second Hook", hook)
    write_markdown(files["hero_image_prompt"], "Hero Image Prompt", hero_prompt)
    write_markdown(files["hero_image_qc"], "Hero Image Quality Check", hero_qc)
    write_markdown(files["audio_direction"], "Native Dialogue Direction", audio_direction)
    write_markdown(files["video_motion_prompt"], "Five-Second Video Motion Prompt", motion_prompt)

    manifest = {
        "video_type": "product_hero_static_to_motion",
        "duration_seconds": 5,
        "product_name": product_name,
        "target_model": target_model,
        "product_fidelity": product_fidelity,
        "realism_mode": realism_mode,
        "composition_method": composition_method,
        "interaction_mode": interaction_mode,
        "interaction_action": interaction_action,
        "audio_mode": audio_mode,
        "dialogue_language": dialogue_language,
        "accent": accent,
        "voice_profile": voice_profile,
        "hero_retry_limit": 3,
        "hero_attempt_count": hero_attempt_count,
        "output_dir": output_dir.name,
        "product_reference_images": [path.name for path in copied_products],
        "hero_image": copied_hero.name,
        "rejected_hero_images": [path.name for path in copied_rejected_heroes],
        "files": {name: path.name for name, path in files.items()},
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    result = {
        **manifest,
        "output_dir": str(output_dir),
        "manifest": str(manifest_path),
    }
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
