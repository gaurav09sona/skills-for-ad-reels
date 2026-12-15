#!/usr/bin/env python3
"""Build a before/at/after contact sheet for important narration beat cues."""

from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
from pathlib import Path


def review_font(ImageFont, requested: Path | None, size: int):
    candidates = []
    if requested:
        candidates.append(requested.expanduser())
    candidates.extend([
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/System/Library/Fonts/Hiragino Sans GB.ttc"),
        Path("/System/Library/Fonts/STHeiti Medium.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJKsc-Regular.otf"),
        Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
    ])
    for candidate in candidates:
        if candidate.is_file():
            try:
                return ImageFont.truetype(str(candidate), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--sync-report", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--frames-dir", type=Path, required=True)
    parser.add_argument("--pre", type=float, default=0.25)
    parser.add_argument("--post", type=float, default=0.50)
    parser.add_argument("--thumb-width", type=int, default=240)
    parser.add_argument("--groups-per-row", type=int, default=1)
    parser.add_argument("--all-beats", action="store_true")
    parser.add_argument(
        "--only",
        action="append",
        default=[],
        metavar="SCENE/BEAT",
        help="review only an exact scene/beat pair; may be repeated",
    )
    parser.add_argument("--times-output", type=Path)
    parser.add_argument("--font", type=Path, help="optional TrueType/OpenType font for Unicode labels")
    parser.add_argument("--font-size", type=int, default=13)
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise SystemExit("ffmpeg must be available on PATH")
    if not args.video.is_file():
        raise SystemExit(f"video not found: {args.video}")
    if not args.sync_report.is_file():
        raise SystemExit(f"sync report not found: {args.sync_report}")
    if args.pre < 0 or args.post < 0 or args.groups_per_row < 1:
        raise SystemExit("offsets must be non-negative and groups-per-row must be positive")

    report = json.loads(args.sync_report.read_text(encoding="utf-8"))
    only = set(args.only)
    selected = []
    for scene in report.get("scenes", []):
        for beat in scene.get("beats", []):
            name = f"{scene['id']}/{beat['id']}"
            if only and name not in only:
                continue
            if only or args.all_beats or beat.get("review"):
                selected.append({
                    "name": name,
                    "cue": float(beat["global_cue"]),
                    "text": str(beat.get("text", "")),
                })
    if not selected:
        raise SystemExit("no beats selected; mark beats with review=true or pass --all-beats")

    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError as error:
        raise SystemExit("Pillow is required to assemble the synchronization review") from error

    args.frames_dir.mkdir(parents=True, exist_ok=True)
    group_images = []
    time_rows = []
    font = review_font(ImageFont, args.font, args.font_size)
    for index, beat in enumerate(selected):
        frames = []
        for label, offset in (("pre", -args.pre), ("cue", 0.0), ("post", args.post)):
            timestamp = max(0.0, beat["cue"] + offset)
            frame = args.frames_dir / f"{index:03d}-{label}-{timestamp:09.3f}.png"
            subprocess.run([
                ffmpeg, "-y", "-loglevel", "error", "-ss", f"{timestamp:.3f}",
                "-i", str(args.video), "-frames:v", "1", "-update", "1", str(frame),
            ], check=True)
            frames.append(Image.open(frame).convert("RGB"))
            time_rows.append(f"{beat['name']}\t{label}\t{timestamp:.3f}\n")

        ratio = frames[0].height / frames[0].width
        thumb_height = round(args.thumb_width * ratio)
        label_height = 44
        group = Image.new("RGB", (args.thumb_width * 3, thumb_height + label_height), (18, 20, 25))
        draw = ImageDraw.Draw(group)
        for frame_index, frame in enumerate(frames):
            frame.thumbnail((args.thumb_width, thumb_height))
            group.paste(frame, (frame_index * args.thumb_width, 0))
        label = f"{beat['name']}   -{args.pre:.2f}s | cue | +{args.post:.2f}s"
        draw.text((6, thumb_height + 5), label, fill=(245, 245, 245), font=font)
        text = beat["text"].replace("\n", " ")
        if len(text) > 70:
            text = text[:67] + "..."
        draw.text((6, thumb_height + 23), text, fill=(180, 190, 205), font=font)
        group_images.append(group)

    group_width = args.thumb_width * 3
    group_height = group_images[0].height
    rows = math.ceil(len(group_images) / args.groups_per_row)
    sheet = Image.new(
        "RGB",
        (group_width * args.groups_per_row, group_height * rows),
        (18, 20, 25),
    )
    for index, group in enumerate(group_images):
        sheet.paste(group, ((index % args.groups_per_row) * group_width, (index // args.groups_per_row) * group_height))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.output)
    if args.times_output:
        args.times_output.parent.mkdir(parents=True, exist_ok=True)
        args.times_output.write_text("".join(time_rows), encoding="utf-8")
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
