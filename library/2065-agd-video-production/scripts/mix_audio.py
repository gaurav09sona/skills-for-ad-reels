#!/usr/bin/env python3
"""Render explicit local dialogue/music/SFX plans; no automatic ducking or limiter."""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

try:
    import numpy as np
except ImportError:
    print("错误：缺少 numpy；请在当前 Python 环境安装 numpy 后再运行。", file=sys.stderr)
    raise SystemExit(2)


class PlanError(ValueError):
    pass


def number(value, label, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise PlanError(f"{label} 必须是有限数值")
    try:
        value = float(value)
    except (OverflowError, ValueError) as exc:
        raise PlanError(f"{label} 必须是可表示的有限数值") from exc
    if not math.isfinite(value):
        raise PlanError(f"{label} 必须是有限数值")
    if minimum is not None and value < minimum:
        raise PlanError(f"{label} 不能小于 {minimum}")
    if maximum is not None and value > maximum:
        raise PlanError(f"{label} 不能大于 {maximum}")
    return value


def samples(seconds, rate):
    return int(math.floor(seconds * rate + 0.5))


def gain(value, label):
    return 10 ** (number(value, label, -240, 120) / 20)


def source_path(value, root, label):
    if not isinstance(value, str) or not value:
        raise PlanError(f"{label}.path 必须是本地文件路径")
    if "://" in value:
        raise PlanError(f"{label}.path 只支持本地文件，不接受网络 URL")
    path = Path(value).expanduser()
    path = (root / path).resolve() if not path.is_absolute() else path.resolve()
    if not path.is_file():
        raise PlanError(f"找不到 {label} 素材：{path}")
    return path


def safe_output(path):
    path = path.expanduser()
    if path.exists() or path.is_symlink():
        raise PlanError(f"输出目录已存在，不会覆盖：{path}")
    path = path.resolve()
    for parent in path.parents:
        if (parent / "motion-project.json").is_file() and (parent / "index.html").is_file():
            raise PlanError("输出目录不能位于 OpenMotion 受管工程；请输出到素材或交付目录，再经项目工具导入")
    parts = path.parts
    if any(parts[i] == "OpenDesign" and parts[i + 1] == "projects" for i in range(len(parts) - 1)):
        raise PlanError("输出目录不能位于 OpenDesign/projects 受管工程")
    return path


def ffmpeg_run(args, data=None):
    try:
        return subprocess.run(args, input=data, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE, check=True, shell=False).stdout
    except subprocess.CalledProcessError as exc:
        details = exc.stderr.decode("utf-8", errors="replace").strip()
        raise PlanError(f"ffmpeg 执行失败：{details[-1800:]}") from exc


def read_clip(ffmpeg, path, start, length, rate, filters):
    first, count = samples(start, rate), samples(length, rate)
    chain = [f"aresample={rate}", "aformat=channel_layouts=stereo",
             f"atrim=start_sample={first}:end_sample={first + count}", "asetpts=PTS-STARTPTS"]
    chain.extend(filters)
    raw = ffmpeg_run([ffmpeg, "-v", "error", "-i", str(path), "-vn", "-af", ",".join(chain),
                      "-ar", str(rate), "-ac", "2", "-f", "f32le", "pipe:1"])
    audio = np.frombuffer(raw, dtype="<f4").reshape(-1, 2).astype(np.float64)
    if len(audio) != count:
        raise PlanError(f"素材范围超出可解码音频：{path.name}，需要 {count} 样本，实际得到 {len(audio)}")
    if not np.isfinite(audio).all():
        raise PlanError(f"素材包含 NaN/Infinity：{path.name}")
    return audio


def write_wav(ffmpeg, path, audio, rate):
    # Float WAV preserves unclamped stems, including an over-ceiling stem used for diagnosis.
    ffmpeg_run([ffmpeg, "-v", "error", "-f", "f32le", "-ar", str(rate), "-ac", "2",
                "-i", "pipe:0", "-c:a", "pcm_f32le", "-n", str(path)],
               np.ascontiguousarray(audio, dtype="<f4").tobytes())


def fades(audio, fade_in, fade_out, rate, label):
    a = number(fade_in, f"{label}.fade_in", 0)
    b = number(fade_out, f"{label}.fade_out", 0)
    ni, no = samples(a, rate), samples(b, rate)
    if ni + no > len(audio):
        raise PlanError(f"{label} 的淡入/淡出总长度超过素材长度")
    if ni:
        audio[:ni] *= np.linspace(0, 1, ni)[:, None]
    if no:
        audio[-no:] *= np.linspace(1, 0, no)[:, None]
    return audio


def rms_peak(audio, rate):
    window = min(samples(0.020, rate), len(audio))
    power = np.mean(audio ** 2, axis=1)
    sums = np.concatenate(([0.0], np.cumsum(power)))
    values = (sums[window:] - sums[:-window]) / window
    index = int(np.argmax(values))
    return (index + window / 2) / rate, float(np.sqrt(max(0.0, values[index])))


def stats(audio):
    # Quantize exactly as written, except an unrepresentable value must stay finite
    # in the diagnostic report and may never be serialized as Infinity.
    representable = bool(np.isfinite(audio).all() and np.max(np.abs(audio)) <= np.finfo(np.float32).max)
    data = audio.astype(np.float32) if representable else audio
    peak = float(np.max(np.abs(data))) if data.size else 0.0
    rms = float(np.sqrt(np.mean(data.astype(np.float64) ** 2))) if data.size else 0.0
    return {"peak": peak, "peak_dbfs": 20 * math.log10(peak) if peak else None,
            "rms": rms, "rms_dbfs": 20 * math.log10(rms) if rms else None,
            "samples_at_or_above_unity": int(np.count_nonzero(np.abs(data) >= 1)),
            "finite": representable}


def prepare_track(item, label, kind, root, rate, total_seconds, total_samples, rounding, ffmpeg):
    if not isinstance(item, dict):
        raise PlanError(f"{label} 必须是对象")
    common = {"id", "path", "media_start", "duration", "gain_db", "fade_in", "fade_out"}
    allowed = common | ({"highpass_hz", "speech_notch_db", "rise"} if kind == "music"
                        else {"start", "impact_time", "peak_dbfs"} if kind == "sfx" else {"start"})
    unknown = set(item) - allowed
    if unknown:
        raise PlanError(f"{label} 包含不支持的字段：{', '.join(sorted(unknown))}")
    path = source_path(item.get("path"), root, label)
    length = number(item.get("duration"), f"{label}.duration", 0)
    if length <= 0 or samples(length, rate) <= 0:
        raise PlanError(f"{label}.duration 必须大于0且至少一个样本")
    media_start = number(item.get("media_start", 0), f"{label}.media_start", 0)
    filters = []
    if kind == "music":
        hp = number(item.get("highpass_hz", 0), f"{label}.highpass_hz", 0, rate / 2 - 1)
        notch = number(item.get("speech_notch_db", 0), f"{label}.speech_notch_db", -60, 0)
        if hp:
            filters.append(f"highpass=f={hp:.12g}")
        if notch:
            filters.append(f"equalizer=f=1800:t=q:w=0.65:g={notch:.12g}")
    audio = read_clip(ffmpeg, path, media_start, length, rate, filters)
    fades(audio, item.get("fade_in", 0), item.get("fade_out", 0), rate, label)
    normalization = 1.0
    if "peak_dbfs" in item:
        if kind != "sfx":
            raise PlanError(f"{label}.peak_dbfs 仅用于 SFX；对白与音乐请显式设置 gain_db")
        target = gain(item["peak_dbfs"], f"{label}.peak_dbfs")
        peak = float(np.max(np.abs(audio)))
        if peak == 0:
            raise PlanError(f"{label} 是静音，无法执行峰值归一化")
        normalization = target / peak
        audio *= normalization
    base_db = number(item.get("gain_db", 0), f"{label}.gain_db", -240, 120)
    audio *= gain(base_db, f"{label}.gain_db")
    if kind == "music":
        start = 0.0
        if "start" in item or "impact_time" in item:
            raise PlanError("music 从时间线0开始；不要将它切成逐字断续的事件")
        rise = item.get("rise")
        if rise is not None:
            if not isinstance(rise, dict):
                raise PlanError("music.rise 只接受一个平滑渐强对象")
            if set(rise) - {"start", "end", "to_db"}:
                raise PlanError("music.rise 仅支持 start、end、to_db")
            a = number(rise.get("start"), "music.rise.start", 0)
            b = number(rise.get("end"), "music.rise.end", 0)
            to_db = number(rise.get("to_db"), "music.rise.to_db", -240, 120)
            if b <= a or b > length or to_db < base_db:
                raise PlanError("music.rise 需 end>start、end不超出音乐长度且to_db不低于gain_db")
            t = np.arange(len(audio)) / rate
            phase = np.clip((t - a) / (b - a), 0, 1)
            extra_db = (to_db - base_db) * (0.5 - 0.5 * np.cos(np.pi * phase))
            audio *= 10 ** (extra_db[:, None] / 20)
    else:
        has_start, has_impact = "start" in item, "impact_time" in item
        if kind == "sfx" and has_start == has_impact:
            raise PlanError(f"{label} 必须且只能设置 start 或 impact_time 之一")
        if kind == "dialogue" and (not has_start or has_impact):
            raise PlanError(f"{label} 必须设置 start；对白不使用 impact_time")
        if has_impact:
            desired = number(item["impact_time"], f"{label}.impact_time", 0)
            offset, rms = rms_peak(audio, rate)
            if rms == 0:
                raise PlanError(f"{label} 是静音，无法按RMS峰值定位impact_time")
            start = desired - offset
            if start < 0:
                raise PlanError(f"{label} 按RMS峰值对齐后起点为负，请延后impact_time或裁去前导")
        else:
            start = number(item["start"], f"{label}.start", 0)
    if start + length > total_seconds + 1e-9:
        raise PlanError(f"{label} 超出时间线：{start:.6f}+{length:.6f}>{total_seconds:.6f}秒")
    quantized = math.floor(start * 1000 + 0.5) / 1000 if rounding == "millisecond" else start
    first = samples(quantized, rate)
    if first + len(audio) > total_samples:
        raise PlanError(f"{label} 量化后的事件末尾超出时间线，请调整duration或起点")
    if not np.isfinite(audio).all():
        raise PlanError(f"{label} 处理后产生非有限样本")
    offset, peak_rms = rms_peak(audio, rate)
    metadata = {"id": item.get("id", label), "kind": kind, "path": str(path),
                "media_start": media_start, "duration": len(audio) / rate,
                "requested_start": start, "actual_start": first / rate,
                "start_sample": first, "quantization_error_seconds": first / rate - start,
                "gain_db": base_db, "normalization_gain": normalization,
                "rms_peak_offset": offset, "actual_rms_peak_time": first / rate + offset,
                "rms_peak": peak_rms, **stats(audio)}
    if "impact_time" in item:
        metadata["requested_impact_time"] = item["impact_time"]
        metadata["impact_error_seconds"] = metadata["actual_rms_peak_time"] - item["impact_time"]
    if kind == "music":
        metadata["rise"] = item.get("rise")
        metadata["body_gain_policy"] = "fixed_gain_no_speech_ducking"
    return first, audio, metadata


def render(plan_path, output, ffmpeg="ffmpeg"):
    plan_path = Path(plan_path).expanduser().resolve()
    if not plan_path.is_file():
        raise PlanError(f"找不到计划文件：{plan_path}")
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeError) as exc:
        raise PlanError(f"计划不是有效UTF-8 JSON：{exc}") from exc
    if not isinstance(plan, dict):
        raise PlanError("计划顶层必须是对象")
    allowed = {"duration", "sample_rate", "delay_rounding", "dialogue", "music", "sfx"}
    unknown = set(plan) - allowed
    if unknown:
        raise PlanError(
            f"计划顶层包含不支持的字段：{', '.join(sorted(unknown))}；"
            "允许字段为 duration、sample_rate、delay_rounding、dialogue、music、sfx"
        )
    duration = number(plan.get("duration"), "duration", 0)
    if duration <= 0:
        raise PlanError("duration 必须大于0")
    rate = plan.get("sample_rate", 48000)
    if isinstance(rate, bool) or not isinstance(rate, int) or not 8000 <= rate <= 192000:
        raise PlanError("sample_rate 必须是8000–192000范围内的整数")
    rounding = plan.get("delay_rounding", "sample")
    if rounding not in ("sample", "millisecond"):
        raise PlanError("delay_rounding 只能为 sample 或 millisecond")
    for key in ("dialogue", "sfx"):
        if not isinstance(plan.get(key, []), list):
            raise PlanError(f"{key} 必须是列表")
    output = Path(output).expanduser()
    if not output.is_absolute():
        output = plan_path.parent / output
    output = safe_output(output)
    if not shutil.which(ffmpeg):
        raise PlanError(f"找不到 ffmpeg 可执行程序：{ffmpeg}")
    n = samples(duration, rate)
    if n <= 0:
        raise PlanError("时间线至少需要一个样本")
    tracks = []
    for index, item in enumerate(plan.get("dialogue", [])):
        tracks.append(prepare_track(item, f"dialogue[{index}]", "dialogue", plan_path.parent,
                                    rate, duration, n, rounding, ffmpeg))
    if plan.get("music") is not None:
        music = plan["music"]
        if not isinstance(music, dict):
            raise PlanError("music 必须为对象或null")
        music = {"duration": duration, **music}
        tracks.append(prepare_track(music, "music", "music", plan_path.parent,
                                    rate, duration, n, rounding, ffmpeg))
    for index, item in enumerate(plan.get("sfx", [])):
        tracks.append(prepare_track(item, f"sfx[{index}]", "sfx", plan_path.parent,
                                    rate, duration, n, rounding, ffmpeg))
    if not tracks:
        raise PlanError("计划至少需要一条对白、音乐或音效")
    stems = {key: np.zeros((n, 2), dtype=np.float64) for key in ("dialogue", "music", "sfx")}
    for first, audio, meta in tracks:
        stems[meta["kind"]][first:first + len(audio)] += audio
    master = sum(stems.values())
    if any(not stats(value)["finite"] for value in stems.values()):
        raise PlanError("分轨超过32位浮点WAV的有限范围，请降低增益")
    master_stats = stats(master)
    report = {"schema_version": 1, "plan": str(plan_path), "sample_rate": rate,
              "duration_requested": duration, "duration_rendered": n / rate, "samples": n,
              "delay_rounding": rounding, "time_rounding_policy": "round_half_up_nonnegative",
              "music_policy": "one_continuous_source_fixed_gain_with_optional_smooth_rise",
              "tracks": [track[2] for track in tracks],
              "stems": {key: stats(value) for key, value in stems.items()},
              "master": master_stats, "normalization_or_limiter_applied": False,
              "subjective_listening": "not_run"}
    refused = not master_stats["finite"] or master_stats["peak"] >= 1
    report["status"] = "clipping_refused" if refused else "rendered"
    report["master_written"] = not refused
    report["outputs"] = {key: str(output / f"{key}.wav") for key in stems}
    report["outputs"]["master"] = None if refused else str(output / "master.wav")
    report["outputs"]["report"] = str(output / "report.json")
    output.mkdir(parents=True, exist_ok=False)
    for key, audio in stems.items():
        write_wav(ffmpeg, output / f"{key}.wav", audio, rate)
    if not refused:
        write_wav(ffmpeg, output / "master.wav", master, rate)
    (output / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path, help="本地JSON计划；素材相对该文件解析")
    parser.add_argument("--out", required=True, type=Path, help="不存在的新输出目录；相对路径以计划文件目录解析")
    parser.add_argument("--ffmpeg", default="ffmpeg", help="ffmpeg路径或可执行名")
    args = parser.parse_args()
    try:
        report = render(args.plan, args.out, args.ffmpeg)
    except (PlanError, OSError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    print(json.dumps({"status": report["status"], "master_written": report["master_written"],
                      "report": report["outputs"]["report"],
                      "master_peak_dbfs": report["master"]["peak_dbfs"]}, ensure_ascii=False))
    if report["status"] == "clipping_refused":
        print("错误：主混音峰值达到或超过0dBFS；已保留分轨和报告，未写master.wav。请调整计划增益后用新目录重试。", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
