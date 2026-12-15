from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from common import json_load, which
from timeline_compiler import assert_compiled_timeline

SAFE_COLOR_RE = re.compile(r"^(?:#[0-9a-fA-F]{6}|0x[0-9a-fA-F]{6}|[a-zA-Z]+)$")


def run_ffmpeg(args: list[str], *, quiet: bool = False) -> None:
    exe = which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH")
    cmd = [exe, "-hide_banner", "-nostdin", "-y", *args]
    if quiet:
        cmd[1:1] = ["-loglevel", "error"]
    cp = subprocess.run(cmd)
    if cp.returncode != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {cp.returncode}")


def _source_crop_filter(clip: dict[str, Any]) -> str | None:
    crop = clip.get("source_crop")
    if not isinstance(crop, dict):
        return None
    try:
        values = {key: int(crop[key]) for key in ("w", "h", "x", "y")}
    except (KeyError, TypeError, ValueError):
        raise ValueError("source_crop must contain integer w, h, x, and y values") from None
    if values["w"] <= 0 or values["h"] <= 0 or values["x"] < 0 or values["y"] < 0:
        raise ValueError("source_crop contains invalid geometry")
    source_width = int(clip.get("source_width") or 0)
    source_height = int(clip.get("source_height") or 0)
    if source_width and values["x"] + values["w"] > source_width + 4:
        raise ValueError("source_crop exceeds source width")
    if source_height and values["y"] + values["h"] > source_height + 4:
        raise ValueError("source_crop exceeds source height")
    return f"crop={values['w']}:{values['h']}:{values['x']}:{values['y']}"


def _content_aspect(job: dict[str, Any]) -> float:
    value = str(job.get("content_aspect_ratio") or "16:9")
    try:
        a, b = [float(x) for x in value.split(":", 1)]
    except (TypeError, ValueError):
        raise ValueError("Invalid content_aspect_ratio") from None
    if b <= 0 or a <= b:
        raise ValueError("centered widescreen content aspect must be wider than 1:1")
    return a / b


def _panel_height(width: int, height: int, aspect: float) -> int:
    # Multiples of four keep the panel and its centered offset friendly to
    # 4:2:0 encoders while staying within a pixel or two of the requested ratio.
    panel = max(4, int(round((width / aspect) / 4.0)) * 4)
    if panel >= height:
        raise ValueError("centered widescreen panel does not fit inside the output canvas")
    return panel


def _safe_ffmpeg_color(value: str) -> str:
    color = value.strip()
    if not SAFE_COLOR_RE.fullmatch(color):
        raise ValueError("Unsafe or unsupported background color")
    return "0x" + color[1:] if color.startswith("#") else color


def build_video_filter(
    clip: dict[str, Any], job: dict[str, Any], width: int, height: int, fps: int, speed: float
) -> tuple[str, bool]:
    """Return the FFmpeg filter string and whether it is a complex graph."""
    presentation_mode = str(job.get("presentation_mode") or "fullscreen")
    prefilters: list[str] = []
    if presentation_mode == "centered_widescreen":
        crop_filter = _source_crop_filter(clip)
        if crop_filter:
            prefilters.append(crop_filter)
    prefilters.append(f"setpts=(PTS-STARTPTS)/{speed:.9f}")

    if presentation_mode != "centered_widescreen":
        filters = prefilters + [
            f"scale={width}:{height}:force_original_aspect_ratio=increase",
            f"crop={width}:{height}",
            "setsar=1",
            f"fps={fps}",
            "format=yuv420p",
        ]
        return ",".join(filters), False

    if height <= width:
        raise ValueError("centered_widescreen requires a portrait output canvas")
    panel_height = _panel_height(width, height, _content_aspect(job))
    background_style = str(job.get("background_style") or "")
    if background_style not in {"black", "blur", "solid"}:
        raise ValueError("centered_widescreen requires background_style black, blur, or solid")

    foreground = [
        f"scale={width}:{panel_height}:force_original_aspect_ratio=increase",
        f"crop={width}:{panel_height}",
    ]
    if background_style != "blur":
        color = "black" if background_style == "black" else _safe_ffmpeg_color(str(job.get("background_color") or ""))
        filters = prefilters + foreground + [
            f"pad={width}:{height}:0:(oh-ih)/2:color={color}",
            "setsar=1",
            f"fps={fps}",
            "format=yuv420p",
        ]
        return ",".join(filters), False

    blur = min(max(int(job.get("background_blur_strength", 24)), 1), 80)
    prefix = ",".join(prefilters)
    graph = (
        f"[0:v]{prefix},split=2[bgsrc][fgsrc];"
        f"[bgsrc]scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},boxblur={blur}:1[bg];"
        f"[fgsrc]{','.join(foreground)}[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,fps={fps},format=yuv420p[outv]"
    )
    return graph, True


def make_segment(
    clip: dict[str, Any], out_path: Path, width: int, height: int, fps: int, codec: str, job: dict[str, Any]
) -> None:
    source = Path(clip["path"])
    if not source.is_file():
        raise FileNotFoundError(source)
    start = max(0.0, float(clip.get("source_start", 0.0)))
    target = float(clip["target_duration"])
    speed = float(clip.get("speed", 1.0))
    if target <= 0 or speed <= 0:
        raise ValueError("Invalid target duration or speed")

    filter_value, is_complex = build_video_filter(clip, job, width, height, fps, speed)
    args = []
    if start > 0:
        args += ["-ss", f"{start:.6f}"]
    args += ["-i", str(source), "-an"]
    if is_complex:
        args += ["-filter_complex", filter_value, "-map", "[outv]"]
    else:
        args += ["-vf", filter_value]
    args += ["-t", f"{target:.6f}"]
    if codec == "libx264":
        args += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
    else:
        args += ["-c:v", codec]
    args += ["-pix_fmt", "yuv420p", str(out_path)]
    run_ffmpeg(args, quiet=True)


def concat_segments(segment_paths: list[Path], out_path: Path) -> None:
    if not segment_paths:
        raise RuntimeError("No segments to concatenate")
    list_path = out_path.parent / "concat.txt"
    # Segment files are deliberately created in the same temp directory, so no user-path quoting enters concat syntax.
    list_path.write_text("".join(f"file '{p.name}'\n" for p in segment_paths), encoding="utf-8", newline="\n")
    run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(list_path), "-c", "copy", str(out_path)], quiet=True)


def mux_music(video_path: Path, music_path: Path, target_duration: float, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg([
        "-i", str(video_path),
        "-i", str(music_path),
        "-map", "0:v:0",
        "-map", "1:a:0?",
        "-t", f"{target_duration:.6f}",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        str(output_path),
    ], quiet=True)


def render_variant(payload: dict[str, Any], variant: dict[str, Any], codec: str = "libx264", keep_temp: bool = False) -> Path:
    render_config = payload["render"]
    width, height = [int(x) for x in render_config["resolution"]]
    fps = int(render_config["fps"])
    music = Path(payload["music"])
    if not music.is_file():
        raise FileNotFoundError(music)
    output = Path(variant["output_path"])
    output.parent.mkdir(parents=True, exist_ok=True)

    if keep_temp:
        temp_dir = output.parent / f".{output.stem}_segments"
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
        temp_dir.mkdir(parents=True)
        temp_ctx = None
    else:
        temp_ctx = tempfile.TemporaryDirectory(prefix="mvc_")
        temp_dir = Path(temp_ctx.name)

    try:
        segments: list[Path] = []
        for i, clip in enumerate(variant["clips"]):
            seg = temp_dir / f"seg_{i:05d}.mp4"
            make_segment(clip, seg, width, height, fps, codec, render_config)
            segments.append(seg)
        visual = temp_dir / "visual.mp4"
        concat_segments(segments, visual)
        mux_music(visual, music, float(variant["target_duration"]), output)
        return output
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


def render(
    compiled_path: str | Path,
    variant_index: int | None = None,
    codec: str = "libx264",
    keep_temp: bool = False,
    allow_repeat_clips: bool = False,
    whole_clip_only: bool = False,
) -> list[Path]:
    payload = json_load(compiled_path)
    assert_compiled_timeline(
        payload,
        allow_repeat_clips=allow_repeat_clips,
        whole_clip_only=whole_clip_only,
    )
    variants = payload.get("variants", [])
    if variant_index is not None:
        variants = [v for v in variants if int(v["variant_index"]) == int(variant_index)]
        if not variants:
            raise ValueError(f"Variant {variant_index} not found")
    outputs = []
    for v in variants:
        outputs.append(render_variant(payload, v, codec=codec, keep_temp=keep_temp))
    return outputs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--compiled", required=True, help="mbvc.compiled_timeline JSON created by mvc.py compile")
    ap.add_argument("--variant", type=int, default=None)
    ap.add_argument("--video-codec", default="libx264")
    ap.add_argument("--keep-temp", action="store_true")
    ap.add_argument("--allow-repeat-clips", action="store_true", help="Required again when rendering a compiled timeline that contains user-approved repeats")
    ap.add_argument("--whole-clip-only", action="store_true", help="Require the compiled timeline to preserve whole clips only")
    args = ap.parse_args()
    outputs = render(
        args.compiled,
        args.variant,
        args.video_codec,
        args.keep_temp,
        args.allow_repeat_clips,
        args.whole_clip_only,
    )
    print(json.dumps([str(x) for x in outputs], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
