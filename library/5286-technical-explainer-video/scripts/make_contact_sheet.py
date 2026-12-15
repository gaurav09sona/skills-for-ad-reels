#!/usr/bin/env python3
"""Extract evenly spaced full-resolution frames and build a review contact sheet."""

from __future__ import annotations

import argparse
import math
import shutil
import subprocess
from pathlib import Path


def run(command: list[str]) -> str:
    result = subprocess.run(command, check=True, text=True, capture_output=True)
    return result.stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--interval", type=float, default=20.0)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--frames-dir", type=Path, required=True)
    parser.add_argument("--columns", type=int, default=3)
    parser.add_argument("--thumb-width", type=int, default=426)
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        raise SystemExit("ffmpeg and ffprobe must be available on PATH")
    if not args.video.is_file():
        raise SystemExit(f"video not found: {args.video}")

    duration = float(run([
        ffprobe, "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(args.video),
    ]))
    args.frames_dir.mkdir(parents=True, exist_ok=True)
    times = []
    current = 0.0
    while current < duration:
        times.append(current)
        current += args.interval
    if not times or duration - times[-1] > 1.0:
        times.append(max(0.0, duration - 0.1))

    frames = []
    for index, timestamp in enumerate(times):
        frame = args.frames_dir / f"frame-{index:03d}-{timestamp:08.3f}.png"
        subprocess.run([
            ffmpeg, "-y", "-loglevel", "error", "-ss", f"{timestamp:.3f}",
            "-i", str(args.video), "-frames:v", "1", str(frame),
        ], check=True)
        frames.append(frame)

    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as error:
        raise SystemExit("Pillow is required to assemble the contact sheet") from error

    opened = [Image.open(frame).convert("RGB") for frame in frames]
    ratio = opened[0].height / opened[0].width
    thumb_height = round(args.thumb_width * ratio)
    label_height = 34
    rows = math.ceil(len(opened) / args.columns)
    sheet = Image.new("RGB", (args.columns * args.thumb_width, rows * (thumb_height + label_height)), (20, 20, 24))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()
    for index, (frame, image) in enumerate(zip(frames, opened)):
        image.thumbnail((args.thumb_width, thumb_height))
        x = index % args.columns * args.thumb_width
        y = index // args.columns * (thumb_height + label_height)
        sheet.paste(image, (x, y))
        draw.text((x + 8, y + thumb_height + 8), frame.stem, fill=(245, 245, 245), font=font)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
