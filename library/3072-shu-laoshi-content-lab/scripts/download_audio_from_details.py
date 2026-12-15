#!/usr/bin/env python3
"""Download Douyin audio from saved aweme detail JSON files."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        marker = "Response body"
        if marker in text:
            body = text.split(marker, 1)[1].strip()
            return json.loads(body)
        raise


def first_url(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        for item in value:
            url = first_url(item)
            if url:
                return url
    if isinstance(value, dict):
        for key in ("main_url", "url", "uri"):
            url = first_url(value.get(key))
            if url and url.startswith("http"):
                return url
        for key in ("url_list", "urls"):
            url = first_url(value.get(key))
            if url:
                return url
    return ""


def audio_url(detail: dict[str, Any]) -> tuple[str, str]:
    aweme = detail.get("aweme_detail") or detail.get("aweme") or detail
    aweme_id = str(aweme.get("aweme_id") or aweme.get("id") or "")

    for item in aweme.get("video", {}).get("bit_rate_audio", []) or []:
        url = first_url(item.get("audio_meta", {}).get("url_list"))
        if url:
            return aweme_id, url

    music_url = first_url(aweme.get("music", {}).get("play_url", {}).get("url_list"))
    if music_url:
        return aweme_id, music_url

    raise ValueError(f"No audio URL found for {aweme_id or 'unknown aweme'}")


def download(url: str, output: Path, overwrite: bool) -> None:
    if output.exists() and not overwrite:
        print(f"skip existing {output}")
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg",
        "-y" if overwrite else "-n",
        "-hide_banner",
        "-loglevel",
        "error",
        "-headers",
        "Referer: https://www.douyin.com/\r\nUser-Agent: Mozilla/5.0\r\n",
        "-i",
        url,
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        str(output),
    ]
    subprocess.run(cmd, check=True)
    print(f"downloaded {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("details", nargs="+", help="aweme detail JSON files or glob patterns.")
    parser.add_argument("--out-dir", default="media", help="Directory for WAV files.")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    files: list[Path] = []
    for pattern in args.details:
        matches = sorted(Path().glob(pattern))
        files.extend(matches or [Path(pattern)])

    out_dir = Path(args.out_dir)
    for path in files:
        detail = load_json(path)
        aweme_id, url = audio_url(detail)
        if not aweme_id:
            aweme_id = path.stem.replace("aweme-detail-", "")
        download(url, out_dir / f"{aweme_id}.wav", args.overwrite)


if __name__ == "__main__":
    main()
