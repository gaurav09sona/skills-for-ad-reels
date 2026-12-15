"""Precompose the whole visual timeline into one 1080x1920 60fps MP4.

Each cut is rendered independently (cached by a hash of everything that affects
its pixels) and then concatenated, so a single shot change does not re-encode
the rest. Remotion then only has to draw the header, captions and rail on top.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from cropgeom import FG_H, FG_W, ROOT, crop_window, load

FPS = 60
CANVAS_W, CANVAS_H = 1080, 1920
FG_Y = 656
BUILD = ROOT / "build" / "cuts"
BUILD.mkdir(parents=True, exist_ok=True)
OUT = ROOT / "public" / "channel" / "video" / "background_precomposed.mp4"
OUT.parent.mkdir(parents=True, exist_ok=True)

# Locked treatment. Any change here must invalidate every cached cut.
# v4 lifts the background out of near-black: at -0.42 brightness plus 38/52%
# dim the blurred layer read as a flat black frame with a video strip in it.
TREATMENT = "bg:270x480/boxblur18:2/eq-.28:1.06:1.22 fg:eq1.10:+.015:1.10 dim.30/.44 v5-fps-before-trim"


def cut_filter(cw, ch, cx, cy, frames):
    # Resample to 60 fps *before* trimming by frame index: one source here is
    # 59.94 fps, and trimming first would make the frame count come out short.
    src = (
        f"[0:v]fps={FPS},trim=start_frame=0:end_frame={frames},"
        f"setpts=PTS-STARTPTS,crop={cw}:{ch}:{cx}:{cy},split=2[c1][c2];"
    )
    bg = (
        f"[c1]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
        f"boxblur=18:2,eq=brightness=-0.28:contrast=1.06:saturation=1.22,"
        f"scale={CANVAS_W}:{CANVAS_H}:flags=bicubic,setsar=1,"
        f"drawbox=x=0:y=0:w={CANVAS_W}:h={FG_Y}:color=black@0.30:t=fill,"
        f"drawbox=x=0:y={FG_Y + FG_H}:w={CANVAS_W}:h={CANVAS_H - FG_Y - FG_H}:"
        f"color=black@0.44:t=fill[bg];"
    )
    fg = (
        f"[c2]scale={FG_W}:{FG_H}:flags=lanczos,"
        f"eq=contrast=1.10:brightness=0.015:saturation=1.10[fg];"
    )
    comp = f"[bg][fg]overlay=x=0:y={FG_Y}:format=auto,format=yuv420p[v]"
    return src + bg + fg + comp


def main() -> None:
    sources, cuts = load()
    parts = []
    total_frames = 0
    for cut in cuts:
        source = sources[cut["sourceId"]]
        cw, ch, cx, cy = crop_window(source, cut)
        frames = round(cut["toMs"] * FPS / 1000) - round(cut["fromMs"] * FPS / 1000)
        total_frames += frames
        key = json.dumps(
            [source["path"], cut["sourceStartMs"], cw, ch, cx, cy, frames, TREATMENT],
            sort_keys=True,
        )
        digest = hashlib.sha256(key.encode()).hexdigest()[:16]
        path = BUILD / f"{cut['id']}_{digest}.mp4"
        parts.append(path)
        if path.exists():
            print(f"{cut['id']:8s} cached  {frames:4d}f")
            continue
        # -ss before -i seeks fast; -ss again after would re-decode, so the
        # accurate seek flag keeps the frame exact without the slow path.
        cmd = [
            "ffmpeg", "-v", "error", "-stats", "-accurate_seek",
            "-ss", f"{cut['sourceStartMs']/1000:.4f}", "-i", str(ROOT / source["path"]),
            "-filter_complex", cut_filter(cw, ch, cx, cy, frames),
            "-map", "[v]", "-frames:v", str(frames),
            "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            "-pix_fmt", "yuv420p", "-color_primaries", "bt709",
            "-color_trc", "bt709", "-colorspace", "bt709",
            "-r", str(FPS), "-an", "-y", str(path),
        ]
        print(f"{cut['id']:8s} build   {frames:4d}f  {cut['sourceId']}", flush=True)
        subprocess.run(cmd, check=True)

    concat_file = BUILD / "concat.txt"
    concat_file.write_text(
        "".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8"
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-stats", "-f", "concat", "-safe", "0",
         "-i", str(concat_file), "-c", "copy", "-y", str(OUT)],
        check=True,
    )
    print(f"\n{OUT}  expected {total_frames} frames ({total_frames/FPS:.3f}s)")


if __name__ == "__main__":
    sys.exit(main())
