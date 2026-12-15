"""Validate a topic package before preview or rendering."""

from __future__ import annotations

import argparse
import json
import struct
from pathlib import Path


SUPPORTED_IMAGES = {".png", ".jpg", ".jpeg", ".webp"}
OVERLAPPING_TRANSITIONS = {"fade", "crossfade", "slide-left", "slide-right"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--video-id", required=True)
    parser.add_argument("--allow-missing-audio", action="store_true")
    return parser.parse_args()


def png_size(path: Path) -> tuple[int, int] | None:
    if path.suffix.lower() != ".png":
        return None
    with path.open("rb") as handle:
        header = handle.read(24)
    if len(header) >= 24 and header[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", header[16:24])
    return None


def public_path(project: Path, source: str) -> Path:
    return project / "public" / source.lstrip("/\\")


def main() -> None:
    args = parse_args()
    project = args.project.resolve()
    topic = project / "public" / "videos" / args.video_id
    manifest_path = topic / "video.json"
    errors: list[str] = []
    warnings: list[str] = []

    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("id") != args.video_id:
        errors.append("Manifest id must match its topic folder name.")
    if manifest.get("width") != 1080 or manifest.get("height") != 1920:
        errors.append("Shorts must use 1080x1920 dimensions.")
    if manifest.get("fps") != 30:
        warnings.append("The standard workflow uses 30 FPS.")

    scenes = manifest.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("Manifest requires at least one scene.")
        scenes = []

    total_seconds = 0.0
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            errors.append(f"Scene {index} must be an object.")
            continue
        source = scene.get("image")
        duration = scene.get("durationInSeconds")
        if not isinstance(source, str) or not source:
            errors.append(f"Scene {index} requires an image path.")
            continue
        path = public_path(project, source)
        if path.suffix.lower() not in SUPPORTED_IMAGES:
            errors.append(f"Unsupported image type in scene {index}: {path.suffix}")
        if not path.is_file():
            errors.append(f"Missing scene image: {path}")
        else:
            dimensions = png_size(path)
            if dimensions and dimensions != (1080, 1920):
                errors.append(f"Scene {index} PNG is {dimensions[0]}x{dimensions[1]}, expected 1080x1920.")
        if not isinstance(duration, (int, float)) or duration <= 0:
            errors.append(f"Scene {index} duration must be positive.")
        else:
            total_seconds += float(duration)
        transition = scene.get("transition", {})
        if isinstance(transition, dict) and transition.get("type") in OVERLAPPING_TRANSITIONS:
            transition_duration = float(transition.get("durationInSeconds", 0.18))
            total_seconds -= transition_duration

    audio = manifest.get("audio")
    if isinstance(audio, dict) and isinstance(audio.get("src"), str):
        audio_path = public_path(project, audio["src"])
        optional = bool(audio.get("optional"))
        if not audio_path.is_file() and not (optional or args.allow_missing_audio):
            errors.append(f"Missing voiceover: {audio_path}")

    for required in ("content.json", "narration.txt", "publishing.md", "sources/SOURCES.md"):
        if not (topic / required).is_file():
            errors.append(f"Missing topic artifact: {topic / required}")

    if total_seconds < 15:
        warnings.append(f"Video is only {total_seconds:.2f}s; the target range starts near 15s.")
    if total_seconds > 45:
        warnings.append(f"Video is {total_seconds:.2f}s; review pacing for a concise Short.")

    for warning in warnings:
        print(f"WARNING: {warning}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        raise SystemExit(1)
    print(f"Validated {args.video_id}: {len(scenes)} scenes, {total_seconds:.2f}s")


if __name__ == "__main__":
    main()
