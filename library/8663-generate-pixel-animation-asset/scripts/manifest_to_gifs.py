#!/usr/bin/env python3
"""Build preview GIFs from a Slicer-style animation manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from PIL import Image
except ImportError as exc:  # pragma: no cover - environment dependent
    raise SystemExit("manifest_to_gifs.py requires Pillow. Install Pillow or use Forge-generated GIFs.") from exc


def load_manifest(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(payload, dict) or not isinstance(payload.get("actions"), dict):
        raise SystemExit("Manifest must contain an actions object.")
    return payload


def open_frame(path: Path) -> Image.Image:
    return Image.open(path).convert("RGBA")


def save_gif(frames: list[Image.Image], output: Path, duration: int, once: bool) -> None:
    if not frames:
        raise ValueError("Cannot save a GIF with no frames.")

    output.parent.mkdir(parents=True, exist_ok=True)
    loop = 1 if once else 0
    frames[0].save(
        output,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=loop,
        disposal=2,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frames-root", required=True, type=Path, help="Directory containing manifest.json and action folders")
    parser.add_argument("--manifest", type=Path, help="Manifest path. Defaults to <frames-root>/manifest.json")
    parser.add_argument("--output-dir", required=True, type=Path, help="Directory for action GIF previews")
    args = parser.parse_args()

    manifest_path = args.manifest or (args.frames_root / "manifest.json")
    manifest = load_manifest(manifest_path)

    written: list[str] = []
    for action_name, action in manifest["actions"].items():
        if not isinstance(action, dict):
            raise SystemExit(f"Action {action_name!r} must be an object.")
        frame_refs = action.get("frames")
        if not isinstance(frame_refs, list) or not frame_refs:
            raise SystemExit(f"Action {action_name!r} has no frames.")

        frames = [open_frame(args.frames_root / str(frame_ref)) for frame_ref in frame_refs]
        try:
            duration = int(action.get("speed", 160))
            output = args.output_dir / f"{action_name}.gif"
            save_gif(frames, output, duration, bool(action.get("once", False)))
            written.append(str(output))
        finally:
            for frame in frames:
                frame.close()

    print(json.dumps({"gifs": written}, indent=2))


if __name__ == "__main__":
    main()
