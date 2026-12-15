"""Shared fixtures for the Python test suite. Stdlib-only."""

from __future__ import annotations

import struct
import sys
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))


def make_png(path: Path, width: int, height: int, color: tuple[int, int, int] = (10, 20, 30)) -> Path:
    """Write a minimal valid RGB PNG."""
    def chunk(typ: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + typ + data
                + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + bytes(color) * width for _ in range(height))
    payload = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", ihdr)
               + chunk(b"IDAT", zlib.compress(raw))
               + chunk(b"IEND", b""))
    path.write_bytes(payload)
    return path


def make_fake_mp4(path: Path, size: int = 4096) -> Path:
    """Write a file with a valid-looking mp4 ftyp header (not decodable)."""
    header = b"\x00\x00\x00\x18ftypisom\x00\x00\x02\x00isomiso2"
    path.write_bytes(header + b"\x00" * max(0, size - len(header)))
    return path


def make_frames(dir_: Path, count: int, width: int = 32, height: int = 18,
                fmt: str = "png", start: int = 1, pad: int = 4) -> list[Path]:
    dir_.mkdir(parents=True, exist_ok=True)
    out = []
    for i in range(start, start + count):
        out.append(make_png(dir_ / f"frame_{i:0{pad}d}.{fmt}", width, height,
                            color=(i % 256, (i * 3) % 256, (i * 7) % 256)))
    return out
