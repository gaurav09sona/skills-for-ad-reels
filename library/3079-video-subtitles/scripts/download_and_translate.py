#!/usr/bin/env python3
"""
YouTube Video + Auto-Translated Subtitles Downloader
Downloads video, fetches English auto-subtitles, translates to Indonesian using AI.

Usage:
    python download_and_translate.py "URL_YOUTUBE" [--burn] [--ai-api YOUR_API_KEY]

Requirements:
    pip install yt-dlp requests pysrt
    - ffmpeg (for burning subtitles)
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

try:
    import pysrt
except ImportError:
    print("Installing pysrt...")
    subprocess.run([sys.executable, "-m", "pip", "install", "pysrt"], capture_output=True)
    import pysrt

try:
    import requests
except ImportError:
    print("Installing requests...")
    subprocess.run([sys.executable, "-m", "pip", "install", "requests"], capture_output=True)
    import requests


# --- CONFIG ---
DEFAULT_AI_API = os.environ.get("AI_API_URL", "https://api.freemodel.dev/v1/chat/completions")
DEFAULT_AI_KEY = os.environ.get("AI_API_KEY", "")
DEFAULT_AI_MODEL = os.environ.get("AI_MODEL", "mimo/mimo-v2-pro")
CHUNK_SIZE = 40  # subtitles per chunk to translate
OUTPUT_DIR = Path("./downloads")


def download_video(url: str, output_dir: Path) -> dict:
    """Download video and auto-generated English subtitles."""
    output_dir.mkdir(parents=True, exist_ok=True)

    print("Fetching video info...")
    info_cmd = ["yt-dlp", "--dump-json", "--no-download", url]
    result = subprocess.run(info_cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"Error fetching info: {result.stderr}")
        sys.exit(1)

    info = json.loads(result.stdout)
    title = info.get("title", "video")
    safe_title = re.sub(r'[<>:"/\\|?*]', '_', title)

    print(f"Title: {title}")
    print(f"Duration: {info.get('duration', 0) // 60}m {info.get('duration', 0) % 60}s")

    print("\nDownloading video + English subtitles...")
    dl_cmd = [
        "yt-dlp",
        "-f", "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
        "--merge-output-format", "mp4",
        "--write-auto-sub", "--sub-lang", "en", "--convert-subs", "srt",
        "-o", str(output_dir / f"{safe_title}.%(ext)s"),
        "--no-progress", url
    ]
    result = subprocess.run(dl_cmd, capture_output=True, text=True)
    if result.returncode != 0:
        # Fallback: simpler format selection
        dl_cmd[3] = "best"
        result = subprocess.run(dl_cmd, capture_output=True, text=True)

    sub_file = output_dir / f"{safe_title}.en.srt"
    video_file = output_dir / f"{safe_title}.mp4"

    if not sub_file.exists():
        srt_files = list(output_dir.glob("*.srt"))
        if srt_files:
            sub_file = srt_files[0]
        else:
            print("No subtitle file found. Video may lack auto-generated subtitles.")
            return {"video": video_file, "subtitle_en": None, "subtitle_id": None, "title": safe_title}

    print(f"Video: {video_file}")
    print(f"Subtitle (EN): {sub_file}")
    return {"video": video_file, "subtitle_en": sub_file, "subtitle_id": None, "title": safe_title}


def parse_srt(filepath: Path) -> list[dict]:
    """Parse SRT file into list of entries."""
    subs = pysrt.open(str(filepath), encoding='utf-8', error_handling='replace')
    return [{"index": sub.index, "start": sub.start, "end": sub.end, "text": sub.text.strip()} for sub in subs]


def translate_chunk(texts: list[str], api_url: str, api_key: str, model: str) -> list[str]:
    """Translate a chunk of English texts to Indonesian using AI."""
    numbered = "\n".join(f"{i+1}. {t}" for i, t in enumerate(texts))
    prompt = f"""Translate the following numbered subtitle lines from English to Indonesian (Bahasa Indonesia).
Keep the numbering. Only return the translations, one per line, matching the numbers.
Do not add explanations, just the translations.\n\n{numbered}"""

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a professional subtitle translator. Translate English to Indonesian naturally and accurately. Keep translations concise for subtitles. Only output the translated lines with numbers, nothing else."},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 4096
    }

    for attempt in range(3):
        try:
            resp = requests.post(api_url, headers=headers, json=payload, timeout=120)
            if resp.status_code == 200:
                content = resp.json()["choices"][0]["message"]["content"].strip()
                lines = []
                for line in content.split("\n"):
                    line = line.strip()
                    if not line:
                        continue
                    cleaned = re.sub(r'^\d+[\.\)]\s*', '', line)
                    if cleaned:
                        lines.append(cleaned)
                while len(lines) < len(texts):
                    lines.append(texts[len(lines)])  # fallback to English
                return lines[:len(texts)]
            elif resp.status_code == 429:
                wait = 2 ** (attempt + 1)
                print(f"Rate limited, waiting {wait}s...")
                time.sleep(wait)
            else:
                print(f"API error {resp.status_code}: {resp.text[:200]}")
                time.sleep(2)
        except Exception as e:
            print(f"Request error: {e}")
            time.sleep(2)

    print("Translation failed after retries, using English subtitles")
    return texts


def translate_subtitles(entries: list[dict], api_url: str, api_key: str, model: str) -> list[dict]:
    """Translate all subtitle entries to Indonesian."""
    total = len(entries)
    print(f"\nTranslating {total} subtitle lines (model: {model}, chunk: {CHUNK_SIZE})...")
    translated = []
    for i in range(0, total, CHUNK_SIZE):
        chunk = entries[i:i + CHUNK_SIZE]
        texts = [e["text"] for e in chunk]
        pct = min(100, int((i + len(chunk)) / total * 100))
        print(f"  [{pct}%] Lines {i+1}-{i+len(chunk)}...", end="", flush=True)
        translated_texts = translate_chunk(texts, api_url, api_key, model)
        for entry, new_text in zip(chunk, translated_texts):
            translated.append({**entry, "text": new_text})
        print(" done")
        if i + CHUNK_SIZE < total:
            time.sleep(0.5)
    return translated


def write_srt(entries: list[dict], filepath: Path):
    """Write translated entries to SRT file."""
    subs = pysrt.SubRipFile()
    for entry in entries:
        subs.append(pysrt.SubRipItem(index=entry["index"], start=entry["start"], end=entry["end"], text=entry["text"]))
    subs.save(str(filepath), encoding='utf-8')
    print(f"Saved: {filepath}")


def burn_subtitles(video: Path, subtitle: Path, output: Path):
    """Burn subtitles into video using ffmpeg."""
    print(f"Burning subtitles into video...")
    # Use forward slashes for ffmpeg on Windows
    sub_path = str(subtitle).replace("\\", "/")
    cmd = [
        "ffmpeg", "-y", "-i", str(video),
        "-vf", f"subtitles='{sub_path}':force_style='FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2,Shadow=1,MarginV=30'",
        "-c:a", "copy", str(output)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        cmd[4] = f"subtitles={sub_path}"
        result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"Video with subtitles: {output}")
    else:
        print(f"FFmpeg error: {result.stderr[-500:]}")


def main():
    parser = argparse.ArgumentParser(description="Download YouTube video + auto-translate subtitles")
    parser.add_argument("url", help="YouTube video URL")
    parser.add_argument("--burn", action="store_true", help="Burn subtitles into video")
    parser.add_argument("--ai-api", default=DEFAULT_AI_API, help="AI API endpoint")
    parser.add_argument("--ai-key", default=DEFAULT_AI_KEY, help="AI API key")
    parser.add_argument("--ai-model", default=DEFAULT_AI_MODEL, help="AI model name")
    parser.add_argument("--output", "-o", default=str(OUTPUT_DIR), help="Output directory")
    args = parser.parse_args()

    output_dir = Path(args.output)
    print("=" * 60)
    print("YouTube Subtitle Translator (EN -> ID)")
    print("=" * 60)

    result = download_video(args.url, output_dir)
    if not result["subtitle_en"]:
        print("No English subtitles found.")
        return

    entries = parse_srt(result["subtitle_en"])
    print(f"Found {len(entries)} subtitle entries")
    translated = translate_subtitles(entries, args.ai_api, args.ai_key, args.ai_model)

    id_sub_path = result["subtitle_en"].parent / result["subtitle_en"].name.replace(".en.srt", ".id.srt")
    write_srt(translated, id_sub_path)

    if args.burn and result["video"].exists():
        burned_path = result["video"].parent / result["video"].name.replace(".mp4", "_subtitle_id.mp4")
        burn_subtitles(result["video"], id_sub_path, burned_path)

    print("\n" + "=" * 60)
    print(f"Video:      {result['video']}")
    print(f"Sub (EN):   {result['subtitle_en']}")
    print(f"Sub (ID):   {id_sub_path}")
    if args.burn:
        print(f"Video+Sub:  {result['video'].parent / result['video'].name.replace('.mp4', '_subtitle_id.mp4')}")
    print("=" * 60)


if __name__ == "__main__":
    main()
