#!/usr/bin/env python3
"""Render the original shadow explainer with the skill's drawing renderer."""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from functools import partial
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))
import render_draw_on as draw

WIDTH, HEIGHT, FPS = 720, 1280, 30
PAPER = "#E8DFCF"
INK = "#302B27"
SLATE = "#3F6173"
RED = "#953F36"
GOLD = "#AE773F"
FADED = "#D4C5B3"
CUES = [
    ("intro", "同一根杆子，为什么早晚的影子更长？", ["同一根杆子", "为什么早晚的影子更长？"], 111),
    ("high", "太阳高时，光线比较陡，影子只伸出去一小段。", ["太阳高时，光线比较陡", "影子只伸出去一小段"], 142),
    ("low", "太阳低时，光线变斜，同一根杆子就能挡出更长的影子。", ["太阳低时，光线变斜", "同一根杆子就能挡出更长的影子"], 175),
    ("summary", "杆高不变。光线与地面的夹角越小，影子就越长。", ["杆高不变，光线与地面的夹角", "越小，影子就越长"], 134),
]


def voice_frames(source):
    info = json.loads(subprocess.check_output([
        draw.FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(source)
    ]))
    return math.ceil(float(info["format"]["duration"]) * FPS)


def layout_assets(root, lengths):
    ink = Image.new("L", (WIDTH, HEIGHT))
    brush = ImageDraw.Draw(ink)
    sunspots = [(215, 241), (145, 667)]
    for x, y in sunspots:
        brush.ellipse((x - 25, y - 25, x + 25, y + 25), outline=255, width=5)
        for i in range(8):
            t = i * math.tau / 8
            brush.line([(round(x + n * math.cos(t)), round(y + n * math.sin(t))) for n in (33, 47)], 255, width=5)
    ink.save(root / "ink.png")
    source = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    source.paste(GOLD, (0, 0, WIDTH, HEIGHT), ink)
    plan = {"completeFrame": sum(lengths[:3]), "baseColor": PAPER, "inkMaskFile": "ink.png",
            "regions": [], "annotations": [], "events": []}
    for i, (x, y) in enumerate(sunspots, 1):
        plan["regions"].append({"id": f"sun{i}", "shape": {"rect": [x-52, y-52, 104, 104]}})

    def region(name):
        return name, "reveal"

    def stroke(name, sun, points, color, width, meaning):
        plan["annotations"].append({"id": name, "kind": "path", "points": [list(point) for point in points], "color": color,
                                    "width": width, "subjectIds": [sun], "meaning": meaning})
        return name, "annotate"

    sequences = [
        [region("sun1"),
         stroke("ground1", "sun1", [(102, 475), (625, 475)], "#766759", 3, "水平的地面"),
         stroke("rod1", "sun1", [(340, 475), (340, 365)], INK, 13, "竖直的杆子")],
        [stroke("ray1", "sun1", [(251, 274), (448, 475)], GOLD, 5, "较陡的光线掠过杆顶"),
         stroke("shadow1", "sun1", [(340, 475), (448, 475)], SLATE, 14, "杆子挡住光线后形成的短影")],
        [region("sun2"),
         stroke("ground2", "sun2", [(102, 860), (625, 860)], "#766759", 3, "水平的地面"),
         stroke("rod2", "sun2", [(340, 860), (340, 750)], INK, 13, "保持同样的杆高"),
         stroke("ray2", "sun2", [(187, 685), (598, 860)], GOLD, 5, "较平的光线掠过杆顶"),
         stroke("shadow2", "sun2", [(340, 860), (598, 860)], SLATE, 14, "杆子挡住光线后形成的长影")],
    ]
    offset = 0
    targets = []
    for (cue, _, _, _), length, sequence in zip(CUES, lengths, sequences):
        prep = 4
        hold = 11
        usable = length - prep - hold
        for i, (name, kind) in enumerate(sequence):
            event = {"id": f"draw-{name}", "kind": kind, "targetIds": [name],
                     "semanticCueIds": [cue], "startFrame": offset + prep + i * usable // len(sequence),
                     "endFrame": offset + prep + (i + 1) * usable // len(sequence)}
            if kind == "reveal":
                event["revealMode"] = "ink"
            plan["events"].append(event)
            targets.append(name)
        plan["events"].append({"id": f"hold-{cue}", "kind": "hold", "targetIds": targets.copy(),
                               "semanticCueIds": [cue], "startFrame": offset + length - hold,
                               "endFrame": offset + length, "holdReason": "读图并比较影子"})
        offset += length
    plan["events"].append({"id": "compare", "kind": "hold", "targetIds": targets,
                           "semanticCueIds": ["summary"], "startFrame": offset, "endFrame": sum(lengths),
                           "holdReason": "比较同一杆高下的两种光线"})
    panel = {"id": "shadow-length", "presentation": "draw-on", "startFrame": 0, "endFrame": sum(lengths),
             "semanticCueIds": [cue[0] for cue in CUES], "drawPlan": plan,
             "drawOutputs": {"video": "drawing.mp4", "tipTrack": "drawing.tip.json"}}
    return np.asarray(source), panel


def compose(pixels, tip, cue_index, fonts, hand, finished, subtitle=True):
    canvas = Image.fromarray(pixels).convert("RGBA")
    painter = ImageDraw.Draw(canvas)
    small, regular, large, title = fonts
    text = partial(painter.text, fill=INK)
    painter.rounded_rectangle((63, 64, 71, 111), radius=4, fill=RED)
    text((89, 87), "影子为什么会变长？", font=title, anchor="lm")
    painter.line((63, 139, 657, 139), fill=FADED, width=2)

    painter.text((65, 171), "太阳高", font=regular, fill=RED)
    if "shadow1" in finished:
        painter.text((447, 516), "短影", font=small, fill=SLATE, anchor="ra")
    if cue_index >= 2:
        painter.line((63, 562, 657, 562), fill=FADED, width=2)
        painter.text((65, 578), "太阳低", font=regular, fill=RED)
    if "shadow2" in finished:
        painter.text((597, 906), "长影", font=small, fill=SLATE, anchor="ra")
    if cue_index >= 3:
        text((65, 996), "同样的杆高", font=small)
        painter.text((65, 1035), "光线越平，影子越长", font=large, fill=RED)

    if tip["visible"]:
        canvas.alpha_composite(hand, (round(tip["x"] - 20 * hand.width / 260),
                                      round(tip["y"] - 20 * hand.height / 260)))
    if subtitle:
        for line_index, line in enumerate(CUES[cue_index][2]):
            painter.text((360, 1134 + line_index * 42), line, font=regular, fill="#FFFFFF", anchor="mm",
                         stroke_width=2, stroke_fill="#302B27")
    return canvas.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, required=True, help="a locally available font covering simplified Chinese")
    parser.add_argument("--voice-dir", type=Path, help="optional intro/high/low/summary.aiff recordings")
    parser.add_argument("--output", type=Path, default=Path("out/shadow-demo"))
    options = parser.parse_args()
    options.output.mkdir(parents=True, exist_ok=True)
    fonts = [ImageFont.truetype(str(options.font), size) for size in (28, 37, 46, 54)]
    with Image.open(draw.CANONICAL_DRAWING_TOOL) as pen:
        hand = pen.resize((126, 126), Image.Resampling.LANCZOS)
    voices = [options.voice_dir / (cue[0] + ".aiff") for cue in CUES] if options.voice_dir else []
    lengths = [voice_frames(file) + 15 for file in voices] if voices else [cue[3] for cue in CUES]
    if min(lengths) < 75:
        raise ValueError("Each spoken cue needs enough time to present the geometry")
    with tempfile.TemporaryDirectory(prefix="shadow-demo-") as folder:
        root = Path(folder)
        source, panel = layout_assets(root, lengths)
        filters = []
        for i, length in enumerate(lengths if voices else []):
            filters.append(f"[{i+1}:a]aresample=48000,apad,atrim=duration={length/FPS:.6f}[v{i}]")
        if voices:
            filters.append("".join(f"[v{i}]" for i in range(len(voices))) + f"concat=n={len(voices)}:v=0:a=1[voice]")
        export = [draw.FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo",
                  "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-"]
        for voice in voices:
            export.extend(["-i", str(voice)])
        if voices:
            export.extend(["-filter_complex", ";".join(filters), "-map", "0:v", "-map", "[voice]",
                           "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2"])
        export.extend(["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-map_metadata", "-1",
                       "-map_chapters", "-1", "-metadata", "encoder=", "-metadata:s:v", "encoder=Video",
                       "-metadata:s:a", "encoder=Audio", "-movflags", "+faststart",
                       str(options.output / "shadow-demo.mp4")])
        tips = []
        shadow_end = {e["targetIds"][0]: e["endFrame"] for e in panel["drawPlan"]["events"]
                      if e["id"] in {"draw-shadow1", "draw-shadow2"}}
        cue_ends = np.cumsum(lengths)
        with subprocess.Popen(export, stdin=subprocess.PIPE) as process:
            for frame, (pixels, tip) in enumerate(draw.render_frames(source, panel, root)):
                cue_index = int(np.searchsorted(cue_ends, frame, side="right"))
                finished = {name for name, end in shadow_end.items() if frame >= end}
                if frame == sum(lengths) - 1:
                    compose(pixels, tip, cue_index, fonts, hand, finished, subtitle=False).save(
                        options.output / "shadow-demo.png", optimize=True)
                process.stdin.write(compose(pixels, tip, cue_index, fonts, hand, finished).tobytes())
                tips.append(tip)
            process.stdin.close()
            if process.wait():
                raise RuntimeError("FFmpeg could not encode the demo")
        draw.validate_tip_track(tips, panel, WIDTH, HEIGHT)
    print(f"Rendered {sum(lengths)} frames at {FPS} fps")


if __name__ == "__main__":
    main()
