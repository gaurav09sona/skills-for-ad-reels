#!/usr/bin/env python3
"""Report deterministic, measurable facts about creative asset files.

Read-only and side-effect free. Image dimensions come from header parsing with
the standard library; duration, frame rate and audio presence come from ffprobe
when it is installed. Anything that cannot be measured is reported as an
explicit unknown with a reason rather than being estimated.

This tool measures. It does not judge safe areas, cropping at delivery,
legibility, brand fit, product fidelity, claim accuracy or policy compliance;
those are handled in the asset-qa mode with judgment kept separate from
measurement.

Exit codes: 0 every asset probed, 1 at least one asset errored, 2 usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

NOT_DETERMINED = [
    "safe_area_compliance",
    "delivery_cropping_behaviour",
    "text_legibility",
    "brand_fit",
    "product_fidelity",
    "claim_accuracy",
    "policy_compliance",
]

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
AUDIO_EXTENSIONS = {".mp3", ".m4a", ".wav", ".aac", ".ogg"}

FFPROBE_TIMEOUT_SECONDS = 30


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def container_from_magic(head: bytes, suffix: str) -> str:
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if head[4:8] == b"ftyp":
        return "isobmff"
    if head.startswith(b"\x1a\x45\xdf\xa3"):
        return "matroska"
    if head.startswith(b"RIFF") and head[8:12] == b"AVI ":
        return "avi"
    if head.startswith(b"ID3") or head[:2] in (b"\xff\xfb", b"\xff\xf3"):
        return "mp3"
    if head.startswith(b"OggS"):
        return "ogg"
    return suffix.lstrip(".").lower() or "unknown"


def image_dimensions(path: Path, container: str) -> tuple[int | None, int | None, str | None]:
    """Return width, height and an error reason if parsing failed."""
    try:
        with path.open("rb") as handle:
            if container == "png":
                header = handle.read(24)
                if len(header) < 24 or header[12:16] != b"IHDR":
                    return None, None, "png_header_unreadable"
                width, height = struct.unpack(">II", header[16:24])
                return int(width), int(height), None
            if container == "gif":
                header = handle.read(10)
                if len(header) < 10:
                    return None, None, "gif_header_unreadable"
                width, height = struct.unpack("<HH", header[6:10])
                return int(width), int(height), None
            if container == "webp":
                header = handle.read(30)
                if len(header) < 30:
                    return None, None, "webp_header_unreadable"
                chunk = header[12:16]
                if chunk == b"VP8X":
                    width = int.from_bytes(header[24:27], "little") + 1
                    height = int.from_bytes(header[27:30], "little") + 1
                    return width, height, None
                if chunk == b"VP8 ":
                    width = int.from_bytes(header[26:28], "little") & 0x3FFF
                    height = int.from_bytes(header[28:30], "little") & 0x3FFF
                    return width, height, None
                if chunk == b"VP8L":
                    bits = int.from_bytes(header[21:25], "little")
                    width = (bits & 0x3FFF) + 1
                    height = ((bits >> 14) & 0x3FFF) + 1
                    return width, height, None
                return None, None, "webp_variant_unsupported"
            if container == "jpeg":
                handle.seek(2)
                while True:
                    marker = handle.read(2)
                    if len(marker) < 2 or marker[0] != 0xFF:
                        return None, None, "jpeg_marker_unreadable"
                    code = marker[1]
                    length_bytes = handle.read(2)
                    if len(length_bytes) < 2:
                        return None, None, "jpeg_segment_truncated"
                    length = struct.unpack(">H", length_bytes)[0]
                    if 0xC0 <= code <= 0xCF and code not in (0xC4, 0xC8, 0xCC):
                        payload = handle.read(5)
                        if len(payload) < 5:
                            return None, None, "jpeg_frame_truncated"
                        height, width = struct.unpack(">HH", payload[1:5])
                        return int(width), int(height), None
                    handle.seek(length - 2, 1)
    except OSError as exc:
        return None, None, "read_error: %s" % exc.strerror
    return None, None, "unsupported_image_container"


def reduced_ratio(width: int | None, height: int | None) -> str | None:
    if not width or not height:
        return None
    divisor = math.gcd(width, height)
    return "%d:%d" % (width // divisor, height // divisor)


def ffprobe_path() -> str | None:
    return shutil.which("ffprobe")


def ffprobe_version(executable: str) -> str | None:
    try:
        completed = subprocess.run(
            [executable, "-version"],
            capture_output=True,
            text=True,
            timeout=FFPROBE_TIMEOUT_SECONDS,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    first_line = completed.stdout.splitlines()[0] if completed.stdout else ""
    return first_line.strip() or None


def ffprobe_streams(executable: str, path: Path) -> tuple[dict[str, Any] | None, str | None]:
    command = [
        executable,
        "-v",
        "error",
        "-show_streams",
        "-show_format",
        "-of",
        "json",
        str(path),
    ]
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=FFPROBE_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, "ffprobe_timeout"
    except OSError as exc:
        return None, "ffprobe_launch_failed: %s" % exc.strerror
    if completed.returncode != 0:
        message = (completed.stderr or "").strip().splitlines()
        return None, "ffprobe_failed: %s" % (message[-1] if message else "unknown error")
    try:
        return json.loads(completed.stdout), None
    except json.JSONDecodeError:
        return None, "ffprobe_output_unparseable"


def parse_frame_rate(value: str | None) -> float | None:
    if not value or "/" not in value:
        return None
    numerator, _, denominator = value.partition("/")
    try:
        num = float(numerator)
        den = float(denominator)
    except ValueError:
        return None
    if den == 0:
        return None
    return round(num / den, 4)


def probe_asset(path_text: str, executable: str | None) -> dict[str, Any]:
    path = Path(path_text)
    result: dict[str, Any] = {
        "path": path_text,
        "exists": False,
        "error": None,
        "size_bytes": None,
        "sha256": None,
        "container": None,
        "media_type": "unknown",
        "width": None,
        "height": None,
        "aspect_ratio": None,
        "duration_seconds": None,
        "frame_rate": None,
        "has_audio": None,
        "video_stream_count": None,
        "audio_stream_count": None,
        "measurement_source": "unavailable",
        "unknown_fields": [],
        "not_determined": list(NOT_DETERMINED),
    }

    def mark_unknown(field: str, reason: str) -> None:
        result["unknown_fields"].append({"field": field, "reason": reason})

    if not path.exists():
        result["error"] = {"code": "not_found", "message": "no file at this path"}
        return result
    if path.is_dir():
        result["error"] = {"code": "is_directory", "message": "path is a directory, not a file"}
        return result

    result["exists"] = True
    try:
        result["size_bytes"] = path.stat().st_size
        result["sha256"] = sha256_of(path)
        with path.open("rb") as handle:
            head = handle.read(32)
    except OSError as exc:
        result["error"] = {"code": "unreadable", "message": exc.strerror or "cannot read file"}
        return result

    if result["size_bytes"] == 0:
        result["error"] = {"code": "empty_file", "message": "file is zero bytes"}
        return result

    container = container_from_magic(head, path.suffix)
    result["container"] = container
    suffix = path.suffix.lower()

    if container in {"png", "jpeg", "gif", "webp"}:
        result["media_type"] = "image"
    elif container in {"isobmff", "matroska", "avi"} or suffix in VIDEO_EXTENSIONS:
        result["media_type"] = "video"
    elif container in {"mp3", "ogg"} or suffix in AUDIO_EXTENSIONS:
        result["media_type"] = "audio"
    elif suffix in IMAGE_EXTENSIONS:
        result["media_type"] = "image"

    if result["media_type"] == "image":
        width, height, reason = image_dimensions(path, container)
        result["width"], result["height"] = width, height
        result["aspect_ratio"] = reduced_ratio(width, height)
        result["measurement_source"] = "header_parse"
        if reason:
            mark_unknown("width", reason)
            mark_unknown("height", reason)
        if container == "gif":
            mark_unknown("duration_seconds", "animated_gif_duration_not_parsed")
        result["has_audio"] = False if container in {"png", "jpeg", "webp"} else None
        if result["has_audio"] is None:
            mark_unknown("has_audio", "not_applicable_or_unknown_for_container")
        return result

    if result["media_type"] in {"video", "audio"}:
        if executable is None:
            for field in ("width", "height", "duration_seconds", "frame_rate", "has_audio"):
                mark_unknown(field, "ffprobe_not_available")
            return result
        payload, reason = ffprobe_streams(executable, path)
        if payload is None:
            for field in ("width", "height", "duration_seconds", "frame_rate", "has_audio"):
                mark_unknown(field, reason or "ffprobe_unavailable_result")
            result["error"] = {"code": "probe_failed", "message": reason or "ffprobe failed"}
            return result

        result["measurement_source"] = "ffprobe"
        streams = payload.get("streams", []) or []
        video_streams = [s for s in streams if s.get("codec_type") == "video"]
        audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
        result["video_stream_count"] = len(video_streams)
        result["audio_stream_count"] = len(audio_streams)
        result["has_audio"] = bool(audio_streams)

        if video_streams:
            first = video_streams[0]
            width = first.get("width")
            height = first.get("height")
            result["width"] = int(width) if isinstance(width, int) else None
            result["height"] = int(height) if isinstance(height, int) else None
            result["aspect_ratio"] = reduced_ratio(result["width"], result["height"])
            result["frame_rate"] = parse_frame_rate(first.get("avg_frame_rate") or first.get("r_frame_rate"))
            if result["frame_rate"] is None:
                mark_unknown("frame_rate", "frame_rate_not_reported")
        elif result["media_type"] == "video":
            mark_unknown("width", "no_video_stream_reported")
            mark_unknown("height", "no_video_stream_reported")

        duration = (payload.get("format") or {}).get("duration")
        try:
            result["duration_seconds"] = round(float(duration), 3) if duration is not None else None
        except (TypeError, ValueError):
            result["duration_seconds"] = None
        if result["duration_seconds"] is None:
            mark_unknown("duration_seconds", "duration_not_reported")
        return result

    result["error"] = {"code": "unsupported_type", "message": "container %r is not a supported creative asset" % container}
    for field in ("width", "height", "duration_seconds", "frame_rate", "has_audio"):
        mark_unknown(field, "unsupported_type")
    return result


def probe(paths: list[str]) -> dict[str, Any]:
    executable = ffprobe_path()
    assets = [probe_asset(path, executable) for path in paths]
    return {
        "ok": all(asset["error"] is None for asset in assets),
        "tool": {
            "ffprobe_available": executable is not None,
            "ffprobe_path": executable,
            "ffprobe_version": ffprobe_version(executable) if executable else None,
        },
        "not_determined_by_this_tool": list(NOT_DETERMINED),
        "assets": assets,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="*", help="asset file paths to probe")
    args = parser.parse_args(argv)

    if not args.paths:
        print(json.dumps({"ok": False, "error": "at least one asset path is required"}, indent=2), file=sys.stderr)
        return 2

    result = probe(args.paths)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
