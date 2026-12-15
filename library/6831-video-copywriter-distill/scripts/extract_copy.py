#!/usr/bin/env python3
"""Extract short-video copy from share links or direct media URLs."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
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


DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)


def to_plain(value):
    if is_dataclass(value):
        return {key: to_plain(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {key: to_plain(item) for key, item in value.items()}
    if isinstance(value, list):
        return [to_plain(item) for item in value]
    return value


def extract_first_url(text: str) -> str:
    try:
        from parse_video_py.utils import extract_url

        url = extract_url(text)
        if url:
            return url
    except Exception:
        pass

    match = re.search(r"https?://[^\s\"'<>]+", text)
    if not match:
        raise ValueError("No URL found in input text.")
    return match.group(0).rstrip(".,;)")


def looks_like_direct_media_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.netloc.lower()
    path = parsed.path.lower()
    query = parsed.query.lower()

    if path.endswith((".mp4", ".m4a", ".mp3", ".wav", ".mov", ".m3u8")):
        return True
    if "mime_type=video_mp4" in query:
        return True
    if "douyinvod.com" in host or "bilivideo.com" in host:
        return True
    if host == "www.douyin.com" and path.startswith("/aweme/v1/play/"):
        return True
    return False


async def parse_video(input_text: str) -> dict:
    url = extract_first_url(input_text)
    if looks_like_direct_media_url(url):
        return {
            "source_url": url,
            "direct_media": True,
            "video_url": url,
            "cover_url": "",
            "title": "",
            "music_url": "",
            "images": [],
            "author": {"uid": "", "name": "", "avatar": ""},
        }

    from parse_video_py import parse_video_share_url

    info = await parse_video_share_url(url)
    result = to_plain(info)
    result["source_url"] = url
    result["direct_media"] = False
    return result


def run_checked(command: list[str]) -> None:
    try:
        subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Command not found: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        stderr = exc.stderr.decode("utf-8", errors="replace") if exc.stderr else ""
        raise RuntimeError(f"Command failed: {' '.join(command)}\n{stderr}") from exc


def download_file(url: str, out_path: Path) -> Path:
    import httpx

    headers = {"User-Agent": DEFAULT_USER_AGENT, "Referer": "https://www.douyin.com/"}
    with httpx.Client(follow_redirects=True, timeout=120, headers=headers) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            with out_path.open("wb") as handle:
                for chunk in response.iter_bytes():
                    if chunk:
                        handle.write(chunk)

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
            "-af",
            "highpass=f=80,lowpass=f=8000,afftdn=nf=-25",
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


def normalize_transcript(text: str) -> str:
    text = text.strip()
    text = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def to_simplified(text: str) -> str:
    try:
        import opencc

        return opencc.OpenCC("t2s").convert(text)
    except Exception:
        return text


def restore_basic_chinese_punctuation(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    if re.search(r"[。！？!?]$", text):
        return text

    question_tail = ("吗", "呢", "么", "是不是", "对不对", "有没有")
    exclaim_tail = ("呀", "啊", "吧")
    if text.endswith(question_tail):
        return text + "？"
    if text.endswith(exclaim_tail):
        return text + "！"
    return text + "。"


def check_transcription_runtime(ffmpeg_bin: str) -> None:
    if shutil.which(ffmpeg_bin) is None:
        raise RuntimeError(
            f"ffmpeg not found: {ffmpeg_bin}. Install ffmpeg and make sure it is on PATH.\n"
            "  Windows: winget install Gyan.FFmpeg  (restart the terminal after installing)\n"
            "  macOS:   brew install ffmpeg\n"
            "  Linux:   sudo apt update && sudo apt install -y ffmpeg\n"
            "Verify with: ffmpeg -version"
        )
    try:
        import whisper  # noqa: F401
    except ImportError as exc:
        raise RuntimeError(
            "Python package 'openai-whisper' is not installed. Run: pip install -r requirements.txt"
        ) from exc


def transcribe_audio(audio_path: Path, model_name: str, language: str) -> str:
    import whisper

    model = whisper.load_model(model_name)
    initial_prompt = (
        "以下是普通话短视频口播音频，请输出简体中文，保留原话，合理使用中文标点符号（，。！？）。"
    )
    result = model.transcribe(
        str(audio_path),
        language=language,
        fp16=False,
        initial_prompt=initial_prompt,
        condition_on_previous_text=True,
        temperature=[0.0, 0.2, 0.4],
        beam_size=5,
        verbose=False,
    )
    text = normalize_transcript(result.get("text", ""))
    text = to_simplified(text)
    return restore_basic_chinese_punctuation(text)


def validate_transcript(transcript: str) -> None:
    if not transcript.strip():
        raise RuntimeError(
            "Audio transcription returned empty text. The video may have no speech or the audio track may be inaccessible."
        )


def transcribe_video_url(
    video_url: str,
    *,
    model_name: str,
    language: str,
    ffmpeg_bin: str,
    keep_temp: bool,
) -> tuple[str, str | None]:
    check_transcription_runtime(ffmpeg_bin)

    temp_ctx = None
    if keep_temp:
        temp_dir = Path(tempfile.mkdtemp(prefix="video-copywriter-distill-"))
    else:
        temp_ctx = tempfile.TemporaryDirectory(prefix="video-copywriter-distill-")
        temp_dir = Path(temp_ctx.name)

    video_path = temp_dir / "video.mp4"
    audio_path = temp_dir / "audio.wav"

    try:
        download_file(video_url, video_path)
        extract_audio(video_path, audio_path, ffmpeg_bin)
        transcript = transcribe_audio(audio_path, model_name, language)
        validate_transcript(transcript)
        return transcript, str(temp_dir) if keep_temp else None
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


def build_payload(parsed: dict, transcript: str | None = None, temp_dir: str | None = None) -> dict:
    payload = {
        "source_url": parsed.get("source_url", ""),
        "platform": parsed.get("platform", "") or parsed.get("source", ""),
        "title": parsed.get("title", ""),
        "author": parsed.get("author", {}),
        "video_url": parsed.get("video_url", ""),
        "cover_url": parsed.get("cover_url", ""),
        "images": parsed.get("images", []),
        "direct_media": bool(parsed.get("direct_media", False)),
    }
    if transcript is not None:
        payload["transcript"] = transcript
        payload["corrected_transcript"] = transcript
    if temp_dir:
        payload["temp_dir"] = temp_dir
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Parse a short-video link and optionally transcribe its spoken copy."
    )
    parser.add_argument("--url", required=True, help="Share text, share URL, or direct media URL.")
    parser.add_argument(
        "--mode",
        choices=["parse", "transcribe", "both"],
        default="both",
        help="parse returns metadata; transcribe treats the URL as media; both parses then transcribes.",
    )
    parser.add_argument("--model", default="tiny", help="Whisper model name.")
    parser.add_argument("--language", default="Chinese", help="Whisper language.")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg executable.")
    parser.add_argument("--json", action="store_true", help="Print JSON for corpus ingestion.")
    parser.add_argument("--keep-temp", action="store_true", help="Keep downloaded media and audio files.")
    args = parser.parse_args()

    try:
        if args.mode == "transcribe":
            media_url = extract_first_url(args.url)
            parsed = asyncio.run(parse_video(media_url))
        else:
            parsed = asyncio.run(parse_video(args.url))

        if args.mode == "parse":
            print(json.dumps(build_payload(parsed), ensure_ascii=False, indent=2))
            return 0

        video_url = parsed.get("video_url") or ""
        if not video_url:
            raise RuntimeError("No video URL found. The source may be image-only or inaccessible.")

        transcript, temp_dir = transcribe_video_url(
            video_url,
            model_name=args.model,
            language=args.language,
            ffmpeg_bin=args.ffmpeg,
            keep_temp=args.keep_temp,
        )

        if args.json:
            print(json.dumps(build_payload(parsed, transcript, temp_dir), ensure_ascii=False, indent=2))
        else:
            print(transcript)
        return 0
    except Exception as exc:
        message = str(exc) or exc.__class__.__name__
        print(f"ERROR: {message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
