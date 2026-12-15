#!/usr/bin/env python3
"""Render a verified high-resolution delivery with native-to-snapshot fallback."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image


ATTR_RE = re.compile(r'data-(duration|width|height|fps)=["\']([^"\']+)["\']')
REF_RE = re.compile(r'(?:src=["\']([^"\']+)["\']|url\(["\']?([^"\')]+))')
FRAME_RE = re.compile(r"^frame-(\d+)-")


def run(command: list[str], *, cwd: Path, log: Path | None = None) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    if log is not None:
        log.parent.mkdir(parents=True, exist_ok=True)
        log.write_text(
            "COMMAND\n" + " ".join(command) + "\n\nSTDOUT\n" + result.stdout + "\nSTDERR\n" + result.stderr,
            encoding="utf-8",
        )
    return result


def composition_metadata(index: Path) -> dict[str, float]:
    text = index.read_text(encoding="utf-8")
    values: dict[str, float] = {}
    for key, value in ATTR_RE.findall(text):
        values.setdefault(key, float(value))
    missing = [key for key in ("duration", "width", "height") if key not in values]
    if missing:
        raise ValueError(f"index.html is missing data attributes: {', '.join(missing)}")
    return values


def pinned_version(project: Path) -> str:
    package = project / "package.json"
    if package.exists():
        match = re.search(r"hyperframes@([0-9]+(?:\.[0-9]+){1,2})", package.read_text(encoding="utf-8"))
        if match:
            return match.group(1)
    return "latest"


def frame_files(directory: Path) -> list[Path]:
    found: list[tuple[int, Path]] = []
    for path in directory.glob("frame-*.png"):
        match = FRAME_RE.match(path.name)
        if match:
            found.append((int(match.group(1)), path))
    return [path for _, path in sorted(found)]


def fingerprint(project: Path, index: Path) -> tuple[str, list[str]]:
    text = index.read_text(encoding="utf-8")
    files = {index.resolve()}
    for left, right in REF_RE.findall(text):
        value = left or right
        if value.startswith(("http://", "https://", "data:")):
            continue
        candidate = (index.parent / value).resolve()
        if candidate.exists() and candidate.is_file():
            files.add(candidate)
    digest = hashlib.sha256()
    names: list[str] = []
    for path in sorted(files, key=lambda item: str(item).lower()):
        try:
            name = str(path.relative_to(project.resolve())).replace("\\", "/")
        except ValueError:
            name = str(path)
        names.append(name)
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest(), names


def batches(total: int, size: int) -> list[list[int]]:
    return [list(range(start, min(start + size, total))) for start in range(0, total, size)]


def resolution_preset(width: int, height: int) -> str | None:
    return {
        (1080, 1920): "portrait",
        (2160, 3840): "portrait-4k",
        (1920, 1080): "landscape",
        (3840, 2160): "landscape-4k",
        (1080, 1080): "square",
        (2160, 2160): "square-4k",
    }.get((width, height))


def encode_video_source(source: Path, output: Path, internal_fps: float, output_fps: float, crf: int) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise RuntimeError("ffmpeg is not available on PATH")
    output.parent.mkdir(parents=True, exist_ok=True)
    weights = "1 1"
    command = [
        ffmpeg,
        "-y",
        "-i",
        str(source),
        "-vf",
        f"tmix=frames=2:weights='{weights}',fps={output_fps},format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "slow",
        "-crf",
        str(crf),
        "-movflags",
        "+faststart",
        str(output),
    ]
    subprocess.run(command, check=True, capture_output=True, text=True)


def probe(path: Path) -> dict[str, Any]:
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if ffmpeg is None or ffprobe is None:
        raise RuntimeError("ffmpeg and ffprobe must be available on PATH")
    subprocess.run([ffmpeg, "-v", "error", "-i", str(path), "-f", "null", "-"], check=True)
    result = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,width,height,r_frame_rate,nb_frames",
            "-show_entries",
            "format=duration,size",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="ink-delivery-", ignore_cleanup_errors=True) as temp:
        root = Path(temp)
        index = root / "index.html"
        asset = root / "plate.png"
        asset.write_bytes(b"plate")
        index.write_text(
            '<div data-composition-id="test" data-duration="2.5" data-width="540" data-height="960" data-fps="48"><img src="plate.png"></div>',
            encoding="utf-8",
        )
        meta = composition_metadata(index)
        digest, names = fingerprint(root, index)
        if meta != {"duration": 2.5, "width": 540.0, "height": 960.0, "fps": 48.0}:
            raise RuntimeError("metadata self-test failed")
        if len(digest) != 64 or names != ["index.html", "plate.png"]:
            raise RuntimeError("fingerprint self-test failed")
        if [len(group) for group in batches(120, 50)] != [50, 50, 20]:
            raise RuntimeError("batch self-test failed")
    print("OK: render_deterministic_delivery self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", nargs="?", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--composition", default="index.html")
    parser.add_argument("--duration", type=float)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--internal-fps", type=float)
    parser.add_argument("--output-fps", type=float, default=24.0)
    parser.add_argument("--scale", type=int, default=2)
    parser.add_argument("--batch-size", type=int, default=60)
    parser.add_argument("--hyperframes-version")
    parser.add_argument("--work-dir", type=Path)
    parser.add_argument("--crf", type=int, default=16)
    parser.add_argument("--snapshot-only", action="store_true")
    parser.add_argument("--keep-work", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.project is None or args.output is None:
        parser.error("project and --output are required unless --self-test is used")
    if args.scale < 1 or args.batch_size < 1 or args.output_fps <= 0:
        parser.error("scale, batch-size, and output-fps must be positive")

    project = args.project.resolve()
    index = (project / args.composition).resolve()
    meta = composition_metadata(index)
    duration = args.duration or meta["duration"]
    width = args.width or int(meta["width"])
    height = args.height or int(meta["height"])
    internal_fps = args.internal_fps or meta.get("fps", 48.0)
    frame_value = duration * internal_fps
    expected_frames = round(frame_value)
    if not math.isclose(frame_value, expected_frames, abs_tol=1e-6):
        parser.error("duration × internal-fps must be an integer frame count")
    target_width, target_height = width * args.scale, height * args.scale
    version = args.hyperframes_version or pinned_version(project)
    output = args.output.resolve()
    work = (args.work_dir or project / "tmp" / f"deterministic-delivery-{output.stem}").resolve()
    composition_hash, source_files = fingerprint(project, index)
    plan = {
        "project": str(project),
        "composition": str(index),
        "composition_sha256": composition_hash,
        "source_files": source_files,
        "duration": duration,
        "internal_fps": internal_fps,
        "output_fps": args.output_fps,
        "source_frames": expected_frames,
        "source_size": [width, height],
        "target_size": [target_width, target_height],
        "scale": args.scale,
        "hyperframes_version": version,
        "batch_count": len(batches(expected_frames, args.batch_size)),
        "output": str(output),
    }
    if args.dry_run:
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    if output.exists() and not args.overwrite:
        parser.error(f"refusing to overwrite existing output: {output}")

    npx = shutil.which("npx.cmd") or shutil.which("npx")
    if npx is None:
        parser.error("npx is not available on PATH")
    route = "snapshot-fallback"
    native_failure: str | None = None
    preset = resolution_preset(target_width, target_height)
    if not args.snapshot_only and preset is not None:
        work.mkdir(parents=True, exist_ok=True)
        native = work / "native-internal-fps.mp4"
        command = [
            npx,
            "--yes",
            f"hyperframes@{version}",
            "render",
            str(project),
            "--composition",
            args.composition,
            "--quality",
            "high",
            "--fps",
            str(internal_fps),
            "--resolution",
            preset,
            "--crf",
            str(args.crf),
            "--workers",
            "1",
            "--output",
            str(native),
        ]
        result = run(command, cwd=project, log=work / "native-render.log")
        if result.returncode == 0 and native.exists() and native.stat().st_size > 0:
            encode_video_source(native, output, internal_fps, args.output_fps, args.crf)
            route = "native"
        else:
            native_failure = (result.stderr or result.stdout)[-2000:]

    if route != "native":
        raw_root = work / "raw"
        sequence = work / "sequence"
        raw_root.mkdir(parents=True, exist_ok=True)
        sequence.mkdir(parents=True, exist_ok=True)
        for batch_number, indices in enumerate(batches(expected_frames, args.batch_size)):
            batch_dir = raw_root / f"batch-{batch_number:04d}-{indices[0]:06d}-{indices[-1]:06d}"
            frames = frame_files(batch_dir) if batch_dir.exists() else []
            if len(frames) != len(indices):
                if batch_dir.exists():
                    shutil.rmtree(batch_dir)
                times = ",".join(f"{index / internal_fps:.6f}" for index in indices)
                command = [
                    npx,
                    "--yes",
                    f"hyperframes@{version}",
                    "snapshot",
                    str(project),
                    "--at",
                    times,
                    "--no-end",
                    "--zoom",
                    f"0,0,{width},{height}",
                    "--zoom-scale",
                    str(args.scale),
                    "--output",
                    str(batch_dir),
                    "--describe",
                    "false",
                ]
                result = run(command, cwd=project, log=work / f"snapshot-{batch_number:04d}.log")
                if result.returncode != 0:
                    raise RuntimeError(f"snapshot batch {batch_number} failed: {result.stderr[-1200:]}")
                frames = frame_files(batch_dir)
            if len(frames) != len(indices):
                raise RuntimeError(
                    f"snapshot batch {batch_number} contains {len(frames)} frames; expected {len(indices)}"
                )
            for global_index, source in zip(indices, frames):
                with Image.open(source) as image:
                    if image.size != (target_width, target_height):
                        raise RuntimeError(
                            f"{source.name} is {image.size}; expected {(target_width, target_height)}"
                        )
                destination = sequence / f"frame-{global_index:06d}.png"
                if destination.exists():
                    continue
                try:
                    os.link(source, destination)
                except OSError:
                    shutil.copy2(source, destination)
        assembled = sorted(sequence.glob("frame-*.png"))
        if len(assembled) != expected_frames:
            raise RuntimeError(f"assembled {len(assembled)} frames; expected {expected_frames}")
        encoder = Path(__file__).with_name("encode_smooth_preview.py")
        command = [
            sys.executable,
            str(encoder),
            str(sequence),
            "-o",
            str(output),
            "--internal-fps",
            str(internal_fps),
            "--output-fps",
            str(args.output_fps),
            "--crf",
            str(args.crf),
            "--preset",
            "slow",
            "--report",
            str(output.with_suffix(".encode.json")),
        ]
        result = run(command, cwd=project, log=work / "encode.log")
        if result.returncode != 0:
            raise RuntimeError(f"encoding failed: {result.stderr[-1200:]}")

    metadata = probe(output)
    report = {
        **plan,
        "route": route,
        "native_failure": native_failure,
        "decode_scan": "passed",
        "probe": metadata,
    }
    report_path = output.with_suffix(".delivery.json")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not args.keep_work and route == "native" and work.exists():
        shutil.rmtree(work)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
