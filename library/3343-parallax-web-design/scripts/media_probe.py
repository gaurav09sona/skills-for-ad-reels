"""Media probing and validation helpers. Stdlib-only.

- probe_video(): duration + dimensions via ffprobe (JSON output).
- image_size(): header-sniffed dimensions for PNG / JPEG / WebP without PIL.
- validate_video_input(): reject obviously invalid files before expensive work.
"""

from __future__ import annotations

import json
import struct
import subprocess
from pathlib import Path

# Default ceiling for source videos (configurable via CLI/config).
DEFAULT_MAX_SOURCE_BYTES = 2 * 1024 * 1024 * 1024  # 2 GiB

SUBPROCESS_TIMEOUT = 120  # seconds, for probe calls

# Magic-byte signatures for containers we accept. Extension alone is not trusted.
_VIDEO_SIGNATURES = (
    ("mp4/mov/m4v", lambda h: len(h) >= 12 and h[4:8] == b"ftyp"),
    ("webm/mkv", lambda h: h.startswith(b"\x1a\x45\xdf\xa3")),
    ("avi", lambda h: h.startswith(b"RIFF") and h[8:12] == b"AVI "),
)


class MediaValidationError(ValueError):
    pass


def validate_video_input(path: Path, max_bytes: int = DEFAULT_MAX_SOURCE_BYTES) -> None:
    """Cheap sanity checks before running ffmpeg on user input."""
    if not path.is_file():
        raise MediaValidationError(f"video not found: {path}")
    size = path.stat().st_size
    if size == 0:
        raise MediaValidationError(f"video file is empty: {path}")
    if size > max_bytes:
        raise MediaValidationError(
            f"video is {size / 1024 / 1024:.0f} MiB, over the {max_bytes / 1024 / 1024:.0f} MiB limit "
            f"(raise with --max-source-bytes if intentional)"
        )
    with path.open("rb") as fh:
        header = fh.read(16)
    if not any(check(header) for _, check in _VIDEO_SIGNATURES):
        raise MediaValidationError(
            f"{path.name} does not look like a supported video container "
            f"(mp4/mov/m4v, webm/mkv, avi). Refusing to process."
        )


def ffprobe_path(ffmpeg: Path) -> Path | None:
    ffprobe = ffmpeg.parent / ("ffprobe.exe" if ffmpeg.suffix == ".exe" else "ffprobe")
    return ffprobe if ffprobe.exists() else None


def probe_video(ffmpeg: Path, video: Path) -> dict:
    """Return {durationSeconds, width, height} using ffprobe (preferred) or ffmpeg stderr."""
    ffprobe = ffprobe_path(ffmpeg)
    if ffprobe is not None:
        cmd = [
            str(ffprobe), "-v", "error",
            "-select_streams", "v:0",
            "-show_entries", "stream=width,height:format=duration",
            "-of", "json", str(video),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True,
                                timeout=SUBPROCESS_TIMEOUT)
        data = json.loads(result.stdout)
        stream = (data.get("streams") or [{}])[0]
        return {
            "durationSeconds": float(data["format"]["duration"]),
            "width": int(stream.get("width") or 0),
            "height": int(stream.get("height") or 0),
        }
    # ffmpeg-only fallback: parse the banner.
    result = subprocess.run([str(ffmpeg), "-i", str(video), "-hide_banner"],
                            capture_output=True, text=True, timeout=SUBPROCESS_TIMEOUT)
    duration = None
    width = height = 0
    for line in result.stderr.splitlines():
        line = line.strip()
        if line.startswith("Duration:"):
            hms = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = hms.split(":")
            duration = int(h) * 3600 + int(m) * 60 + float(s)
        if "Video:" in line:
            import re
            m2 = re.search(r"(\d{2,5})x(\d{2,5})", line)
            if m2:
                width, height = int(m2.group(1)), int(m2.group(2))
    if duration is None:
        raise RuntimeError("could not probe video duration")
    return {"durationSeconds": duration, "width": width, "height": height}


def ffmpeg_version(ffmpeg: Path) -> str:
    result = subprocess.run([str(ffmpeg), "-version"], capture_output=True, text=True,
                            check=True, timeout=SUBPROCESS_TIMEOUT)
    first = result.stdout.splitlines()[0] if result.stdout else ""
    return first.replace("ffmpeg version ", "").split(" ")[0] or "unknown"


def image_size(path: Path) -> tuple[int, int] | None:
    """Header-sniffed (width, height) for PNG / JPEG / WebP. None if unknown format."""
    with path.open("rb") as fh:
        head = fh.read(32)
        if head.startswith(b"\x89PNG\r\n\x1a\n") and head[12:16] == b"IHDR":
            w, h = struct.unpack(">II", head[16:24])
            return int(w), int(h)
        if head.startswith(b"RIFF") and head[8:12] == b"WEBP":
            return _webp_size(head, fh)
        if head.startswith(b"\xff\xd8"):
            return _jpeg_size(path)
    return None


def _webp_size(head: bytes, fh) -> tuple[int, int] | None:
    chunk = head[12:16]
    fh.seek(12)
    data = fh.read(18)
    if chunk == b"VP8 " and len(data) >= 18:
        w, h = struct.unpack("<HH", data[14:18])
        return (w & 0x3FFF), (h & 0x3FFF)
    if chunk == b"VP8L" and len(data) >= 13:
        b = data[9:13]
        w = 1 + (((b[1] & 0x3F) << 8) | b[0])
        h = 1 + (((b[3] & 0x0F) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
        return w, h
    if chunk == b"VP8X" and len(data) >= 18:
        w = 1 + int.from_bytes(data[12:15], "little")
        h = 1 + int.from_bytes(data[15:18], "little")
        return w, h
    return None


def _jpeg_size(path: Path) -> tuple[int, int] | None:
    with path.open("rb") as fh:
        fh.seek(2)
        while True:
            marker = fh.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                return None
            code = marker[1]
            if 0xC0 <= code <= 0xCF and code not in (0xC4, 0xC8, 0xCC):
                fh.read(3)
                h, w = struct.unpack(">HH", fh.read(4))
                return int(w), int(h)
            seg = fh.read(2)
            if len(seg) < 2:
                return None
            (length,) = struct.unpack(">H", seg)
            fh.seek(length - 2, 1)
