"""Extract neighboring frames around selected cut or contact cues from a CFR preview."""
from __future__ import annotations

import argparse
from fractions import Fraction
from io import BytesIO
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageDraw


def run(command):
    result = subprocess.run(command, capture_output=True)
    if result.returncode:
        raise ValueError(result.stderr.decode(errors="replace").strip())
    return result.stdout


def parse_cue(text):
    try:
        label, frame = text.rsplit(":", 1)
        frame = int(frame)
        if label.strip() and frame >= 0:
            return label.strip(), frame
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected a label and zero-based frame, e.g. door-click:82")


def frame_image(ffmpeg, video, fps, frame, size):
    # Seek just before the presentation time to account for decimal rounding.
    timestamp = max(0, (frame - .01) / float(fps))
    pixels = run([ffmpeg, "-v", "error", "-ss", f"{timestamp:.9f}", "-i", str(video),
                  "-an", "-frames:v", "1", "-vf", f"scale={size[0]}:{size[1]}",
                  "-c:v", "png", "-f", "image2pipe", "pipe:1"])
    if not pixels:
        raise ValueError(f"no frame at {frame}")
    with Image.open(BytesIO(pixels)) as decoded:
        return decoded.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cue", action="append", type=parse_cue, required=True)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()
    if not args.video.is_file() or args.output.exists():
        parser.error("use an existing preview and a new output image path")
    if args.output.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        parser.error("output must be a PNG or JPEG")
    try:
        video = json.loads(run([args.ffprobe, "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,nb_frames",
            "-of", "json", str(args.video)]))["streams"][0]
        fps = Fraction(video["avg_frame_rate"])
        frames = int(video["nb_frames"])
        if fps <= 0 or fps != Fraction(video["r_frame_rate"]) or frames < 1:
            raise ValueError("use a known constant-frame-rate preview with a stored frame count")
        if any(frame >= frames for _,frame in args.cue):
            raise ValueError(f"cues must be in the range 0–{frames-1}")
        ratio = int(video["width"]) / int(video["height"])
        dims = (min(176,round(260*ratio)),min(260,round(176/ratio)))
        image = Image.new("RGB",(5*dims[0], len(args.cue)*(dims[1]+32)),"#e8edf3")
        draw = ImageDraw.Draw(image)
        rendered = {}
        for row,(label,center) in enumerate(args.cue):
            y = row*(dims[1]+32)
            for col,offset in enumerate((-4,-1,0,1,4)):
                f=center+offset
                x=col*dims[0]
                draw.text((x+5,y+3),f"{label} ({offset:+d})",fill="#293b52")
                if not 0 <= f < frames:
                    continue
                if f not in rendered:
                    rendered[f]=frame_image(args.ffmpeg,args.video,fps,f,dims)
                image.paste(rendered[f],(x,y+31))
                draw.text((x+5,y+16),f"F{f:04d} | {float(f/fps):.3f}s",fill="#293b52")
    except (OSError,ValueError,KeyError,IndexError,ZeroDivisionError) as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    image.save(args.output)
    print(f"Wrote {len(args.cue)} cue rows at {fps} fps to {args.output}")


if __name__ == "__main__":
    main()
