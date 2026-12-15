#!/usr/bin/env python3
"""Download/ingest media, normalize audio, transcribe with Whisper API."""

from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import openai
import requests

DEFAULT_MODEL = os.environ.get("WHISPER_MODEL", "whisper-1")
DEFAULT_CHUNK_SECONDS = 600
MAX_FILE_SIZE_MB = 25
MAX_CHUNK_SECONDS = 600


def find_ffmpeg_tools() -> tuple[str | None, str | None]:
    """Find ffmpeg and ffprobe, preferring Shutter Encoder if available."""
    system = platform.system()
    
    # Try Shutter Encoder first (cross-platform)
    shutter_paths = []
    
    if system == "Darwin":  # macOS
        shutter_encoder = Path("/Applications/Shutter Encoder.app")
        shutter_paths = [
            shutter_encoder / "Contents" / "app" / "Library" / "ffmpeg",
            shutter_encoder / "Contents" / "app" / "Library" / "ffprobe",
        ]
    elif system == "Windows":  # Windows
        # Try common installation paths
        program_files = os.environ.get("ProgramFiles", "C:\\Program Files")
        program_files_x86 = os.environ.get("ProgramFiles(x86)", "C:\\Program Files (x86)")
        program_data = os.environ.get("ProgramData", "C:\\ProgramData")
        
        for base in [program_files, program_files_x86, program_data]:
            shutter_encoder = Path(base) / "Shutter Encoder"
            shutter_paths.extend([
                shutter_encoder / "ffmpeg.exe",
                shutter_encoder / "ffprobe.exe",
                shutter_encoder / "ffmpeg" / "ffmpeg.exe",
                shutter_encoder / "ffmpeg" / "ffprobe.exe",
            ])
        
        # Also try user profile
        user_profile = os.environ.get("USERPROFILE", "C:\\Users" + os.environ.get("USERNAME", ""))
        shutter_encoder = Path(user_profile) / "AppData" / "Local" / "Shutter Encoder"
        shutter_paths.extend([
            shutter_encoder / "ffmpeg.exe",
            shutter_encoder / "ffprobe.exe",
        ])
    
    elif system == "Linux":  # Linux
        # Try common installation paths
        for base in ["/opt", "/usr/local", "/usr", Path.home() / ".local",
        ]:
            shutter_encoder = Path(base) / "ShutterEncoder"
            shutter_paths.extend([
                shutter_encoder / "ffmpeg",
                shutter_encoder / "ffprobe",
                shutter_encoder / "bin" / "ffmpeg",
                shutter_encoder / "bin" / "ffprobe",
            ])
    
    # Check if Shutter Encoder's tools exist
    ffmpeg_candidates = [p for p in shutter_paths if "ffmpeg" in p.name.lower() and p.exists()]
    ffprobe_candidates = [p for p in shutter_paths if "ffprobe" in p.name.lower() and p.exists()]
    
    if ffmpeg_candidates and ffprobe_candidates:
        return str(ffmpeg_candidates[0]), str(ffprobe_candidates[0])
    
    # Fall back to system PATH
    return shutil.which("ffmpeg"), shutil.which("ffprobe")


# Initialize tools globally
_FFMPEG, _FFPROBE = find_ffmpeg_tools()


def run(cmd: list[str], *, capture: bool = False) -> str:
    """Run a command, using Shutter Encoder's ffmpeg if needed."""
    # Replace ffmpeg/ffprobe with full paths from Shutter Encoder
    if _FFMPEG and cmd[0] == "ffmpeg":
        cmd = [_FFMPEG] + cmd[1:]
    elif _FFPROBE and cmd[0] == "ffprobe":
        cmd = [_FFPROBE] + cmd[1:]
    
    result = subprocess.run(cmd, check=True, text=True, capture_output=capture)
    return result.stdout.strip() if capture else ""


def is_url(value: str) -> bool:
    return urlparse(value).scheme.lower() in {"http", "https"}


def portable_path(path: Path, *, base: Path | None = None) -> str:
    """Return a useful path without exposing a local account or directory tree."""
    resolved = path.expanduser().resolve()
    if base is not None:
        try:
            return str(resolved.relative_to(base.expanduser().resolve()))
        except ValueError:
            pass
    try:
        return str(Path("~") / resolved.relative_to(Path.home().resolve()))
    except ValueError:
        return str(Path("<external>") / resolved.name)


# Global variable for yt-dlp command
_YTDLP_PATH: list[str] = []


def find_ytdlp() -> list[str]:
    """Find yt-dlp, trying PATH and Python module."""
    # Try PATH first
    if shutil.which("yt-dlp"):
        return ["yt-dlp"]
    
    # Try Python module
    try:
        import yt_dlp
        return [sys.executable, "-m", "yt_dlp"]
    except ImportError:
        return []


def require_tools(download: bool) -> None:
    """Check for required tools. Shutter Encoder's ffmpeg is automatically used."""
    if not _FFMPEG or not _FFPROBE:
        raise SystemExit(
            "ffmpeg/ffprobe not found in Shutter Encoder or PATH. "
            "Please install Shutter Encoder from https://www.shutterencoder.com/"
        )
    
    if download:
        global _YTDLP_PATH
        _YTDLP_PATH = find_ytdlp()
        if not _YTDLP_PATH:
            raise SystemExit(
                "yt-dlp not found. Install with: pip install yt-dlp"
            )


def download_one(url: str, source_dir: Path) -> tuple[Path, dict]:
    """Download media using yt-dlp."""
    source_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = source_dir / "source.info.json"
    template = str(source_dir / "source.%(ext)s")
    
    cmd = _YTDLP_PATH + [
        "--no-playlist", "--write-info-json",
        "--print", "after_move:filepath",
        "-f", "bv*+ba/b", "--merge-output-format", "mp4",
        "-o", template, url,
    ]
    
    stdout = run(cmd, capture=True)
    candidates = [Path(line) for line in stdout.splitlines() if Path(line).exists()]
    if not candidates:
        candidates = [p for p in source_dir.glob("source.*") if p.suffix != ".json"]
    if not candidates:
        raise RuntimeError("yt-dlp completed but no downloaded media was found")
    info = json.loads(metadata_path.read_text()) if metadata_path.exists() else {"webpage_url": url}
    return candidates[-1].resolve(), info


def probe_duration(path: Path) -> float:
    value = run([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path),
    ], capture=True)
    return float(value)


def prepare_audio(media: Path, audio: Path) -> None:
    if audio.exists() and audio.stat().st_size > 44:
        return
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(media),
        "-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000",
        "-c:a", "pcm_s16le", str(audio),
    ])


def split_audio(audio: Path, chunks_dir: Path, seconds: int) -> list[Path]:
    chunks_dir.mkdir(parents=True, exist_ok=True)
    existing = sorted(chunks_dir.glob("chunk_*.wav"))
    if existing:
        return existing
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(audio),
        "-f", "segment", "-segment_time", str(seconds), "-reset_timestamps", "1",
        "-c", "copy", str(chunks_dir / "chunk_%04d.wav"),
    ])
    chunks = sorted(chunks_dir.glob("chunk_*.wav"))
    if not chunks:
        raise RuntimeError("audio splitting produced no chunks")
    return chunks


def transcribe_with_api(audio_path: Path, model: str, language: str | None,
                        api_key: str, base_url: str | None = None) -> dict:
    """Transcribe audio file using Whisper API."""
    client_kwargs = {"api_key": api_key}
    if base_url:
        client_kwargs["base_url"] = base_url

    client = openai.OpenAI(**client_kwargs)

    # Read audio file
    with open(audio_path, "rb") as f:
        audio_file = f.read()

    # Use file-like object
    import io
    audio_buffer = io.BytesIO(audio_file)
    audio_buffer.name = audio_path.name

    kwargs = {
        "model": model,
        "file": audio_buffer,
        "response_format": "verbose_json",
        "timestamp_granularities": ["segment"],
    }

    if language:
        kwargs["language"] = language

    try:
        result = client.audio.transcriptions.create(**kwargs)
    except openai.APIError as e:
        raise RuntimeError(f"Whisper API error: {e}") from e

    return {
        "text": result.text,
        "segments": [
            {
                "start": seg.start,
                "end": seg.end,
                "text": seg.text,
            }
            for seg in result.segments or []
        ],
    }


def transcribe_chunks(chunks: list[Path], asr_dir: Path, model_name: str,
                      language: str | None, chunk_seconds: int,
                      api_key: str, base_url: str | None = None) -> list[dict]:
    asr_dir.mkdir(parents=True, exist_ok=True)

    signature = {
        "backend": "whisper-api",
        "model": model_name,
        "language": language or "auto",
        "format": 1,
    }

    results = []
    for index, chunk in enumerate(chunks):
        cache_file = asr_dir / f"{chunk.stem}.json"
        if cache_file.exists():
            cached = json.loads(cache_file.read_text())
            result = cached if cached.get("cache_signature") == signature else None
        else:
            result = None

        if result is None:
            print(f"Transcribing chunk {index + 1}/{len(chunks)}: {chunk.name}")
            try:
                raw = transcribe_with_api(chunk, model_name, language, api_key, base_url)
            except RuntimeError as e:
                print(f"Warning: Failed to transcribe {chunk.name}: {e}")
                raw = {"text": "", "segments": []}

            # Adjust timestamps
            offset = index * chunk_seconds
            for seg in raw.get("segments", []):
                seg["start"] += offset
                seg["end"] += offset

            result = raw
            result["cache_signature"] = signature
            cache_file.write_text(json.dumps(result, ensure_ascii=False, indent=2))

        results.append(result)
    return results


def timestamp(seconds: float) -> str:
    whole = max(0, int(seconds))
    return f"{whole // 3600:02d}:{(whole % 3600) // 60:02d}:{whole % 60:02d}"


def write_transcript(output: Path, results: list[dict], metadata: dict) -> None:
    segments = [segment for result in results for segment in result.get("segments", [])]
    lines = [f"[{timestamp(float(s['start']))}] {s.get('text', '').strip()}" for s in segments]
    (output / "transcript.txt").write_text("\n".join(lines).strip() + "\n")
    payload = {"metadata": metadata, "segments": segments,
               "text": " ".join(s.get("text", "").strip() for s in segments).strip()}
    (output / "transcript.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Local media path or an http(s) URL supported by yt-dlp")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--model", default=DEFAULT_MODEL,
                        help="Whisper model (whisper-1, whisper-large-v3, etc.)")
    parser.add_argument("--language", default=None, help="Language code (zh, en, ja, ko); omit for detection")
    parser.add_argument("--chunk-seconds", type=int, default=DEFAULT_CHUNK_SECONDS,
                        help=f"Split long audio into chunks (default: {DEFAULT_CHUNK_SECONDS}s)")
    parser.add_argument("--cache-dir", type=Path,
                        default=Path(os.environ.get("VIDEO_TO_SUMMARY_API_CACHE",
                                                    "~/.cache/video-to-summary-api")).expanduser())
    parser.add_argument("--download-only", action="store_true",
                        help="Only download media, skip transcription")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    
    # Initialize yt-dlp path if downloading
    global _YTDLP_PATH
    if is_url(args.input):
        _YTDLP_PATH = find_ytdlp()
        if not _YTDLP_PATH:
            raise SystemExit(
                "yt-dlp not found. Install with: pip install yt-dlp"
            )

    # Get API key
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise SystemExit("OPENAI_API_KEY not set. Set it via environment variable or config file.")

    base_url = os.environ.get("OPENAI_BASE_URL")

    if args.chunk_seconds < 30:
        raise SystemExit("--chunk-seconds must be at least 30")

    download = is_url(args.input)
    require_tools(download)

    output = args.output_dir.expanduser().resolve()
    output.mkdir(parents=True, exist_ok=True)

    cache = args.cache_dir.expanduser().resolve()
    cache.mkdir(parents=True, exist_ok=True)

    if download:
        media, source_info = download_one(args.input, output / "source")
    else:
        media = Path(args.input).expanduser().resolve()
        if not media.is_file():
            raise SystemExit(f"Input file not found: {media}")
        source_info = {"title": media.stem}

    if args.download_only:
        print(media)
        return

    audio = output / "audio.wav"
    prepare_audio(media, audio)
    duration = probe_duration(audio)

    # Split long audio
    chunks = [audio]
    if duration > MAX_CHUNK_SECONDS:
        chunks = split_audio(audio, output / "chunks", args.chunk_seconds)

    print(f"Transcribing {duration:.0f}s audio using Whisper API ({len(chunks)} chunk(s))...")

    results = transcribe_chunks(
        chunks, output / "asr", args.model, args.language,
        args.chunk_seconds, api_key, base_url,
    )

    metadata = {
        "source": args.input if download else media.name,
        "source_kind": "url" if download else "local_file",
        "media_path": portable_path(media, base=output),
        "title": source_info.get("title") or media.stem,
        "duration_seconds": duration,
        "model": args.model,
        "language": args.language or "auto",
        "chunk_seconds": args.chunk_seconds,
        "backend": "whisper-api",
        "chunk_count": len(chunks),
    }

    write_transcript(output, results, metadata)

    manifest = metadata | {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "cache_dir": portable_path(cache),
        "platform": platform.platform(),
        "python": sys.version.split()[0],
    }

    (output / "run.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(output / "transcript.txt")


if __name__ == "__main__":
    main()