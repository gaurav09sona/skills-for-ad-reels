"""Inspect local video and image assets into a versioned manifest."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Optional

from media_utils import (
    atomic_write_json,
    file_fingerprint,
    find_executable,
    normalize_path,
    parse_fraction,
    parse_time,
    run_command,
)


VIDEO_EXTENSIONS = {
    ".3gp",
    ".avi",
    ".m2ts",
    ".m4v",
    ".mkv",
    ".mov",
    ".mp4",
    ".mpeg",
    ".mpg",
    ".mts",
    ".webm",
    ".wmv",
}
IMAGE_EXTENSIONS = {
    ".avif",
    ".bmp",
    ".gif",
    ".heic",
    ".heif",
    ".jpeg",
    ".jpg",
    ".png",
    ".tif",
    ".tiff",
    ".webp",
}


def discover_assets(root: Path) -> Iterable[Path]:
    """Yield supported asset candidates in stable path order."""
    supported = VIDEO_EXTENSIONS | IMAGE_EXTENSIONS
    return sorted(
        (
            path
            for path in root.rglob("*")
            if path.is_file() and path.suffix.lower() in supported
        ),
        key=lambda path: str(path).casefold(),
    )


def _integer(value: Any) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _rotation(stream: dict[str, Any]) -> int:
    tags = stream.get("tags") or {}
    value = _integer(tags.get("rotate"))
    if value is None:
        for side_data in stream.get("side_data_list") or []:
            value = _integer(side_data.get("rotation"))
            if value is not None:
                break
    return 0 if value is None else value % 360


def _bit_depth(stream: dict[str, Any]) -> Optional[int]:
    explicit = _integer(stream.get("bits_per_raw_sample"))
    if explicit and explicit > 0:
        return explicit
    pixel_format = str(stream.get("pix_fmt") or "")
    match = re.search(r"(?:p|le|be)(10|12|14|16)(?:le|be)?$", pixel_format)
    return int(match.group(1)) if match else 8 if pixel_format else None


def _duration(stream: dict[str, Any], format_data: dict[str, Any]) -> Optional[float]:
    return parse_time(stream.get("duration")) or parse_time(format_data.get("duration"))


def _probe(path: Path, ffprobe: str) -> dict[str, Any]:
    result = run_command(
        [
            ffprobe,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(result.stdout)


def _decode_first_frame(path: Path, ffmpeg: str) -> None:
    run_command(
        [
            ffmpeg,
            "-v",
            "error",
            "-i",
            str(path),
            "-map",
            "0:v:0",
            "-frames:v",
            "1",
            "-f",
            "null",
            os.devnull,
        ]
    )


def inspect_asset(path: Path, ffmpeg: str, ffprobe: str) -> dict[str, Any]:
    """Probe one asset and return a manifest record."""
    probe = _probe(path, ffprobe)
    streams = probe.get("streams") or []
    video_stream = next(
        (stream for stream in streams if stream.get("codec_type") == "video"),
        None,
    )
    if video_stream is None:
        raise ValueError("no visual stream")
    _decode_first_frame(path, ffmpeg)

    format_data = probe.get("format") or {}
    kind = "image" if path.suffix.lower() in IMAGE_EXTENSIONS else "video"
    duration = None if kind == "image" else _duration(video_stream, format_data)
    frame_rate = (
        None
        if kind == "image"
        else parse_fraction(
            video_stream.get("avg_frame_rate") or video_stream.get("r_frame_rate")
        )
    )
    fingerprint = file_fingerprint(path)
    transfer = video_stream.get("color_transfer")
    primaries = video_stream.get("color_primaries")
    audio_streams = []
    for stream in streams:
        if stream.get("codec_type") != "audio":
            continue
        audio_streams.append(
            {
                "index": int(stream.get("index", 0)),
                "codec": stream.get("codec_name"),
                "sample_rate": _integer(stream.get("sample_rate")),
                "channels": _integer(stream.get("channels")),
                "channel_layout": stream.get("channel_layout"),
                "duration": _duration(stream, format_data),
            }
        )

    width = _integer(video_stream.get("width"))
    height = _integer(video_stream.get("height"))
    if not width or not height:
        raise ValueError("invalid visual dimensions")

    return {
        "id": f"asset-{fingerprint['content_sha256'][:16]}",
        "path": normalize_path(path),
        "kind": kind,
        "container": format_data.get("format_name"),
        "codec": video_stream.get("codec_name"),
        "width": width,
        "height": height,
        "sar": video_stream.get("sample_aspect_ratio"),
        "rotation": _rotation(video_stream),
        "frame_rate": frame_rate,
        "duration": duration,
        "pixel_format": video_stream.get("pix_fmt"),
        "color_space": video_stream.get("color_space"),
        "color_transfer": transfer,
        "color_primaries": primaries,
        "bit_depth": _bit_depth(video_stream),
        "hdr": transfer in {"smpte2084", "arib-std-b67"} or primaries == "bt2020",
        "audio_streams": audio_streams,
        "fingerprint": fingerprint,
    }


def build_manifest(
    source_root: Path,
    *,
    ffmpeg: str,
    ffprobe: str,
) -> dict[str, Any]:
    """Inspect all supported assets below ``source_root``."""
    assets = []
    excluded = []
    for path in discover_assets(source_root):
        try:
            assets.append(inspect_asset(path, ffmpeg, ffprobe))
        except (json.JSONDecodeError, OSError, ValueError, RuntimeError) as error:
            excluded.append({"path": normalize_path(path), "error": str(error)})
        except Exception as error:  # subprocess failures expose useful diagnostics here.
            stderr = getattr(error, "stderr", "") or ""
            message = stderr.strip().splitlines()[-1] if stderr.strip() else str(error)
            excluded.append({"path": normalize_path(path), "error": message})

    version = run_command([ffmpeg, "-hide_banner", "-version"]).stdout.splitlines()[0]
    return {
        "schema_version": 2,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_root": normalize_path(source_root),
        "tools": {
            "ffmpeg": normalize_path(ffmpeg),
            "ffprobe": normalize_path(ffprobe),
            "ffmpeg_version": version,
        },
        "assets": assets,
        "excluded": excluded,
    }


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Directory containing source assets")
    parser.add_argument("--output", type=Path, required=True, help="Manifest JSON path")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="FFmpeg executable")
    parser.add_argument("--ffprobe", default="ffprobe", help="FFprobe executable")
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    source = args.source.expanduser().resolve()
    if not source.is_dir():
        print(f"Source directory does not exist: {source}", file=sys.stderr)
        return 2
    ffmpeg = find_executable(args.ffmpeg)
    ffprobe = find_executable(args.ffprobe)
    manifest = build_manifest(source, ffmpeg=ffmpeg, ffprobe=ffprobe)
    atomic_write_json(args.output, manifest)
    if not manifest["assets"]:
        print("No usable visual assets were found", file=sys.stderr)
        return 3
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
