#!/usr/bin/env python3
"""Render a structured high-school lesson plan into an MP4.

The script is intentionally local-first: it renders slide images with Pillow,
assembles video with ffmpeg, and optionally uses pyttsx3 for offline TTS.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as exc:  # pragma: no cover - depends on runtime
    raise SystemExit(
        "Missing dependency: Pillow. Install with: python -m pip install Pillow"
    ) from exc


FONT_CANDIDATES = [
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\simsun.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


@dataclass
class Slide:
    heading: str
    problem: str
    bullets: list[str]
    equations: list[str]
    answer: str
    narration: str
    duration: float


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, help="Path to lesson plan JSON")
    parser.add_argument("--out", required=True, help="Output MP4 path")
    parser.add_argument("--workdir", default=None, help="Build directory")
    parser.add_argument("--aspect", default="9:16", choices=["9:16", "16:9", "1:1"])
    parser.add_argument("--size", default=None, help="Explicit size, e.g. 1080x1920")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument(
        "--tts",
        default="auto",
        choices=["auto", "none", "pyttsx3", "edge"],
        help="Local text-to-speech mode",
    )
    parser.add_argument("--rate", type=int, default=165, help="pyttsx3 speech rate")
    parser.add_argument(
        "--voice",
        default="zh-CN-XiaoxiaoNeural",
        help="edge-tts voice name, e.g. zh-CN-XiaoxiaoNeural or zh-CN-YunxiNeural",
    )
    parser.add_argument(
        "--edge-rate",
        default="+0%",
        help="edge-tts speaking rate, e.g. +0%, -10%, or +15%",
    )
    return parser.parse_args()


def load_plan(path: Path) -> tuple[dict, list[Slide]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    raw_slides = data.get("slides") or []
    if not raw_slides:
        raise SystemExit("Lesson plan must contain at least one slide.")

    slides: list[Slide] = []
    for index, item in enumerate(raw_slides, start=1):
        narration = clean_text(item.get("narration", ""))
        duration = float(item.get("duration") or estimate_duration(narration))
        slides.append(
            Slide(
                heading=clean_text(item.get("heading") or f"Slide {index}"),
                problem=clean_text(item.get("problem", "")),
                bullets=[clean_text(x) for x in item.get("bullets", []) if clean_text(x)],
                equations=[clean_text(x) for x in item.get("equations", []) if clean_text(x)],
                answer=clean_text(item.get("answer", "")),
                narration=narration,
                duration=max(4.0, duration),
            )
        )
    return data, slides


def clean_text(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def estimate_duration(text: str) -> float:
    if not text:
        return 7.0
    ascii_words = len(re.findall(r"[A-Za-z0-9]+", text))
    cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
    seconds = ascii_words / 2.25 + cjk_chars / 4.0 + 2.0
    return min(22.0, max(6.0, seconds))


def parse_size(args: argparse.Namespace) -> tuple[int, int]:
    if args.size:
        match = re.fullmatch(r"(\d+)x(\d+)", args.size.lower())
        if not match:
            raise SystemExit("--size must look like 1080x1920")
        return int(match.group(1)), int(match.group(2))
    if args.aspect == "16:9":
        return 1920, 1080
    if args.aspect == "1:1":
        return 1080, 1080
    return 1080, 1920


def find_font() -> str | None:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    font_path = find_font()
    if font_path:
        return ImageFont.truetype(font_path, size=size)
    return ImageFont.load_default()


def text_width(draw: ImageDraw.ImageDraw, text: str, text_font: ImageFont.ImageFont) -> int:
    if not text:
        return 0
    box = draw.textbbox((0, 0), text, font=text_font)
    return box[2] - box[0]


def wrap_text(
    draw: ImageDraw.ImageDraw,
    text: str,
    text_font: ImageFont.ImageFont,
    max_width: int,
    max_lines: int | None = None,
) -> list[str]:
    text = clean_text(text)
    if not text:
        return []

    tokens = re.findall(r"[A-Za-z0-9_./+\-*=<>^()]+|\s+|.", text)
    lines: list[str] = []
    line = ""
    for token in tokens:
        candidate = line + token
        if text_width(draw, candidate.strip(), text_font) <= max_width or not line:
            line = candidate
            continue
        lines.append(line.strip())
        line = token.strip()
        if max_lines and len(lines) >= max_lines:
            break
    if line and (not max_lines or len(lines) < max_lines):
        lines.append(line.strip())

    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
    if max_lines and lines and len(lines) == max_lines and text_width(draw, lines[-1], text_font) > max_width:
        lines[-1] = trim_to_width(draw, lines[-1], text_font, max_width)
    return lines


def trim_to_width(
    draw: ImageDraw.ImageDraw,
    text: str,
    text_font: ImageFont.ImageFont,
    max_width: int,
) -> str:
    ellipsis = "..."
    while text and text_width(draw, text + ellipsis, text_font) > max_width:
        text = text[:-1]
    return text + ellipsis if text else ellipsis


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    lines: Sequence[str],
    text_font: ImageFont.ImageFont,
    fill: str,
    line_gap: int,
) -> int:
    x, y = xy
    for line in lines:
        draw.text((x, y), line, font=text_font, fill=fill)
        box = draw.textbbox((x, y), line, font=text_font)
        y = box[3] + line_gap
    return y


def render_slide(
    out_path: Path,
    plan: dict,
    slide: Slide,
    index: int,
    total: int,
    size: tuple[int, int],
) -> None:
    width, height = size
    scale = width / 1080
    margin = int(width * 0.075)
    max_width = width - margin * 2

    bg = "#F7F5EF"
    ink = "#1F2528"
    muted = "#5C6468"
    teal = "#167A72"
    amber = "#C56A1A"
    blue = "#2F5E9E"
    line = "#D9D2C3"

    image = Image.new("RGB", size, bg)
    draw = ImageDraw.Draw(image)

    title_font = font(int(33 * scale))
    heading_font = font(int(58 * scale))
    body_font = font(int(39 * scale))
    small_font = font(int(27 * scale))
    equation_font = font(int(38 * scale))

    y = int(height * 0.045)
    subject = clean_text(plan.get("subject", "lesson")).upper()
    title = clean_text(plan.get("title", "Lesson"))
    badge = f"{subject}  {index}/{total}"
    draw.rounded_rectangle(
        (margin, y, margin + int(width * 0.34), y + int(52 * scale)),
        radius=int(14 * scale),
        fill=teal,
    )
    draw.text((margin + int(20 * scale), y + int(10 * scale)), badge, font=small_font, fill="white")

    title_lines = wrap_text(draw, title, title_font, max_width - int(width * 0.38), max_lines=2)
    draw_wrapped(
        draw,
        (margin + int(width * 0.39), y + int(3 * scale)),
        title_lines,
        title_font,
        muted,
        int(5 * scale),
    )

    y += int(105 * scale)
    draw.line((margin, y, width - margin, y), fill=line, width=max(1, int(2 * scale)))
    y += int(45 * scale)

    heading_lines = wrap_text(draw, slide.heading, heading_font, max_width, max_lines=3)
    y = draw_wrapped(draw, (margin, y), heading_lines, heading_font, ink, int(10 * scale))
    y += int(22 * scale)

    if slide.problem:
        problem_lines = wrap_text(draw, slide.problem, body_font, max_width - int(42 * scale), max_lines=5)
        box_h = int(36 * scale) + len(problem_lines) * int(54 * scale)
        draw.rounded_rectangle(
            (margin, y, width - margin, y + box_h),
            radius=int(16 * scale),
            fill="#FFFFFF",
            outline=line,
            width=max(1, int(2 * scale)),
        )
        draw.text((margin + int(24 * scale), y + int(18 * scale)), "Problem", font=small_font, fill=amber)
        y = draw_wrapped(
            draw,
            (margin + int(24 * scale), y + int(58 * scale)),
            problem_lines,
            body_font,
            ink,
            int(8 * scale),
        )
        y += int(36 * scale)

    for bullet in slide.bullets[:7]:
        bullet_lines = wrap_text(draw, bullet, body_font, max_width - int(58 * scale), max_lines=3)
        dot_y = y + int(20 * scale)
        draw.ellipse(
            (margin, dot_y, margin + int(18 * scale), dot_y + int(18 * scale)),
            fill=blue,
        )
        y = draw_wrapped(
            draw,
            (margin + int(42 * scale), y),
            bullet_lines,
            body_font,
            ink,
            int(9 * scale),
        )
        y += int(18 * scale)

    if slide.equations:
        y += int(10 * scale)
        for equation in slide.equations[:4]:
            equation_lines = wrap_text(draw, equation, equation_font, max_width - int(44 * scale), max_lines=3)
            box_h = int(32 * scale) + len(equation_lines) * int(54 * scale)
            draw.rounded_rectangle(
                (margin, y, width - margin, y + box_h),
                radius=int(14 * scale),
                fill="#EAF2F7",
                outline="#B9CEDC",
                width=max(1, int(2 * scale)),
            )
            draw_wrapped(
                draw,
                (margin + int(22 * scale), y + int(18 * scale)),
                equation_lines,
                equation_font,
                ink,
                int(8 * scale),
            )
            y += box_h + int(18 * scale)

    if slide.answer:
        answer_font = font(int(41 * scale))
        answer_lines = wrap_text(draw, slide.answer, answer_font, max_width - int(44 * scale), max_lines=3)
        box_h = int(42 * scale) + len(answer_lines) * int(58 * scale)
        bottom = min(height - int(150 * scale), max(y + box_h, height - int(280 * scale)))
        top = bottom - box_h
        draw.rounded_rectangle(
            (margin, top, width - margin, bottom),
            radius=int(16 * scale),
            fill="#FFF4E5",
            outline="#E1A64D",
            width=max(1, int(2 * scale)),
        )
        draw.text((margin + int(22 * scale), top + int(16 * scale)), "Answer", font=small_font, fill=amber)
        draw_wrapped(
            draw,
            (margin + int(22 * scale), top + int(58 * scale)),
            answer_lines,
            answer_font,
            ink,
            int(8 * scale),
        )

    footer = "Generated with local/open-source video workflow"
    footer_y = height - int(70 * scale)
    draw.line((margin, footer_y - int(18 * scale), width - margin, footer_y - int(18 * scale)), fill=line)
    draw.text((margin, footer_y), footer, font=small_font, fill=muted)

    image.save(out_path)


def srt_timestamp(seconds: float) -> str:
    millis = int(round(seconds * 1000))
    hours, rem = divmod(millis, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{ms:03}"


def write_srt(path: Path, slides: Sequence[Slide], durations: Sequence[float]) -> None:
    cursor = 0.0
    blocks: list[str] = []
    for index, (slide, duration) in enumerate(zip(slides, durations), start=1):
        start = cursor
        end = cursor + duration
        text = slide.narration or slide.heading
        lines = split_subtitle(text)
        blocks.append(
            f"{index}\n{srt_timestamp(start)} --> {srt_timestamp(end)}\n" + "\n".join(lines)
        )
        cursor = end
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")


def split_subtitle(text: str) -> list[str]:
    text = clean_text(text)
    if not text:
        return [""]
    chunks: list[str] = []
    line = ""
    for char in text:
        line += char
        limit = 28 if re.search(r"[\u4e00-\u9fff]", line) else 54
        if len(line) >= limit and char in " ,.;:!?。，；：！？":
            chunks.append(line.strip())
            line = ""
    if line:
        chunks.append(line.strip())
    return chunks[:4]


def concat_path(path: Path) -> str:
    return path.resolve().as_posix().replace("'", r"'\''")


def require_ffmpeg() -> str:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        return ffmpeg

    try:
        import imageio_ffmpeg  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "ffmpeg was not found on PATH and imageio-ffmpeg is not installed. "
            "Install one option with: python -m pip install imageio-ffmpeg"
        ) from exc
    return imageio_ffmpeg.get_ffmpeg_exe()


def ffprobe_duration(path: Path) -> float | None:
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        result = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            text=True,
            capture_output=True,
        )
        if result.returncode == 0:
            try:
                return float(result.stdout.strip())
            except ValueError:
                pass

    try:
        ffmpeg = require_ffmpeg()
    except SystemExit:
        return None
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path)],
        text=True,
        capture_output=True,
    )
    match = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", result.stderr)
    if not match:
        return None
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def generate_tts(
    slides: Sequence[Slide],
    workdir: Path,
    mode: str,
    rate: int,
    voice: str,
    edge_rate: str,
) -> tuple[Path | None, list[float] | None]:
    if mode == "none":
        return None, None

    if mode in {"auto", "edge"}:
        edge_result = generate_edge_tts(slides, workdir, voice, edge_rate, required=(mode == "edge"))
        if edge_result[0]:
            return edge_result

    if mode == "edge":
        return None, None

    return generate_pyttsx3_tts(slides, workdir, mode, rate)


def generate_edge_tts(
    slides: Sequence[Slide],
    workdir: Path,
    voice: str,
    edge_rate: str,
    required: bool,
) -> tuple[Path | None, list[float] | None]:
    try:
        import edge_tts  # type: ignore
    except ImportError as exc:
        if required:
            raise SystemExit("Missing dependency: edge-tts. Install with: python -m pip install edge-tts") from exc
        print("edge-tts skipped: package is not installed.", file=sys.stderr)
        return None, None

    audio_dir = workdir / "audio_edge"
    audio_dir.mkdir(parents=True, exist_ok=True)
    audio_files = [audio_dir / f"slide_{index:03}.mp3" for index in range(1, len(slides) + 1)]

    async def synthesize() -> None:
        for slide, audio_path in zip(slides, audio_files):
            text = slide.narration or slide.heading
            communicate = edge_tts.Communicate(text=text, voice=voice, rate=edge_rate)
            await communicate.save(str(audio_path))

    try:
        asyncio.run(synthesize())
    except Exception as exc:  # pragma: no cover - depends on network/service
        if required:
            raise SystemExit(f"edge-tts failed: {exc}") from exc
        print(f"edge-tts skipped: {exc}", file=sys.stderr)
        return None, None

    missing = [path for path in audio_files if not path.exists() or path.stat().st_size == 0]
    if missing:
        if required:
            raise SystemExit("edge-tts did not create usable audio files.")
        print("edge-tts skipped: no usable audio files were created.", file=sys.stderr)
        return None, None

    durations = [
        max(4.0, (ffprobe_duration(path) or estimate_duration(slides[i].narration)) + 0.35)
        for i, path in enumerate(audio_files)
    ]
    return concat_audio(audio_files, workdir, "narration_edge.wav"), durations


def generate_pyttsx3_tts(
    slides: Sequence[Slide],
    workdir: Path,
    mode: str,
    rate: int,
) -> tuple[Path | None, list[float] | None]:
    try:
        import pyttsx3  # type: ignore
    except ImportError:
        if mode == "pyttsx3":
            raise SystemExit("Missing dependency: pyttsx3. Install with: python -m pip install pyttsx3")
        print("TTS skipped: pyttsx3 is not installed.", file=sys.stderr)
        return None, None

    audio_dir = workdir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    engine = pyttsx3.init()
    engine.setProperty("rate", rate)

    audio_files: list[Path] = []
    for index, slide in enumerate(slides, start=1):
        text = slide.narration or slide.heading
        audio_path = audio_dir / f"slide_{index:03}.wav"
        engine.save_to_file(text, str(audio_path))
        audio_files.append(audio_path)
    engine.runAndWait()

    missing = [path for path in audio_files if not path.exists() or path.stat().st_size == 0]
    if missing:
        print("TTS skipped: pyttsx3 did not create usable audio files.", file=sys.stderr)
        return None, None

    durations = [
        max(4.0, (ffprobe_duration(path) or estimate_duration(slides[i].narration)) + 0.35)
        for i, path in enumerate(audio_files)
    ]

    return concat_audio(audio_files, workdir, "narration.wav"), durations


def concat_audio(audio_files: Sequence[Path], workdir: Path, filename: str) -> Path | None:
    audio_dir = workdir / "audio_concat"
    audio_dir.mkdir(parents=True, exist_ok=True)
    list_path = audio_dir / f"{Path(filename).stem}_concat.txt"
    list_path.write_text(
        "\n".join(f"file '{concat_path(path)}'" for path in audio_files) + "\n",
        encoding="utf-8",
    )
    out_audio = workdir / filename
    ffmpeg = require_ffmpeg()
    result = subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(list_path),
            "-c:a",
            "pcm_s16le",
            str(out_audio),
        ],
        text=True,
        capture_output=True,
    )
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        print("TTS skipped: ffmpeg could not concatenate narration files.", file=sys.stderr)
        return None
    return out_audio


def write_concat_file(path: Path, frames: Sequence[Path], durations: Sequence[float]) -> None:
    lines: list[str] = []
    for frame, duration in zip(frames, durations):
        lines.append(f"file '{concat_path(frame)}'")
        lines.append(f"duration {duration:.3f}")
    lines.append(f"file '{concat_path(frames[-1])}'")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_ffmpeg(
    concat_file: Path,
    out_path: Path,
    fps: int,
    audio_path: Path | None,
    workdir: Path,
) -> None:
    ffmpeg = require_ffmpeg()
    temp_video = workdir / "video_no_audio.mp4" if audio_path else out_path
    command = [
        ffmpeg,
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-vf",
        f"fps={fps},format=yuv420p",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        str(temp_video),
    ]
    result = subprocess.run(command, text=True, capture_output=True)
    if result.returncode != 0:
        print(result.stderr, file=sys.stderr)
        raise SystemExit("ffmpeg video render failed.")

    if audio_path:
        mux = [
            ffmpeg,
            "-y",
            "-i",
            str(temp_video),
            "-i",
            str(audio_path),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            str(out_path),
        ]
        result = subprocess.run(mux, text=True, capture_output=True)
        if result.returncode != 0:
            print(result.stderr, file=sys.stderr)
            raise SystemExit("ffmpeg audio mux failed.")


def main() -> None:
    args = parse_args()
    plan_path = Path(args.plan)
    out_path = Path(args.out)
    workdir = Path(args.workdir) if args.workdir else out_path.with_suffix("").with_name(out_path.stem + "_build")
    frames_dir = workdir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    plan, slides = load_plan(plan_path)
    size = parse_size(args)

    audio_path, tts_durations = generate_tts(
        slides,
        workdir,
        args.tts,
        args.rate,
        args.voice,
        args.edge_rate,
    )
    durations = tts_durations or [slide.duration for slide in slides]

    frames: list[Path] = []
    for index, slide in enumerate(slides, start=1):
        frame = frames_dir / f"slide_{index:03}.png"
        render_slide(frame, plan, slide, index, len(slides), size)
        frames.append(frame)

    concat_file = workdir / "frames.txt"
    write_concat_file(concat_file, frames, durations)
    run_ffmpeg(concat_file, out_path, args.fps, audio_path, workdir)

    srt_path = out_path.with_suffix(".srt")
    write_srt(srt_path, slides, durations)

    duration = ffprobe_duration(out_path)
    duration_text = f"{duration:.1f}s" if duration else "unknown duration"
    print(f"Wrote {out_path} ({duration_text})")
    print(f"Wrote {srt_path}")
    print(f"Build files: {workdir}")


if __name__ == "__main__":
    main()
