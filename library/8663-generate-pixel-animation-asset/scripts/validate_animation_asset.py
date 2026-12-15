#!/usr/bin/env python3
"""Validate a game-ready pixel animation frame package."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

try:
    from PIL import Image
except ImportError:  # pragma: no cover - optional validation
    Image = None  # type: ignore[assignment]


def has_png_signature(path: Path) -> bool:
    with path.open("rb") as handle:
        return handle.read(8) == PNG_SIGNATURE


def inspect_alpha(path: Path) -> tuple[bool, str]:
    if Image is None:
        return True, "Pillow unavailable; skipped alpha inspection."
    with Image.open(path) as image:
        if image.width <= 0 or image.height <= 0:
            return False, "Frame has invalid dimensions."
        alpha_capable = image.mode in {"RGBA", "LA"} or "transparency" in image.info
        return alpha_capable, f"{image.width}x{image.height} {image.mode}"


def validate_manifest(frames_root: Path, manifest_path: Path, gifs_dir: Path | None) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    checked_frames: list[str] = []

    if not manifest_path.exists():
        errors.append(f"Missing manifest: {manifest_path}")
        return {"ok": False, "errors": errors, "warnings": warnings, "frames": checked_frames}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    actions = manifest.get("actions") if isinstance(manifest, dict) else None
    if not isinstance(actions, dict) or not actions:
        errors.append("Manifest must contain a non-empty actions object.")
        return {"ok": False, "errors": errors, "warnings": warnings, "frames": checked_frames}

    for action_name, action in actions.items():
        if not isinstance(action, dict):
            errors.append(f"Action {action_name!r} must be an object.")
            continue

        frame_refs = action.get("frames")
        if not isinstance(frame_refs, list) or not frame_refs:
            errors.append(f"Action {action_name!r} must contain at least one frame.")
            continue

        if "speed" not in action:
            warnings.append(f"Action {action_name!r} has no speed; runtime may need a default.")

        for frame_ref in frame_refs:
            frame_path = frames_root / str(frame_ref)
            checked_frames.append(str(frame_path))
            if not frame_path.exists():
                errors.append(f"Missing frame for {action_name!r}: {frame_ref}")
                continue
            if frame_path.suffix.lower() != ".png":
                errors.append(f"Frame is not a PNG path: {frame_ref}")
                continue
            if not has_png_signature(frame_path):
                errors.append(f"Frame does not have a PNG signature: {frame_ref}")
                continue
            alpha_ok, detail = inspect_alpha(frame_path)
            if not alpha_ok:
                errors.append(f"Frame failed alpha/dimension inspection: {frame_ref} ({detail})")

        if gifs_dir is not None:
            gif_path = gifs_dir / f"{action_name}.gif"
            if not gif_path.exists():
                warnings.append(f"Missing preview GIF for action {action_name!r}: {gif_path}")

    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "frames": checked_frames,
        "actions": sorted(actions.keys()),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames-root", required=True, type=Path, help="Directory containing manifest.json and action folders")
    parser.add_argument("--manifest", type=Path, help="Manifest path. Defaults to <frames-root>/manifest.json")
    parser.add_argument("--gifs-dir", type=Path, help="Optional preview GIF directory to check")
    parser.add_argument("--report", type=Path, help="Optional JSON report path")
    args = parser.parse_args()

    manifest_path = args.manifest or (args.frames_root / "manifest.json")
    report = validate_manifest(args.frames_root, manifest_path, args.gifs_dir)
    text = json.dumps(report, indent=2)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text, encoding="utf-8")
    print(text)
    if not report["ok"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
