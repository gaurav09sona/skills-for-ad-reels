#!/usr/bin/env python3
"""Place an untouched, 1:1 source photo above a generated CLEAN flat-design illustration,
then render a centered serif title and italic subtitle at the bottom."""
from __future__ import annotations
import argparse
import re
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError as exc:
    raise SystemExit("Pillow is required: install it with `python -m pip install Pillow`") from exc

TITLE_RE = re.compile(r"^[A-Z].{1,80}$")
SUBTITLE_RE = re.compile(r"^[a-z].{1,120}$")


def load_serif_font(size: int, italic: bool = False, explicit: Path | None = None) -> ImageFont.ImageFont:
    """Load an elegant serif font, preferring Georgia, then Times, then system fallbacks."""
    candidates = []
    if italic:
        candidates.extend([
            explicit,
            Path("C:/Windows/Fonts/georgiai.ttf"),
            Path("C:/Windows/Fonts/timesi.ttf"),
            Path("C:/Windows/Fonts/cambriai.ttf"),
            Path("C:/Windows/Fonts/GARAIT.TTF"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"),
            Path("/System/Library/Fonts/Georgia.ttf"),
            Path("/System/Library/Fonts/Times.ttc"),
        ])
    else:
        candidates.extend([
            explicit,
            Path("C:/Windows/Fonts/georgia.ttf"),
            Path("C:/Windows/Fonts/times.ttf"),
            Path("C:/Windows/Fonts/cambria.ttc"),
            Path("C:/Windows/Fonts/GARA.TTF"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"),
            Path("/System/Library/Fonts/Georgia.ttf"),
            Path("/System/Library/Fonts/Times.ttc"),
        ])
    for candidate in candidates:
        if candidate and candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default(size=size)


def resize_panel_full_frame(image: Image.Image, width: int) -> Image.Image:
    image = ImageOps.exif_transpose(image).convert("RGB")
    height = round(image.height * width / image.width)
    return image.resize((width, height), Image.Resampling.LANCZOS)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("original", type=Path)
    parser.add_argument("lower_panel", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--title", required=True, help="Poetic title in Title Case, 2-6 words")
    parser.add_argument("--subtitle", required=True, help="Lowercase comma-separated descriptive tags")
    parser.add_argument("--font", type=Path)
    args = parser.parse_args()

    if not TITLE_RE.match(args.title):
        raise SystemExit(
            'Invalid --title; expected a Title Case phrase starting with an uppercase letter, 2-6 words'
        )
    if not SUBTITLE_RE.match(args.subtitle):
        raise SystemExit(
            'Invalid --subtitle; expected lowercase comma-separated descriptive tags'
        )

    with Image.open(args.original) as opened:
        source = ImageOps.exif_transpose(opened).convert("RGB")
    with Image.open(args.lower_panel) as opened:
        panel = ImageOps.exif_transpose(opened).convert("RGB")

    # The photograph is pasted at native pixel dimensions. Never resize or crop it.
    photo = source
    width = photo.width
    photo_height = photo.height
    lower = resize_panel_full_frame(panel, width)
    lower_height = lower.height
    lower_ratio = lower_height / photo_height
    if not 1.10 <= lower_ratio <= 1.60:
        raise SystemExit(
            f"Illustrative panel aspect ratio is incompatible: displayed height/photo height={lower_ratio:.3f}; "
            "regenerate the complete panel at a ratio yielding 1.10-1.60 without cropping"
        )

    height = photo_height + lower_height
    canvas = Image.new("RGB", (width, height), "white")
    canvas.paste(photo, (0, 0))
    canvas.paste(lower, (0, photo_height))

    draw = ImageDraw.Draw(canvas)
    base = min(width, height)

    # Title: serif, regular weight, larger
    title_size = max(18, round(base * 0.028))
    title_font = load_serif_font(title_size, italic=False, explicit=args.font)

    # Subtitle: serif, italic, smaller
    subtitle_size = max(13, round(base * 0.018))
    subtitle_font = load_serif_font(subtitle_size, italic=True, explicit=args.font)

    # Text color: soft dark gray, not pure black
    text_color = (85, 82, 75)

    # Position: centered at the bottom of the lower panel
    lower_y = photo_height
    lower_height_val = lower_height

    # Title position: centered horizontally, near bottom
    title_y = lower_y + lower_height_val - round(lower_height_val * 0.16)
    # Measure title width for centering
    title_bbox = draw.textbbox((0, 0), args.title, font=title_font)
    title_w = title_bbox[2] - title_bbox[0]
    title_x = (width - title_w) // 2
    draw.text((title_x, title_y), args.title, font=title_font, fill=text_color)

    # Subtitle position: centered, below title
    subtitle_y = title_y + title_size + round(base * 0.008)
    subtitle_bbox = draw.textbbox((0, 0), args.subtitle, font=subtitle_font)
    subtitle_w = subtitle_bbox[2] - subtitle_bbox[0]
    subtitle_x = (width - subtitle_w) // 2
    draw.text((subtitle_x, subtitle_y), args.subtitle, font=subtitle_font, fill=text_color)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.output, format="PNG", optimize=True)
    print(f"PASS composed {args.output.resolve()} at {width}x{height} layout=upper-lower photo=1:1 panel=full-frame")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
