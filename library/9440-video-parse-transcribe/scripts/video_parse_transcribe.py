#!/usr/bin/env python
"""Parse video links and optionally transcribe audio with Whisper tiny."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import asdict, is_dataclass
from pathlib import Path
from urllib.parse import urlparse


SCRIPT_DIR = Path(__file__).resolve().parent
VENDOR_DIR = SCRIPT_DIR / "vendor"
if VENDOR_DIR.exists():
    sys.path.insert(0, str(VENDOR_DIR))


DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def to_plain(value):
    if is_dataclass(value):
        return {k: to_plain(v) for k, v in asdict(value).items()}
    if isinstance(value, dict):
        return {k: to_plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [to_plain(v) for v in value]
    return value


def extract_first_url(text: str) -> str:
    from parse_video_py.utils import extract_url

    url = extract_url(text)
    if not url:
        raise ValueError("No URL found in input text.")
    return url


def looks_like_direct_media_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    path = parsed.path.lower()
    if path.endswith((".mp4", ".m4a", ".mp3", ".wav")):
        return True
    if "mime_type=video_mp4" in parsed.query:
        return True
    if "douyinvod.com" in host or "bilivideo.com" in host:
        return True
    if host == "www.douyin.com" and path.startswith("/aweme/v1/play/"):
        return True
    return False


async def parse_video(input_text: str) -> dict:
    from parse_video_py import parse_video_share_url

    url = extract_first_url(input_text)
    if looks_like_direct_media_url(url):
        return {
            "video_url": url,
            "cover_url": "",
            "title": "",
            "music_url": "",
            "images": [],
            "author": {"uid": "", "name": "", "avatar": ""},
            "source_url": url,
            "direct_media": True,
        }

    info = await parse_video_share_url(url)
    result = to_plain(info)
    result["source_url"] = url
    result["direct_media"] = False
    return result


def run_checked(cmd: list[str]) -> None:
    try:
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Command not found: {cmd[0]}") from exc
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.decode("utf-8", errors="replace") if exc.stderr else ""
        raise RuntimeError(f"Command failed: {' '.join(cmd)}\n{stderr}") from exc


def download_file(url: str, out_path: Path) -> Path:
    import httpx

    headers = {"User-Agent": DEFAULT_UA, "Referer": "https://www.douyin.com/"}
    with httpx.Client(follow_redirects=True, timeout=120, headers=headers) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            with out_path.open("wb") as f:
                for chunk in response.iter_bytes():
                    if chunk:
                        f.write(chunk)
    if out_path.stat().st_size == 0:
        raise RuntimeError("Downloaded file is empty.")
    return out_path


def extract_audio(video_path: Path, audio_path: Path, ffmpeg_bin: str) -> Path:
    run_checked(
        [
            ffmpeg_bin,
            "-y",
            "-i",
            str(video_path),
            "-vn",
            "-acodec",
            "pcm_s16le",
            "-ar",
            "16000",
            "-ac",
            "1",
            str(audio_path),
        ]
    )
    return audio_path


def transcribe_audio(audio_path: Path, model_name: str, language: str) -> str:
    import whisper

    model = whisper.load_model(model_name)
    result = model.transcribe(str(audio_path), language=language, fp16=False)
    return result.get("text", "").strip()


def transcribe_video_url(
    video_url: str,
    *,
    model_name: str,
    language: str,
    ffmpeg_bin: str,
    keep_temp: bool,
) -> tuple[str, str | None]:
    temp_ctx = None
    if keep_temp:
        temp_dir = Path(tempfile.mkdtemp(prefix="video-parse-transcribe-"))
    else:
        temp_ctx = tempfile.TemporaryDirectory(prefix="video-parse-transcribe-")
        temp_dir = Path(temp_ctx.name)
    video_path = temp_dir / "video.mp4"
    audio_path = temp_dir / "audio.wav"

    try:
        download_file(video_url, video_path)
        extract_audio(video_path, audio_path, ffmpeg_bin)
        transcript = transcribe_audio(audio_path, model_name, language)
        return transcript, str(temp_dir) if keep_temp else None
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Parse a video URL and optionally transcribe it with Whisper."
    )
    parser.add_argument("--url", required=True, help="Video share text or URL.")
    parser.add_argument(
        "--mode",
        choices=["parse", "transcribe", "both"],
        default="both",
        help="parse returns metadata; transcribe treats URL as direct media; both parses then transcribes.",
    )
    parser.add_argument("--model", default="tiny", help="Whisper model name.")
    parser.add_argument("--language", default="Chinese", help="Whisper language.")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--keep-temp", action="store_true", help="Keep temp files.")
    args = parser.parse_args()

    try:
        parsed = asyncio.run(parse_video(args.url))
        if args.mode == "parse":
            print(json.dumps(parsed, ensure_ascii=False, indent=2))
            return 0

        video_url = parsed.get("video_url") or ""
        if not video_url:
            raise RuntimeError("No video_url found. This may be an image-only post.")

        transcript, kept_dir = transcribe_video_url(
            video_url,
            model_name=args.model,
            language=args.language,
            ffmpeg_bin=args.ffmpeg,
            keep_temp=args.keep_temp,
        )

        if args.json:
            payload = {"parse": parsed, "transcript": transcript}
            if kept_dir:
                payload["temp_dir"] = kept_dir
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(transcript)
        return 0
    except Exception as exc:
        message = str(exc) or exc.__class__.__name__
        print(f"ERROR: {message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
