#!/usr/bin/env python3
"""Build beat-synchronized TTS audio, subtitles, cue maps, and timing reports."""

from __future__ import annotations

import argparse
import array
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path


DEFAULT_MODEL = "mlx-community/Kokoro-82M-bf16"
SAFE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


def wav_info(path: Path) -> dict[str, float | int | str]:
    with wave.open(str(path), "rb") as handle:
        frames = handle.getnframes()
        rate = handle.getframerate()
        return {
            "path": str(path.resolve()),
            "duration": frames / rate if rate else 0.0,
            "sample_rate": rate,
            "channels": handle.getnchannels(),
            "sample_width_bytes": handle.getsampwidth(),
        }


def validate_manifest(data: dict, maximum_chars: int) -> list[dict]:
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise SystemExit("manifest must contain a non-empty 'scenes' list")
    seen_scenes: set[str] = set()
    normalized = []
    for scene_index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise SystemExit(f"scene {scene_index} must be an object")
        raw_scene_id = scene.get("id")
        if raw_scene_id is None and isinstance(scene.get("number"), int):
            scene_id = f"{scene['number']:02d}"
        else:
            scene_id = str(raw_scene_id if raw_scene_id is not None else scene.get("number", f"{scene_index:02d}"))
        if not SAFE_ID.fullmatch(scene_id):
            raise SystemExit(f"unsafe scene id: {scene_id!r}")
        if scene_id in seen_scenes:
            raise SystemExit(f"duplicate scene id: {scene_id}")
        seen_scenes.add(scene_id)
        beats = scene.get("beats")
        if not isinstance(beats, list) or not beats:
            raise SystemExit(f"scene {scene_id} must contain beats")
        seen_beats: set[str] = set()
        normalized_beats = []
        for beat_index, beat in enumerate(beats, start=1):
            if not isinstance(beat, dict):
                raise SystemExit(f"scene {scene_id} beat {beat_index} must be an object")
            beat_id = str(beat.get("id", ""))
            text = str(beat.get("text", "")).strip()
            if not beat_id or not SAFE_ID.fullmatch(beat_id):
                raise SystemExit(f"unsafe beat id in scene {scene_id}: {beat_id!r}")
            if beat_id in seen_beats:
                raise SystemExit(f"duplicate beat id in scene {scene_id}: {beat_id}")
            if not text:
                raise SystemExit(f"empty text for {scene_id}/{beat_id}")
            if len(text) > maximum_chars:
                raise SystemExit(
                    f"beat {scene_id}/{beat_id} has {len(text)} characters; "
                    f"split it below --max-chars={maximum_chars} so one beat remains one timing unit"
                )
            seen_beats.add(beat_id)
            normalized_beats.append({
                "id": beat_id,
                "text": text,
                "review": bool(beat.get("review", False)),
            })
        normalized.append({"id": scene_id, "beats": normalized_beats})
    return normalized


def trim_pcm(
    payload: bytes,
    *,
    channels: int,
    sample_width: int,
    sample_rate: int,
    threshold_db: float,
    window_ms: int,
    keep_lead_ms: int,
    keep_tail_ms: int,
) -> tuple[bytes, float, float, dict]:
    if sample_width != 2:
        raise SystemExit("synchronization trimming currently requires 16-bit PCM WAV")
    samples = array.array("h")
    samples.frombytes(payload)
    if sys.byteorder != "little":
        samples.byteswap()
    frame_count = len(samples) // channels
    window_frames = max(1, round(sample_rate * window_ms / 1000))
    threshold = 32767.0 * math.pow(10.0, threshold_db / 20.0)
    active: list[int] = []
    for window_index, frame_start in enumerate(range(0, frame_count, window_frames)):
        frame_end = min(frame_count, frame_start + window_frames)
        window = samples[frame_start * channels:frame_end * channels]
        if not window:
            continue
        rms = math.sqrt(sum(sample * sample for sample in window) / len(window))
        if rms >= threshold:
            active.append(window_index)
    if not active:
        duration = frame_count / sample_rate
        return payload, 0.0, duration, {
            "original_duration": duration,
            "trimmed_duration": duration,
            "leading_trim": 0.0,
            "trailing_trim": 0.0,
            "no_activity_detected": True,
        }

    first_active = active[0] * window_frames
    last_active = min(frame_count, (active[-1] + 1) * window_frames)
    trim_start = max(0, first_active - round(sample_rate * keep_lead_ms / 1000))
    trim_end = min(frame_count, last_active + round(sample_rate * keep_tail_ms / 1000))
    trimmed = samples[trim_start * channels:trim_end * channels]
    if sys.byteorder != "little":
        trimmed.byteswap()
    original_duration = frame_count / sample_rate
    trimmed_duration = (trim_end - trim_start) / sample_rate
    speech_start = (first_active - trim_start) / sample_rate
    speech_end = (last_active - trim_start) / sample_rate
    return trimmed.tobytes(), speech_start, speech_end, {
        "original_duration": original_duration,
        "trimmed_duration": trimmed_duration,
        "leading_trim": trim_start / sample_rate,
        "trailing_trim": (frame_count - trim_end) / sample_rate,
        "speech_start_in_clip": speech_start,
        "speech_end_in_clip": speech_end,
        "no_activity_detected": False,
    }


def assemble_scene(
    parts: list[Path],
    output: Path,
    *,
    beat_gap_ms: int,
    scene_preroll_ms: int,
    threshold_db: float,
    window_ms: int,
    keep_lead_ms: int,
    keep_tail_ms: int,
) -> tuple[list[dict], dict]:
    parameters = None
    clips = []
    for part in parts:
        with wave.open(str(part), "rb") as handle:
            current = (
                handle.getnchannels(), handle.getsampwidth(), handle.getframerate(), handle.getcomptype()
            )
            if parameters is None:
                parameters = current
            elif current != parameters:
                raise SystemExit(f"generated WAV formats do not match: {part}")
            raw = handle.readframes(handle.getnframes())
            trimmed, speech_start, speech_end, trim_report = trim_pcm(
                raw,
                channels=handle.getnchannels(),
                sample_width=handle.getsampwidth(),
                sample_rate=handle.getframerate(),
                threshold_db=threshold_db,
                window_ms=window_ms,
                keep_lead_ms=keep_lead_ms,
                keep_tail_ms=keep_tail_ms,
            )
            clips.append((trimmed, speech_start, speech_end, trim_report))
    if parameters is None:
        raise SystemExit("no beat audio generated")
    channels, sample_width, sample_rate, compression = parameters
    if compression != "NONE":
        raise SystemExit("generated WAV must be uncompressed PCM")
    beat_gap = b"\x00" * round(sample_rate * beat_gap_ms / 1000) * channels * sample_width
    preroll = b"\x00" * round(sample_rate * scene_preroll_ms / 1000) * channels * sample_width
    cursor = scene_preroll_ms / 1000
    timings = []
    output.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(output), "wb") as handle:
        handle.setnchannels(channels)
        handle.setsampwidth(sample_width)
        handle.setframerate(sample_rate)
        handle.writeframes(preroll)
        for index, (payload, speech_offset, speech_end_offset, trim_report) in enumerate(clips):
            clip_start = cursor
            handle.writeframes(payload)
            clip_duration = len(payload) / (sample_rate * channels * sample_width)
            cursor += clip_duration
            timings.append({
                "clip_start": clip_start,
                "clip_end": cursor,
                "start": clip_start + speech_offset,
                "end": clip_start + speech_end_offset,
                "duration": speech_end_offset - speech_offset,
                "trim": trim_report,
            })
            if index < len(clips) - 1:
                handle.writeframes(beat_gap)
                cursor += beat_gap_ms / 1000
    return timings, wav_info(output)


def stamp(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, milliseconds = divmod(milliseconds, 3_600_000)
    minutes, milliseconds = divmod(milliseconds, 60_000)
    secs, milliseconds = divmod(milliseconds, 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"


def wrap_subtitle(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    punctuation = "，。；：！？、,.!?;:"
    candidates = [i + 1 for i, char in enumerate(text) if char in punctuation and 4 <= i < len(text) - 4]
    center = len(text) // 2
    split = min(candidates, key=lambda value: abs(value - center)) if candidates else center
    return text[:split].strip() + "\n" + text[split:].strip()


def write_python(path: Path, cues: dict, ends: dict, durations: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "# Generated by build_synced_narration.py; do not edit by hand.\n"
        f"CUES = {cues!r}\n\nBEAT_ENDS = {ends!r}\n\nDURATIONS = {durations!r}\n",
        encoding="utf-8",
    )


def beat_fingerprint(*, model: str, voice: str, language: str, speed: float, text: str) -> str:
    payload = json.dumps(
        {"model": model, "voice": voice, "language": language, "speed": speed, "text": text},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--runtime-dir", type=Path, required=True)
    parser.add_argument("--subtitle-output", type=Path, required=True)
    parser.add_argument("--cues-json-output", type=Path, required=True)
    parser.add_argument("--cues-python-output", type=Path)
    parser.add_argument("--allow-download", action="store_true")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument(
        "--trust-existing",
        action="store_true",
        help="reuse beat WAVs without matching sidecar metadata; intended only for deliberate migration",
    )
    parser.add_argument("--max-chars", type=int, default=160)
    parser.add_argument("--threshold-db", type=float, default=-42.0)
    parser.add_argument("--window-ms", type=int, default=10)
    parser.add_argument("--keep-lead-ms", type=int, default=70)
    parser.add_argument("--keep-tail-ms", type=int, default=100)
    parser.add_argument("--cue-lead-ms", type=int, default=100)
    parser.add_argument("--subtitle-line-limit", type=int, default=18)
    args = parser.parse_args()

    manifest_path = args.manifest.expanduser().resolve()
    output_dir = args.output_dir.expanduser().resolve()
    runtime = args.runtime_dir.expanduser().resolve()
    if not manifest_path.is_file():
        raise SystemExit(f"manifest not found: {manifest_path}")
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    scenes = validate_manifest(data, args.max_chars)
    model = str(data.get("model", DEFAULT_MODEL))
    voice = str(data.get("voice", "zf_xiaoxiao"))
    language = str(data.get("language", "z"))
    speed = float(data.get("speed", 1.0))
    beat_gap_ms = int(data.get("beat_gap_ms", 80))
    scene_preroll_ms = int(data.get("scene_preroll_ms", 850))
    scene_gap = float(data.get("scene_gap", 0.45))
    if speed <= 0 or min(beat_gap_ms, scene_preroll_ms, args.keep_lead_ms, args.keep_tail_ms) < 0:
        raise SystemExit("speed must be positive and timing parameters must be non-negative")

    executable = runtime / ".venv" / "bin" / "mlx_audio.tts.generate"
    if not executable.is_file():
        raise SystemExit(f"local TTS generator not found: {executable}")
    env = os.environ.copy()
    env["HF_HOME"] = str(runtime / "hf-cache")
    if args.allow_download:
        env.pop("HF_HUB_OFFLINE", None)
        env.pop("TRANSFORMERS_OFFLINE", None)
    else:
        env["HF_HUB_OFFLINE"] = "1"

    output_dir.mkdir(parents=True, exist_ok=True)
    beats_dir = output_dir / "beats"
    beats_dir.mkdir(exist_ok=True)
    scene_rows = []
    timeline_entries = []
    subtitles = []
    cues: dict[str, dict[str, float]] = {}
    ends: dict[str, dict[str, float]] = {}
    durations: dict[str, float] = {}
    global_cursor = 0.0
    subtitle_number = 1

    for scene_index, scene in enumerate(scenes):
        scene_id = scene["id"]
        part_paths = []
        generation_rows = []
        for beat_index, beat in enumerate(scene["beats"], start=1):
            part = beats_dir / f"{scene_id}_{beat_index:02d}_{beat['id']}.wav"
            sidecar = part.with_suffix(".json")
            fingerprint = beat_fingerprint(
                model=model, voice=voice, language=language, speed=speed, text=beat["text"]
            )
            generation_seconds = None
            if args.overwrite or not part.exists():
                started = time.perf_counter()
                with tempfile.TemporaryDirectory(prefix="beat-tts-", dir=output_dir) as temporary:
                    prefix = f"beat_{scene_id}_{beat_index:02d}"
                    subprocess.run([
                        str(executable), "--model", model, "--text", beat["text"],
                        "--voice", voice, "--lang_code", language, "--speed", str(speed),
                        "--output_path", temporary, "--file_prefix", prefix,
                        "--audio_format", "wav", "--join_audio",
                    ], check=True, env=env)
                    candidates = sorted(Path(temporary).glob(f"{prefix}*.wav"))
                    if len(candidates) != 1:
                        raise SystemExit(f"expected one generated WAV for {scene_id}/{beat['id']}")
                    part.write_bytes(candidates[0].read_bytes())
                generation_seconds = time.perf_counter() - started
                sidecar.write_text(json.dumps({
                    "fingerprint": fingerprint, "model": model, "voice": voice,
                    "language": language, "speed": speed, "text": beat["text"],
                }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            elif args.trust_existing:
                sidecar.write_text(json.dumps({
                    "fingerprint": fingerprint, "model": model, "voice": voice,
                    "language": language, "speed": speed, "text": beat["text"],
                    "trusted_migration": True,
                }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            else:
                if not sidecar.is_file():
                    raise SystemExit(
                        f"cached beat lacks metadata: {part}; pass --overwrite to regenerate "
                        "or --trust-existing only after verifying its provenance"
                    )
                metadata = json.loads(sidecar.read_text(encoding="utf-8"))
                if metadata.get("fingerprint") != fingerprint:
                    raise SystemExit(
                        f"cached beat is stale for current text/voice/model/speed: {part}; pass --overwrite"
                    )
            generation_rows.append({
                **wav_info(part), "generation_seconds": generation_seconds,
                "fingerprint": fingerprint,
            })
            part_paths.append(part)

        scene_output = output_dir / f"{scene_id}.wav"
        timings, scene_info = assemble_scene(
            part_paths, scene_output,
            beat_gap_ms=beat_gap_ms,
            scene_preroll_ms=scene_preroll_ms,
            threshold_db=args.threshold_db,
            window_ms=args.window_ms,
            keep_lead_ms=args.keep_lead_ms,
            keep_tail_ms=args.keep_tail_ms,
        )
        scene_cues = {}
        scene_ends = {}
        beat_rows = []
        for beat, timing, generation in zip(scene["beats"], timings, generation_rows):
            cue = max(timing["clip_start"], timing["start"] - args.cue_lead_ms / 1000)
            scene_cues[beat["id"]] = round(cue, 6)
            scene_ends[beat["id"]] = round(timing["end"], 6)
            global_start = global_cursor + timing["start"]
            global_end = global_cursor + timing["end"]
            subtitles.extend([
                str(subtitle_number), f"{stamp(global_start)} --> {stamp(global_end)}",
                wrap_subtitle(beat["text"], args.subtitle_line_limit), "",
            ])
            subtitle_number += 1
            beat_rows.append({
                **beat, **timing,
                "cue": cue,
                "global_cue": global_cursor + cue,
                "global_start": global_start,
                "global_end": global_end,
                "source_audio": generation,
            })
        cues[scene_id] = scene_cues
        ends[scene_id] = scene_ends
        durations[scene_id] = round(float(scene_info["duration"]), 6)
        timeline_entries.append({"path": scene_output.name, "start": round(global_cursor, 6)})
        scene_rows.append({
            "id": scene_id, "start": global_cursor,
            "duration": scene_info["duration"], "beats": beat_rows,
        })
        global_cursor += float(scene_info["duration"])
        if scene_index < len(scenes) - 1:
            global_cursor += scene_gap

    report = {
        "backend": "kokoro-mlx", "model": model, "voice": voice,
        "language": language, "speed": speed, "offline": not args.allow_download,
        "beat_gap_ms": beat_gap_ms, "scene_preroll_ms": scene_preroll_ms,
        "scene_gap": scene_gap, "trim": {
            "threshold_db": args.threshold_db, "window_ms": args.window_ms,
            "keep_lead_ms": args.keep_lead_ms, "keep_tail_ms": args.keep_tail_ms,
            "cue_lead_ms": args.cue_lead_ms,
        },
        "duration": global_cursor, "scenes": scene_rows,
    }
    timeline = {"gap": scene_gap, "entries": timeline_entries}
    cue_document = {"cues": cues, "beat_ends": ends, "durations": durations}
    (output_dir / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output_dir / "sync-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    args.subtitle_output.parent.mkdir(parents=True, exist_ok=True)
    args.subtitle_output.write_text("\n".join(subtitles), encoding="utf-8")
    args.cues_json_output.parent.mkdir(parents=True, exist_ok=True)
    args.cues_json_output.write_text(json.dumps(cue_document, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.cues_python_output:
        write_python(args.cues_python_output, cues, ends, durations)
    print(json.dumps({"duration": global_cursor, **cue_document}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
