"""Render a validated JSON edit timeline to an H.264 MP4."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Optional

from media_utils import find_executable, read_json, run_command
from transcribe_audio import write_ass
from validate_timeline import validate_timeline
from validate_selection import validate_selection


PRESETS = {
    "landscape-1080p": {"final": (1920, 1080), "preview": (640, 360)},
    "portrait-1080p": {"final": (1080, 1920), "preview": (360, 640)},
    "square-1080p": {"final": (1080, 1080), "preview": (540, 540)},
}
FPS = 30


def _number(value: float) -> str:
    return f"{value:.6f}".rstrip("0").rstrip(".") or "0"


def _scale_filter(width: int, height: int, framing: str) -> str:
    if framing == "crop":
        return (
            f"scale={width}:{height}:force_original_aspect_ratio=increase,"
            f"crop={width}:{height}"
        )
    return (
        f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
        f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black"
    )


def _atempo_filters(speed: float) -> list[str]:
    filters = []
    remaining = speed
    while remaining > 2.0:
        filters.append("atempo=2")
        remaining /= 2.0
    while remaining < 0.5:
        filters.append("atempo=0.5")
        remaining /= 0.5
    filters.append(f"atempo={_number(remaining)}")
    return filters


def _subtitle_filter_path(path: Path) -> str:
    text = path.resolve().as_posix().replace("\\", "/")
    text = text.replace(":", r"\:").replace("'", r"\'")
    return text


def _output_starts(segments: list[dict[str, Any]]) -> tuple[list[float], float]:
    starts = [0.0]
    duration = segments[0]["duration"]
    for segment in segments[1:]:
        overlap = segment["transition"]["duration"]
        starts.append(duration - overlap)
        duration += segment["duration"] - overlap
    return starts, duration


def _build_graph(
    timeline: dict[str, Any],
    assets: dict[str, dict[str, Any]],
    *,
    width: int,
    height: int,
    title_paths: Optional[dict[int, Path]] = None,
) -> tuple[str, float, bool]:
    segments = timeline["segments"]
    starts, total_duration = _output_starts(segments)
    graph: list[str] = []
    audio_labels: list[str] = []

    for index, segment in enumerate(segments):
        asset = assets[segment["asset_id"]]
        scale = _scale_filter(width, height, segment["framing"])
        if asset["kind"] == "image":
            visual = (
                f"[{index}:v:0]trim=duration={_number(segment['duration'])},"
                f"setpts=PTS-STARTPTS,{scale},"
                f"zoompan=z='min(zoom+0.0008,1.04)':d=1:s={width}x{height}:fps={FPS},"
                f"trim=duration={_number(segment['duration'])},setpts=PTS-STARTPTS,"
                f"setsar=1,format=yuv420p,settb=AVTB,setpts=N/({FPS}*TB),"
                f"fps={FPS}[v{index}]"
            )
        else:
            source_span = segment["source_out"] - segment["source_in"]
            visual = (
                f"[{index}:v:0]trim=duration={_number(source_span)},"
                f"setpts=(PTS-STARTPTS)/{_number(segment['speed'])},{scale},"
                f"fps={FPS},trim=duration={_number(segment['duration'])},"
                f"setpts=PTS-STARTPTS,setsar=1,format=yuv420p,settb=AVTB,"
                f"setpts=N/({FPS}*TB),fps={FPS}[v{index}]"
            )
        if title_paths and index in title_paths:
            title_path = _subtitle_filter_path(title_paths[index])
            visual = visual.removesuffix(f"[v{index}]") + (
                f",subtitles=filename='{title_path}'[v{index}]"
            )
        graph.append(visual)

        audio = segment["audio"]
        if (
            timeline["audio_mode"] == "source"
            and audio["mode"] == "keep"
            and asset["audio_streams"]
        ):
            source_in = audio.get("source_in", segment["source_in"])
            source_out = audio.get("source_out", segment["source_out"])
            audio_duration = (source_out - source_in) / segment["speed"]
            filters = [
                f"[{index}:a:0]atrim=start={_number(source_in - segment['source_in'])}:end={_number(source_out - segment['source_in'])}",
                "asetpts=PTS-STARTPTS",
                *_atempo_filters(segment["speed"]),
                f"volume={_number(audio.get('gain_db', 0.0))}dB",
            ]
            fade_in = min(audio.get("fade_in", 0.0), audio_duration)
            fade_out = min(audio.get("fade_out", 0.0), audio_duration)
            if fade_in > 0:
                filters.append(f"afade=t=in:st=0:d={_number(fade_in)}")
            if fade_out > 0:
                filters.append(
                    f"afade=t=out:st={_number(max(0.0, audio_duration - fade_out))}:d={_number(fade_out)}"
                )
            output_start = max(0.0, starts[index] + audio.get("output_offset", 0.0))
            delay_ms = int(round(output_start * 1000))
            filters.extend(
                [
                    f"adelay={delay_ms}|{delay_ms}",
                    # Delayed silence after atempo may lack PTS; retain its position by sample count.
                    "asetpts=N/SR/TB",
                    f"apad=whole_dur={_number(total_duration)}",
                    f"atrim=duration={_number(total_duration)}[a{index}]",
                ]
            )
            graph.append(",".join(filters))
            audio_labels.append(f"[a{index}]")

    current = "[v0]"
    current_duration = segments[0]["duration"]
    for index, segment in enumerate(segments[1:], start=1):
        transition = segment["transition"]
        output = f"[vc{index}]"
        if transition["type"] == "crossfade":
            overlap = transition["duration"]
            offset = current_duration - overlap
            graph.append(
                f"{current}[v{index}]xfade=transition=fade:duration={_number(overlap)}:offset={_number(offset)}{output}"
            )
            current_duration += segment["duration"] - overlap
        else:
            graph.append(f"{current}[v{index}]concat=n=2:v=1:a=0{output}")
            current_duration += segment["duration"]
        current = output

    if timeline["subtitle"]["mode"] == "burn":
        subtitle_path = _subtitle_filter_path(Path(timeline["subtitle"]["path"]))
        graph.append(
            f"{current}subtitles=filename='{subtitle_path}',setrange=range=tv,"
            "format=yuv420p[vout]"
        )
    else:
        graph.append(f"{current}setrange=range=tv,format=yuv420p[vout]")

    if audio_labels:
        if len(audio_labels) == 1:
            graph.append(
                f"{audio_labels[0]}loudnorm=I=-16:TP=-1.5:LRA=11,"
                f"alimiter=limit=0.95,atrim=duration={_number(total_duration)}[aout]"
            )
        else:
            graph.append(
                f"{''.join(audio_labels)}amix=inputs={len(audio_labels)}:duration=longest:normalize=0,"
                f"loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95,"
                f"atrim=duration={_number(total_duration)}[aout]"
            )

    return ";".join(graph), total_duration, bool(audio_labels)


def render(
    *,
    timeline_path: Path,
    manifest_path: Path,
    output_path: Path,
    quality: str,
    ffmpeg: str,
    shots_path: Optional[Path] = None,
    selection_path: Optional[Path] = None,
    graph_path: Optional[Path] = None,
    log_path: Optional[Path] = None,
) -> dict[str, Any]:
    """Validate and render one timeline; return stable output metadata."""
    timeline = read_json(timeline_path)
    manifest = read_json(manifest_path)
    if (shots_path is None) != (selection_path is None):
        raise ValueError("shots_path and selection_path must be supplied together")
    shots = None if shots_path is None else read_json(shots_path)
    selection = None if selection_path is None else read_json(selection_path)
    errors = []
    if shots is not None and selection is not None:
        errors.extend(validate_selection(shots, selection, verify_files=True))
    errors.extend(
        validate_timeline(
            timeline,
            manifest,
            verify_files=True,
            shots=shots,
            selection=selection,
        )
    )
    if errors:
        raise ValueError("Invalid timeline:\n" + "\n".join(f"- {item}" for item in errors))

    if quality not in {"preview", "final"}:
        raise ValueError("quality must be preview or final")
    width, height = PRESETS[timeline["preset"]][quality]
    assets = {asset["id"]: asset for asset in manifest["assets"]}
    title_paths = {}
    for index, segment in enumerate(timeline["segments"]):
        if segment.get("text"):
            title_path = output_path.parent / f"{output_path.stem}-titles" / f"{index + 1}.ass"
            write_ass(
                [{"start": 0.0, "end": segment["duration"], "text": segment["text"]}],
                title_path,
                font_name="Arial",
                title=True,
            )
            title_paths[index] = title_path
    graph, duration, has_audio = _build_graph(
        timeline, assets, width=width, height=height, title_paths=title_paths
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    if graph_path is not None:
        graph_path.parent.mkdir(parents=True, exist_ok=True)
        graph_path.write_text(graph + "\n", encoding="utf-8")

    command = [ffmpeg, "-y", "-hide_banner", "-loglevel", "info"]
    for segment in timeline["segments"]:
        asset = assets[segment["asset_id"]]
        if asset["kind"] == "image":
            command.extend(
                [
                    "-loop",
                    "1",
                    "-framerate",
                    str(FPS),
                    "-t",
                    _number(segment["duration"]),
                    "-i",
                    asset["path"],
                ]
            )
        else:
            command.extend(
                [
                    "-ss",
                    _number(segment["source_in"]),
                    "-t",
                    _number(segment["source_out"] - segment["source_in"]),
                    "-i",
                    asset["path"],
                ]
            )
    command.extend(["-filter_complex", graph, "-map", "[vout]"])
    if has_audio:
        command.extend(["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"])
    command.extend(
        [
            "-c:v",
            "libx264",
            "-preset",
            "veryfast" if quality == "preview" else "medium",
            "-crf",
            "30" if quality == "preview" else "20",
            "-pix_fmt",
            "yuv420p",
            "-r",
            str(FPS),
            "-movflags",
            "+faststart",
            "-t",
            _number(duration),
            str(output_path),
        ]
    )

    completed = run_command(command, check=False)
    log = completed.stdout + completed.stderr
    if log_path is not None:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        log_path.write_text(log, encoding="utf-8")
    if completed.returncode != 0:
        tail = "\n".join(log.strip().splitlines()[-20:])
        raise RuntimeError(f"FFmpeg render failed:\n{tail}")

    return {
        "output": str(output_path.resolve()),
        "quality": quality,
        "width": width,
        "height": height,
        "fps": FPS,
        "duration": duration,
        "has_audio": has_audio,
    }


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeline", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--quality", choices=["preview", "final"], default="preview")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--shots", type=Path)
    parser.add_argument("--selection", type=Path)
    parser.add_argument("--graph", type=Path)
    parser.add_argument("--log", type=Path)
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_args(argv)
    try:
        result = render(
            timeline_path=args.timeline,
            manifest_path=args.manifest,
            output_path=args.output,
            quality=args.quality,
            ffmpeg=find_executable(args.ffmpeg),
            shots_path=args.shots,
            selection_path=args.selection,
            graph_path=args.graph,
            log_path=args.log,
        )
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
