#!/usr/bin/env python3
"""Burn SRT subtitles hard into video using PIL — no libass needed."""

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import pysrt


def get_video_info(video_path: str) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_streams", video_path],
        capture_output=True, text=True, check=True,
    )
    streams = json.loads(out.stdout)["streams"]
    v = next(s for s in streams if s["codec_type"] == "video")
    # Use avg_frame_rate — r_frame_rate can be inflated (e.g. 120/1 for a 30fps VFR video)
    num, den = map(int, v["avg_frame_rate"].split("/"))
    fps = num / den if den else 30.0
    return {"width": int(v["width"]), "height": int(v["height"]), "fps": fps}


def load_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
        "/System/Library/Fonts/SFNSDisplay.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_subtitle(img: Image.Image, text: str, font: ImageFont.FreeTypeFont) -> None:
    draw = ImageDraw.Draw(img)
    w, h = img.size
    clean = text.replace("<br />", "\n").replace("<i>", "").replace("</i>", "").strip()

    bbox = draw.textbbox((0, 0), clean, font=font, align="center")
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (w - tw) // 2
    y = h - th - int(h * 0.06)

    # Black shadow
    for dx, dy in [(-2, -2), (2, -2), (-2, 2), (2, 2)]:
        draw.text((x + dx, y + dy), clean, fill=(0, 0, 0), font=font, align="center")
    # White text
    draw.text((x, y), clean, fill=(255, 255, 255), font=font, align="center")


def burn(video_path: Path, srt_path: Path, output_path: Path) -> None:
    info = get_video_info(str(video_path))
    w, h, fps = info["width"], info["height"], info["fps"]
    font = load_font(max(24, int(h * 0.04)))

    subs = pysrt.open(str(srt_path))
    frame_size = w * h * 3

    reader = subprocess.Popen(
        ["ffmpeg", "-i", str(video_path),
         "-vf", f"fps={fps}",          # normalise VFR / inflated r_frame_rate
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    writer = subprocess.Popen(
        ["ffmpeg", "-y",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
         "-i", str(video_path),
         "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-crf", "18", "-preset", "fast",
         "-c:a", "copy",
         str(output_path)],
        stdin=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )

    frame_num = 0
    while True:
        raw = reader.stdout.read(frame_size)
        if len(raw) < frame_size:
            break

        ts_ms = (frame_num / fps) * 1000
        frame_num += 1

        active = next(
            (s.text for s in subs if s.start.ordinal <= ts_ms <= s.end.ordinal),
            None,
        )

        if active:
            img = Image.frombytes("RGB", (w, h), raw)
            draw_subtitle(img, active, font)
            raw = img.tobytes()

        writer.stdin.write(raw)

        if frame_num % 300 == 0:
            mins = ts_ms / 60000
            print(f"  {mins:.1f} min ...", end="\r", flush=True)

    reader.stdout.close()
    writer.stdin.close()
    writer.wait()
    print(f"  → {output_path.name}")


if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()

    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    if target.is_file() and target.suffix == ".mp4":
        videos = [target]
    else:
        videos = [f for f in sorted(target.glob("*.mp4")) if "_subtitled" not in f.name]

    for mp4 in videos:
        srt = mp4.with_suffix(".srt")
        if not srt.exists():
            print(f"跳過 {mp4.name}（無 SRT）")
            continue
        out = mp4.parent / (mp4.stem + "_subtitled.mp4")
        print(f"\n[{mp4.name}]")
        burn(mp4, srt, out)

    print("\n全部完成")
