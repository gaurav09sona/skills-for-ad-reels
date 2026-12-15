#!/usr/bin/env python3
"""Download Douyin videos from saved aweme detail JSON files."""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def first_url(value: Any) -> str:
    if isinstance(value, str) and value.startswith("http"):
        return value
    if isinstance(value, list):
        for item in value:
            url = first_url(item)
            if url:
                return url
    if isinstance(value, dict):
        for key in ("url_list", "main_url", "url"):
            url = first_url(value.get(key))
            if url:
                return url
    return ""


def video_url(detail: dict[str, Any]) -> tuple[str, str]:
    aweme = detail.get("aweme_detail") or detail
    aweme_id = str(aweme.get("aweme_id") or aweme.get("id") or "")
    video = aweme.get("video", {})

    candidates = [
        video.get("play_addr_h264"),
        video.get("play_addr"),
        (video.get("bit_rate") or [{}])[0].get("play_addr") if video.get("bit_rate") else None,
        video.get("download_addr"),
    ]
    for candidate in candidates:
        url = first_url(candidate)
        if url:
            return aweme_id, url
    raise ValueError(f"No video URL found for {aweme_id or 'unknown aweme'}")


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
        "-c",
        "copy",
        str(output),
    ]
    subprocess.run(cmd, check=True)
    print(f"downloaded {output}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("details", nargs="+", help="aweme detail JSON files or glob patterns.")
    parser.add_argument("--out-dir", default="videos", help="Directory for MP4 files.")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    files: list[Path] = []
    for pattern in args.details:
        matches = sorted(Path().glob(pattern))
        files.extend(matches or [Path(pattern)])

    for path in files:
        aweme_id, url = video_url(load_json(path))
        if not aweme_id:
            aweme_id = path.stem.replace("aweme-detail-", "")
        download(url, Path(args.out_dir) / f"{aweme_id}.mp4", args.overwrite)


if __name__ == "__main__":
    main()
