#!/usr/bin/env python3
"""Render a neutral episode plan into a mastered podcast WAV and MP3."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any


def run(command: list[str], capture: bool = False) -> str:
    result = subprocess.run(
        command,
        check=False,
        text=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.PIPE if capture else None,
    )
    if result.returncode:
        detail = result.stderr or result.stdout or "unknown error"
        raise RuntimeError(detail.strip())
    return result.stderr if capture else ""


def db_to_linear(db: float) -> float:
    return 10 ** (db / 20)


def media_duration(path: Path) -> float:
    output = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "csv=p=0",
            str(path),
        ],
        text=True,
    )
    return float(output.strip())


def resolve_source(plan_path: Path, source: str) -> Path:
    path = Path(source).expanduser()
    if not path.is_absolute():
        path = plan_path.parent / path
    return path.resolve()


def build_mix(plan_path: Path, plan: dict[str, Any], output: Path) -> float:
    items = plan["timeline"]
    master_config = plan.get("master") or {}
    sample_rate = int(master_config.get("sample_rate", 48000))
    ducking = master_config.get("ducking") or {}
    inputs: list[Path] = []
    labels_by_kind: dict[str, list[str]] = {"dialogue": [], "music": []}
    filters: list[str] = []
    total_duration = 0.0

    for index, item in enumerate(items):
        kind = item.get("kind", "dialogue")
        if kind not in labels_by_kind:
            raise ValueError(f"Unsupported timeline item kind: {kind}")
        source = resolve_source(plan_path, str(item["source"]))
        if not source.is_file():
            raise FileNotFoundError(source)
        input_index = len(inputs)
        inputs.append(source)

        source_in = float(item.get("source_in", 0))
        source_out = item.get("source_out")
        clip_duration = (
            float(source_out) - source_in
            if source_out is not None
            else media_duration(source) - source_in
        )
        if clip_duration <= 0:
            raise ValueError(f"Invalid source range for {item.get('id', index)}")
        timeline_start = float(item["timeline_start"])
        total_duration = max(total_duration, timeline_start + clip_duration)
        fade_in = min(float(item.get("fade_in", 0.02)), clip_duration / 3)
        fade_out = min(float(item.get("fade_out", 0.04)), clip_duration / 3)
        gain = db_to_linear(float(item.get("gain_db", 0)))
        delay_ms = max(0, round(timeline_start * 1000))

        chain = [
            f"[{input_index}:a]",
            f"atrim=start={source_in:.3f}:duration={clip_duration:.3f}",
            "asetpts=PTS-STARTPTS",
            f"aresample={sample_rate}",
            "aformat=sample_fmts=fltp:channel_layouts=stereo",
            f"volume={gain:.8f}",
        ]
        if fade_in > 0:
            chain.append(f"afade=t=in:st=0:d={fade_in:.3f}")
        if fade_out > 0:
            chain.append(
                f"afade=t=out:st={max(0, clip_duration - fade_out):.3f}:d={fade_out:.3f}"
            )
        chain.append(f"adelay={delay_ms}|{delay_ms}")
        label = f"a{index}"
        filters.append(chain[0] + ",".join(chain[1:]) + f"[{label}]")
        labels_by_kind[kind].append(f"[{label}]")

    dialogue_labels = labels_by_kind["dialogue"]
    music_labels = labels_by_kind["music"]
    if dialogue_labels:
        filters.append(
            "".join(dialogue_labels)
            + f"amix=inputs={len(dialogue_labels)}:duration=longest:normalize=0,"
            "highpass=f=70,lowpass=f=16500,"
            "acompressor=threshold=0.11:ratio=2.2:attack=12:release=180:"
            "makeup=1.4:knee=2.5:detection=rms,"
            "alimiter=limit=0.94:attack=5:release=80[dialogue]"
        )
    if music_labels:
        filters.append(
            "".join(music_labels)
            + f"amix=inputs={len(music_labels)}:duration=longest:normalize=0,"
            "highpass=f=30,lowpass=f=18000,"
            "alimiter=limit=0.96:attack=5:release=80[music]"
        )

    if dialogue_labels and music_labels:
        threshold = float(ducking.get("threshold", 0.018))
        ratio = float(ducking.get("ratio", 10))
        attack = float(ducking.get("attack_ms", 18))
        release = float(ducking.get("release_ms", 400))
        filters.extend(
            [
                "[dialogue]asplit=2[dialogue_mix][dialogue_sc_raw]",
                f"[dialogue_sc_raw]apad=whole_dur={total_duration:.3f}[dialogue_sc]",
                "[music][dialogue_sc]sidechaincompress="
                f"threshold={threshold}:ratio={ratio}:attack={attack}:release={release}:"
                "knee=4:detection=rms[ducked_music]",
                "[dialogue_mix][ducked_music]"
                "amix=inputs=2:duration=longest:normalize=0[mix]",
            ]
        )
    elif dialogue_labels:
        filters.append("[dialogue]anull[mix]")
    elif music_labels:
        filters.append("[music]anull[mix]")
    else:
        raise ValueError("Episode timeline has no audio items")

    command = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-y"]
    for source in inputs:
        command.extend(["-i", str(source)])
    command.extend(
        [
            "-filter_complex",
            ";".join(filters),
            "-map",
            "[mix]",
            "-ar",
            str(sample_rate),
            "-ac",
            "2",
            "-c:a",
            "pcm_f32le",
            str(output),
        ]
    )
    run(command)
    return total_duration


def parse_loudnorm(stderr: str) -> dict[str, Any]:
    matches = re.findall(r"\{\s*\"input_i\".*?\}", stderr, flags=re.DOTALL)
    if not matches:
        raise RuntimeError("Could not parse loudnorm measurement")
    return json.loads(matches[-1])


def master(
    intermediate: Path,
    wav_output: Path,
    mp3_output: Path,
    config: dict[str, Any],
) -> dict[str, Any]:
    integrated = float(
        config.get("integrated_lufs", config.get("integrated_loudness_lufs", -16))
    )
    true_peak = float(config.get("true_peak_db", -1.5))
    lra = float(config.get("lra", 11))
    sample_rate = int(config.get("sample_rate", 48000))
    bitrate = str(config.get("mp3_bitrate", "192k"))
    target = f"I={integrated}:LRA={lra}:TP={true_peak}"
    first_pass = run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(intermediate),
            "-af",
            f"loudnorm={target}:print_format=json",
            "-f",
            "null",
            "-",
        ],
        capture=True,
    )
    measured = parse_loudnorm(first_pass)
    loudnorm = (
        f"loudnorm={target}:"
        f"measured_I={measured['input_i']}:"
        f"measured_LRA={measured['input_lra']}:"
        f"measured_TP={measured['input_tp']}:"
        f"measured_thresh={measured['input_thresh']}:"
        f"offset={measured['target_offset']}:"
        "linear=true:print_format=summary"
    )
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-y",
            "-i",
            str(intermediate),
            "-af",
            loudnorm,
            "-ar",
            str(sample_rate),
            "-ac",
            "2",
            "-c:a",
            "pcm_s24le",
            str(wav_output),
        ]
    )
    run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "warning",
            "-y",
            "-i",
            str(wav_output),
            "-c:a",
            "libmp3lame",
            "-b:a",
            bitrate,
            "-id3v2_version",
            "3",
            str(mp3_output),
        ]
    )
    return measured


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--keep-intermediate", action="store_true")
    args = parser.parse_args()

    plan_path = args.plan.resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    output_dir = (args.output_dir or args.plan.parent).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = plan.get("episode", {}).get("slug", "tedxseu-podcast")
    intermediate = output_dir / f"{stem}.premaster.wav"
    wav_output = output_dir / f"{stem}.master.wav"
    mp3_output = output_dir / f"{stem}.mp3"

    expected_duration = build_mix(plan_path, plan, intermediate)
    measured = master(intermediate, wav_output, mp3_output, plan.get("master") or {})
    if not args.keep_intermediate:
        intermediate.unlink(missing_ok=True)

    report = {
        "plan": str(plan_path),
        "expected_duration_seconds": round(expected_duration, 3),
        "wav": str(wav_output),
        "mp3": str(mp3_output),
        "premaster_loudnorm": measured,
        "master_config": {
            "integrated_lufs": float(
                (plan.get("master") or {}).get(
                    "integrated_lufs",
                    (plan.get("master") or {}).get("integrated_loudness_lufs", -16),
                )
            ),
            "true_peak_db": float(
                (plan.get("master") or {}).get("true_peak_db", -1.5)
            ),
            "lra": float((plan.get("master") or {}).get("lra", 11)),
            "sample_rate": int(
                (plan.get("master") or {}).get("sample_rate", 48000)
            ),
            "mp3_bitrate": str(
                (plan.get("master") or {}).get("mp3_bitrate", "192k")
            ),
        },
    }
    report_path = output_dir / f"{stem}.render_report.json"
    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(wav_output)
    print(mp3_output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
