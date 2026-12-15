#!/usr/bin/env python3
"""Burn `bold` or `paper` style captions onto a local video with Pillow.

Reads an .srt (timings from Whisper), draws each caption as a full-frame RGBA
overlay, and asks ffmpeg to overlay each one only between its own timestamps.
`bold` = white ALL-CAPS with a thick black stroke, bottom safe zone. `paper` =
a torn cream paper label with handwritten ink text. Text auto-fits; fonts fall
back to a system face with a warning.
"""

from __future__ import annotations

import argparse
import os
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def ts_to_sec(ts: str) -> float:
    h, m, rest = ts.strip().split(":")
    s = float(rest.replace(",", "."))
    return int(h) * 3600 + int(m) * 60 + s


def parse_srt(path: Path) -> list[dict]:
    caps: list[dict] = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8")):
        lines = [ln for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2 or "-->" not in lines[1]:
            continue
        start_s, end_s = lines[1].split("-->")
        caps.append(
            {
                "start": ts_to_sec(start_s),
                "end": ts_to_sec(end_s),
                "text": " ".join(lines[2:]).strip(),
            }
        )
    return caps


def hold_and_tail(caps: list[dict], bridge: float, tail: float) -> list[dict]:
    """Keep a caption alive over micro-gaps and let it die across real pauses."""
    out: list[dict] = []
    for cap in caps:
        if out and cap["start"] - out[-1]["end"] <= bridge:
            out[-1]["end"] = max(out[-1]["end"], cap["start"] - 0.001)
        out.append(dict(cap))
    for i, cap in enumerate(out):
        nxt_start = out[i + 1]["start"] if i + 1 < len(out) else None
        if nxt_start is not None and nxt_start - cap["end"] < tail:
            cap["end"] = max(cap["start"], nxt_start - 0.001)
        else:
            cap["end"] += tail
    return out


def system_fonts() -> list[str]:
    return [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/ubuntu/Ubuntu-B.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Supplemental/Marker Felt.ttc",
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "C:\\Windows\\Fonts\\comicbd.ttf",
    ]


def pick_font(style: str, size: int, explicit: str | None):
    from PIL import ImageFont

    candidates = system_fonts()
    if explicit:
        candidates.insert(0, explicit)
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    try:
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def draw_overlay(text: str, w: int, h: int, style: str, stroke: int,
                 font_path: str | None, bottom_frac: float) -> "Image.Image":
    from PIL import Image, ImageDraw

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    display = text.upper() if style == "bold" else text

    def text_w(font) -> int:
        try:
            return int(draw.textlength(display, font=font))
        except AttributeError:
            return font.getsize(display)[0]

    max_w = int(w * (0.86 if style == "bold" else 0.78))
    size = 76
    font = pick_font(style, size, font_path)
    while size > 20 and text_w(font) > max_w:
        size -= 4
        font = pick_font(style, size, font_path)

    if text_w(font) > max_w:
        words = display.split()
        mid = len(words) // 2
        line1, line2 = " ".join(words[:mid]), " ".join(words[mid:])
        lines = [line1, line2]
    else:
        lines = [display]

    asc, desc = font.getmetrics()
    line_h = asc + desc + int(desc * 0.6)
    total_h = line_h * len(lines)

    if style == "paper":
        pad_x, pad_y = int(total_h * 0.5), int(total_h * 0.3)
        label_w = max(text_w(font) for t in lines) + pad_x * 2 + 8
        label_h = total_h + pad_y * 2 + 8
        x0 = (w - label_w) // 2
        y1 = int(h * (1.0 - bottom_frac)) + int(bottom_frac * h * 0.5)
        y0 = y1 - label_h
        label = Image.new("RGBA", (label_w, label_h), (0, 0, 0, 0))
        ld = ImageDraw.Draw(label)
        rng = random.Random(text.__hash__() & 0xFFFF)
        for _ in range(label_w * label_h // 6):
            xx, yy = rng.randrange(label_w), rng.randrange(label_h)
            edge = min(xx, label_w - 1 - xx, yy, label_h - 1 - yy)
            if edge < 6 and rng.random() < 0.45:
                ld.point((xx, yy), fill=(0, 0, 0, 0))
        ld.rounded_rectangle([6, 6, label_w - 7, label_h - 7], radius=12,
                             fill=(252, 247, 232, 244))
        for _ in range(label_w * label_h // 40):
            ld.point((rng.randrange(label_w), rng.randrange(label_h)),
                     fill=(rng.randint(235, 250),) * 3 + (70,))
        draw.alpha_composite((x0, y0), label)
        for i, t in enumerate(lines):
            lw = text_w(font)
            draw.text((x0 + (label_w - lw) // 2,
                       y0 + pad_y + i * line_h + int(asc * 0.15)),
                      t, font=font, fill=(40, 32, 22, 255))
    else:  # bold
        y = int(h * (1.0 - bottom_frac)) - total_h + int(line_h * 0.1)
        for i, t in enumerate(lines):
            lw = text_w(font)
            draw.text(((w - lw) // 2, y + i * line_h), t, font=font,
                      fill=(255, 255, 255, 255), stroke_width=stroke,
                      stroke_fill=(0, 0, 0, 255))
    return overlay


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--in", dest="src", required=True)
    ap.add_argument("--srt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--style", choices=["bold", "paper"], default="bold")
    ap.add_argument("--font", default=None)
    ap.add_argument("--stroke", type=int, default=6)
    ap.add_argument("--bridge", type=float, default=0.5)
    ap.add_argument("--tail", type=float, default=0.4)
    ap.add_argument("--bottom-frac", type=float, default=0.16)
    args = ap.parse_args()

    try:
        from PIL import Image  # noqa: F401
    except ImportError:
        print("ERROR: pillow is required for bold/paper captions. Install it "
              "in the project venv and retry.", file=sys.stderr)
        return 2

    caps = hold_and_tail(parse_srt(Path(args.srt)), args.bridge, args.tail)
    if not caps:
        print("ERROR: empty srt", file=sys.stderr)
        return 1

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height", "-of", "csv=p=0", args.src],
        capture_output=True, text=True, check=True,
    )
    w_s, h_s = probe.stdout.strip().split(",")
    W, H = int(w_s), int(h_s)

    workdir = Path(tempfile.mkdtemp(prefix="caps-"))
    pngs: list[Path] = []
    for i, cap in enumerate(caps, 1):
        png = workdir / f"ov{i:03d}.png"
        draw_overlay(cap["text"], W, H, args.style, args.stroke, args.font,
                     args.bottom_frac).save(png)
        pngs.append(png)

    inputs = ["ffmpeg", "-y", "-i", args.src]
    for p in pngs:
        inputs += ["-i", str(p)]
    chain, prev = "", "[0:v]"
    for i, (cap, png) in enumerate(zip(caps, pngs), 1):
        out_label = f"[v{i}]"
        chain += (f"{prev}[{i}:v]overlay=0:0:enable='between(t,{cap['start']:.3f},"
                  f"{cap['end']:.3f})'{out_label};")
        prev = out_label
    chain = chain.rstrip(";")
    inputs += ["-filter_complex", chain, "-map", prev]
    inputs += ["-c:v", "libx264", "-crf", "20", "-preset", "medium",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]
    inputs += ["-map", "0:a?"]
    inputs += [args.out]

    result = subprocess.run(inputs, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stderr[-1200:], file=sys.stderr)
        return 1
    print(f"wrote {args.out} ({args.style}, {len(caps)} captions)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
