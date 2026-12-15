"""Synchronize scene durations and captions from Kokoro timing metadata."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--video-id", required=True)
    parser.add_argument("--tail-ms", type=int, default=180)
    parser.add_argument("--enable-captions", action="store_true")
    return parser.parse_args()


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    args = parse_args()
    topic = args.project.resolve() / "public" / "videos" / args.video_id
    manifest_path = topic / "video.json"
    metadata_path = topic / "audio" / "voiceover.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(manifest_path)
    if not metadata_path.is_file():
        raise FileNotFoundError(metadata_path)

    manifest = load_json(manifest_path)
    metadata = load_json(metadata_path)
    if not isinstance(manifest, dict) or not isinstance(metadata, dict):
        raise ValueError("Manifest and voice metadata must be JSON objects.")
    scenes = manifest.get("scenes")
    segments = metadata.get("segments")
    if not isinstance(scenes, list) or not isinstance(segments, list):
        raise ValueError("Expected scenes and segments arrays.")
    if len(scenes) != len(segments):
        raise ValueError(
            f"Scene count ({len(scenes)}) does not match narration chunk count ({len(segments)})."
        )

    captions: list[dict[str, object]] = []
    for index, (scene, segment) in enumerate(zip(scenes, segments)):
        if not isinstance(scene, dict) or not isinstance(segment, dict):
            raise ValueError("Scene and segment entries must be objects.")
        start_ms = int(segment["startMs"])
        end_ms = int(segment["endMs"])
        next_start_ms = (
            int(segments[index + 1]["startMs"])
            if index + 1 < len(segments)
            else end_ms + args.tail_ms
        )
        scene["durationInSeconds"] = round(max(end_ms, next_start_ms) - start_ms, 3) / 1000
        captions.append(
            {
                "text": str(segment["text"]).strip(),
                "startMs": start_ms,
                "endMs": end_ms,
                "timestampMs": None,
                "confidence": None,
            }
        )

    manifest["captionsEnabled"] = bool(args.enable_captions)
    manifest["captions"] = captions if args.enable_captions else []
    audio = manifest.get("audio")
    if isinstance(audio, dict):
        audio["optional"] = False
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"Synchronized {len(scenes)} scenes in {manifest_path}")


if __name__ == "__main__":
    main()
