#!/usr/bin/env python3
"""Measure decoded audio loudness, true peak and quiet intervals without writing media."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys


class InspectionError(ValueError):
    pass


def finite(value):
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError, OverflowError):
        return None


def run(command):
    result = subprocess.run(command, capture_output=True, text=True, shell=False)
    if result.returncode:
        raise InspectionError(result.stderr.strip()[-1800:] or f"command exited {result.returncode}")
    return result


def report_path(path):
    path = path.expanduser()
    if path.exists() or path.is_symlink():
        raise InspectionError(f"报告已存在，请使用新的路径：{path}")
    path = path.resolve()
    for parent in path.parents:
        if (parent / "motion-project.json").exists():
            raise InspectionError("报告请写到素材或交付目录，再经项目工具关联；不写入受管工程")
    parts = [part.lower() for part in path.parts]
    if any(parts[i:i + 2] == ["opendesign", "projects"] for i in range(len(parts) - 1)):
        raise InspectionError("报告不能写入 OpenDesign/projects 受管工程")
    return path


def intervals(stderr):
    quiet = []
    start = None
    for match in re.finditer(r"silence_(start|end):\s*([-+\d.eE]+)", stderr):
        kind, value = match.group(1), finite(match.group(2))
        if value is None:
            continue
        if kind == "start":
            start = value
        elif start is not None:
            quiet.append({"start": start, "end": value, "duration": max(0.0, value - start)})
            start = None
    if start is not None:
        # Preserve an unclosed event rather than inventing an end timestamp.
        quiet.append({"start": start, "end": None, "duration": None})
    return quiet


def inspect(path, stream, channel, noise_db, min_silence, ffmpeg, ffprobe):
    if not shutil.which(ffmpeg) or not shutil.which(ffprobe):
        raise InspectionError("找不到 ffmpeg 或 ffprobe；请指定当前可用的程序路径")
    path = path.expanduser().resolve()
    if not path.is_file():
        raise InspectionError(f"找不到本地媒体：{path}")
    probe = json.loads(run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]).stdout)
    audios = [item for item in probe.get("streams", []) if item.get("codec_type") == "audio"]
    if stream >= len(audios):
        raise InspectionError(f"找不到音频流 a:{stream}；文件共有 {len(audios)} 条音频流")
    selected = audios[stream]
    channels = selected.get("channels")
    if not isinstance(channels, int) or channels < 1:
        raise InspectionError("无法确定音轨声道数")
    if channel is not None and channel >= channels:
        raise InspectionError(f"声道 {channel} 越界；所选音轨有 {channels} 个声道")
    filters = ["asetpts=PTS-STARTPTS"]
    if channel is not None:
        filters.append(f"pan=mono|c0=c{channel}")
    filters += [f"silencedetect=noise={noise_db:.8g}dB:d={min_silence:.8g}",
                "loudnorm=I=-24:TP=-2:LRA=7:print_format=json"]
    # loudnorm's input_* fields describe the input; its processed output is discarded.
    result = run([ffmpeg, "-hide_banner", "-nostats", "-v", "info", "-xerror", "-i", str(path),
                  "-map", f"0:a:{stream}", "-vn", "-sn", "-dn", "-af", ",".join(filters),
                  "-f", "null", "-"])
    summaries = re.findall(r'\{\s*"input_i"\s*:.*?\}', result.stderr, re.S)
    if not summaries:
        raise InspectionError("FFmpeg 未返回 loudnorm 输入测量；检查文件长度与滤镜支持")
    measurement = json.loads(summaries[-1])
    keys = {"integrated_lufs": "input_i", "true_peak_dbtp": "input_tp",
            "loudness_range_lu": "input_lra", "gate_threshold_lufs": "input_thresh"}
    loudness = {name: finite(measurement.get(key)) for name, key in keys.items()}
    # An absent I can mean digital silence or signal below the loudness gate.
    loudness["integrated_measurement_available"] = loudness["integrated_lufs"] is not None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1048576), b""):
            digest.update(chunk)
    return {
        "schema_version": 1, "file": str(path), "sha256": digest.hexdigest(),
        "status": "measured", "scope": "technical_audio_measurement",
        "audio_stream": stream, "container_stream_index": selected.get("index"),
        "selected_channel": channel, "source_channels": channels,
        "analysis_channels": 1 if channel is not None else channels,
        "codec": selected.get("codec_name"), "sample_rate": selected.get("sample_rate"),
        "probe_duration": finite(selected.get("duration") or probe.get("format", {}).get("duration")),
        "loudness": loudness,
        "quiet_detection": {"threshold_dbfs": noise_db, "minimum_seconds": min_silence,
                            "clock": "decoded_audio_relative_zero", "all_selected_channels_must_be_quiet": True,
                            "intervals": intervals(result.stderr)},
        "media_written": False, "normalization_written": False,
        "subjective_listening": "not_run",
        "interpretation": "静音区间用于定位复听，不能证明断乐、漏对白或听感合格；未设置平台响度通过阈值。"
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--report", required=True, type=Path, help="新的JSON报告路径")
    parser.add_argument("--stream", type=int, default=0, help="音频流序号，从0开始")
    parser.add_argument("--channel", type=int, help="单独测某个声道，从0开始；默认测整条音轨")
    parser.add_argument("--silence-db", type=float, default=-40, help="静音检测阈值dBFS，默认-40")
    parser.add_argument("--min-silence", type=float, default=0.3, help="最短静音秒数，默认0.3")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()
    if args.stream < 0 or (args.channel is not None and args.channel < 0):
        parser.error("stream/channel 必须是非负整数")
    if not math.isfinite(args.silence_db) or not -160 <= args.silence_db <= 0:
        parser.error("silence-db 必须是-160至0之间的有限数值")
    if not math.isfinite(args.min_silence) or args.min_silence <= 0:
        parser.error("min-silence 必须是有限正数")
    try:
        output = report_path(args.report)
        report = inspect(args.file, args.stream, args.channel, args.silence_db,
                         args.min_silence, args.ffmpeg, args.ffprobe)
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open("x", encoding="utf-8") as handle:
            handle.write(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n")
    except (InspectionError, OSError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    print(json.dumps({"status": report["status"], "report": str(output),
                      **report["loudness"], "quiet_intervals": len(report["quiet_detection"]["intervals"])},
                     ensure_ascii=False, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
