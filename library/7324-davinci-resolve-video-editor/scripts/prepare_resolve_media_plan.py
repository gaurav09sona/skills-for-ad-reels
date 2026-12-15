#!/usr/bin/env python3
"""Prepare Resolve-safe media segments, overlays, audio stems, and a manifest from a JSON edit plan."""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any


IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tif", ".tiff", ".bmp"}


def slug(value: str) -> str:
    text = re.sub(r"[^A-Za-z0-9._-]+", "_", value.strip())
    text = re.sub(r"_+", "_", text).strip("._")
    return text or "asset"


def seconds(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    return float(value)


def frames(duration: float, fps: float) -> int:
    return max(1, int(round(duration * fps)))


def frame_at(time_seconds: float, fps: float) -> int:
    return max(0, int(round(time_seconds * fps)))


def run_ffmpeg(args: list[str]) -> None:
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args]
    subprocess.run(command, check=True)


def require_file(path: Path) -> Path:
    resolved = path.expanduser().resolve()
    if not resolved.exists():
        raise FileNotFoundError(str(resolved))
    return resolved


def make_video_segment(item: dict[str, Any], out_dir: Path, width: int, height: int, fps: float, crf: int, preset: str) -> dict[str, Any]:
    source = require_file(Path(item["input"]))
    start = seconds(item.get("start"), 0.0)
    duration = seconds(item["duration"])
    speed = seconds(item.get("speed"), 1.0)
    if speed <= 0:
        raise ValueError(f"speed must be greater than zero for {source}")
    source_duration = seconds(item.get("source_duration"), duration * speed)
    frame_count = frames(duration, fps)
    name = slug(item.get("name") or source.stem)
    output = out_dir / "video_segments" / f"{name}.mp4"
    output.parent.mkdir(parents=True, exist_ok=True)

    extra_filter = str(item.get("video_filter", "")).strip().strip(",")
    if extra_filter:
        extra_filter += ","
    vf = (
        f"setpts=PTS/{speed:.8f},"
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},setsar=1,{extra_filter}fps={fps},"
        f"tpad=stop_mode=clone:stop_duration=1,"
        f"trim=end_frame={frame_count},setpts=PTS-STARTPTS,format=yuv420p"
    )

    args: list[str] = []
    if start > 0:
        args += ["-ss", f"{start:.6f}"]
    args += [
        "-t",
        f"{source_duration:.6f}",
        "-i",
        str(source),
        "-vf",
        vf,
        "-an",
        "-c:v",
        "libx264",
        "-preset",
        preset,
        "-crf",
        str(crf),
        "-r",
        str(fps),
        "-movflags",
        "+faststart",
        str(output),
    ]
    run_ffmpeg(args)

    record_seconds = seconds(item.get("timeline_start", item.get("record_start", item.get("start_on_timeline", 0.0))))

    return {
        "kind": "video",
        "name": name,
        "path": str(output.resolve()),
        "record_frame": frame_at(record_seconds, fps),
        "duration_frames": frame_count,
        "track": int(item.get("track", 1)),
        "role": item.get("role", ""),
        "source_start": start,
        "source_duration": source_duration,
        "speed": speed,
    }


def make_overlay(item: dict[str, Any], out_dir: Path, width: int, height: int, fps: float) -> dict[str, Any]:
    source = require_file(Path(item["input"]))
    duration = seconds(item["duration"])
    frame_count = frames(duration, fps)
    fade = min(0.22, max(0.08, duration / 8.0))
    fade_out = max(0.0, duration - fade)
    name = slug(item.get("name") or source.stem)
    output = out_dir / "overlays" / f"{name}.mov"
    output.parent.mkdir(parents=True, exist_ok=True)

    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=0x00000000,"
        "format=rgba,"
        f"fade=t=in:st=0:d={fade:.6f}:alpha=1,"
        f"fade=t=out:st={fade_out:.6f}:d={fade:.6f}:alpha=1,"
        f"tpad=stop_mode=clone:stop_duration=1,"
        f"trim=end_frame={frame_count},setpts=PTS-STARTPTS"
    )

    args: list[str] = []
    if source.suffix.lower() in IMAGE_EXTS:
        args += ["-loop", "1", "-framerate", str(fps), "-t", f"{duration:.6f}"]
    else:
        start = seconds(item.get("start"), 0.0)
        if start > 0:
            args += ["-ss", f"{start:.6f}"]
        args += ["-t", f"{duration:.6f}"]
    args += [
        "-i",
        str(source),
        "-vf",
        vf,
        "-an",
        "-c:v",
        "qtrle",
        "-pix_fmt",
        "argb",
        str(output),
    ]
    run_ffmpeg(args)

    record_seconds = seconds(item.get("timeline_start", item.get("record_start", 0.0)))

    return {
        "kind": "overlay",
        "name": name,
        "path": str(output.resolve()),
        "record_frame": frame_at(record_seconds, fps),
        "duration_frames": frame_count,
        "track": int(item.get("track", 2)),
        "role": item.get("label", item.get("role", "")),
    }


def make_audio(item: dict[str, Any], out_dir: Path, fps: float) -> dict[str, Any]:
    source = require_file(Path(item["input"]))
    name = slug(item.get("name") or source.stem)
    output = out_dir / "audio" / f"{name}.wav"
    output.parent.mkdir(parents=True, exist_ok=True)

    duration = item.get("duration")
    args: list[str] = []
    start = seconds(item.get("source_start", 0.0), 0.0)
    if start > 0:
        args += ["-ss", f"{start:.6f}"]
    args += ["-i", str(source)]
    if duration is not None:
        args += ["-t", f"{seconds(duration):.6f}"]
    args += ["-ac", str(int(item.get("channels", 2))), "-ar", "48000", "-c:a", "pcm_s16le", str(output)]
    run_ffmpeg(args)

    duration_seconds = seconds(duration, seconds(item.get("timeline_duration", 0.0), 0.0))
    record_seconds = seconds(item.get("timeline_start", item.get("record_start", 0.0)))
    return {
        "kind": "audio",
        "name": name,
        "path": str(output.resolve()),
        "record_frame": frame_at(record_seconds, fps),
        "duration_frames": frames(duration_seconds, fps) if duration_seconds > 0 else None,
        "track": int(item.get("track", 1)),
        "enabled": bool(item.get("enabled", True)),
        "role": item.get("label", item.get("role", "")),
    }


def cumulative_starts(items: list[dict[str, Any]]) -> None:
    cursor = 0.0
    for item in items:
        if not any(key in item for key in ("timeline_start", "record_start", "start_on_timeline")):
            item["timeline_start"] = cursor
        cursor = seconds(item.get("timeline_start"), cursor) + seconds(item["duration"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="JSON edit plan.")
    parser.add_argument("--output-dir", type=Path, required=True, help="Directory for prepared media and manifest.")
    parser.add_argument("--crf", type=int, default=18)
    parser.add_argument("--preset", default="medium")
    args = parser.parse_args()

    plan = json.loads(args.plan.read_text(encoding="utf-8"))
    out_dir = args.output_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    fps = float(plan.get("fps", 24))
    width = int(plan.get("width", 1080))
    height = int(plan.get("height", 1920))
    segments = list(plan.get("segments", []))
    overlays = list(plan.get("overlays", []))
    audio = list(plan.get("audio", []))
    cumulative_starts(segments)

    manifest: dict[str, Any] = {
        "project": plan.get("project", "Resolve Project"),
        "timeline": plan.get("timeline", "Resolve Master"),
        "width": width,
        "height": height,
        "fps": fps,
        "video": [],
        "overlays": [],
        "audio": [],
        "markers": plan.get("markers", []),
    }

    for item in segments:
        manifest["video"].append(make_video_segment(item, out_dir, width, height, fps, args.crf, args.preset))
    for item in overlays:
        manifest["overlays"].append(make_overlay(item, out_dir, width, height, fps))
    for item in audio:
        manifest["audio"].append(make_audio(item, out_dir, fps))

    total_frames = 0
    for group in ("video", "overlays", "audio"):
        for item in manifest[group]:
            duration = item.get("duration_frames")
            if duration:
                total_frames = max(total_frames, int(item["record_frame"]) + int(duration))
    manifest["duration_frames"] = total_frames
    manifest["duration_seconds"] = total_frames / fps if fps else 0

    manifest_path = out_dir / "resolve_media_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Wrote manifest: {manifest_path}")
    print(f"Prepared video={len(manifest['video'])} overlays={len(manifest['overlays'])} audio={len(manifest['audio'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
