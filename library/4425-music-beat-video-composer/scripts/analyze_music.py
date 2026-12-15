from __future__ import annotations

import argparse
import os
import subprocess
import re
import tempfile
import wave
from pathlib import Path
from typing import Any

from common import (
    configure_runtime_environment,
    ffprobe_duration,
    gpu_unavailable_message,
    is_macos,
    json_dump,
    require_cpu_approval,
    sha256_file,
    which,
)

# Configure caches/Numba before All-In-One-Infer can lazily import librosa.
# This is intentionally done here as well as in mvc.py so direct invocation of
# analyze_music.py cannot regress into the Windows read-only __pycache__ hang.
configure_runtime_environment()


def _mps_available(torch_module) -> bool:
    backend = getattr(torch_module.backends, "mps", None)
    return bool(backend is not None and getattr(backend, "is_available", lambda: False)())


def pick_device(requested: str, allow_cpu: bool = False) -> str:
    import torch

    value = requested.strip().lower()
    if value in {"", "auto", "none", "gpu"}:
        # ROCm PyTorch intentionally exposes the torch.cuda API too; this covers NVIDIA CUDA and AMD ROCm.
        if torch.cuda.is_available():
            return "cuda"
        if _mps_available(torch):
            return "mps"
        raise RuntimeError(gpu_unavailable_message())
    if value.startswith("cuda"):
        if not torch.cuda.is_available():
            raise RuntimeError(gpu_unavailable_message())
        return value
    if value == "mps":
        if not _mps_available(torch):
            raise RuntimeError(gpu_unavailable_message() + "\nMPS was requested, but PyTorch cannot use the Apple Silicon GPU.")
        return "mps"
    if value == "cpu":
        require_cpu_approval(allow_cpu)
        return "cpu"
    raise RuntimeError(
        f"Unsupported device {requested!r}. Use auto/gpu/mps by default, or CPU only after explicit user approval "
        "via --allow-cpu."
    )


def detect_leading_silence(source: Path, noise_db: float = -50.0, min_silence: float = 0.25) -> float:
    """Return seconds to trim when FFmpeg detects silence beginning at t=0."""
    exe = which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH")
    cmd = [
        exe, "-hide_banner", "-nostdin", "-i", str(source), "-af",
        f"silencedetect=noise={noise_db}dB:d={min_silence}", "-f", "null", "-",
    ]
    cp = subprocess.run(
        cmd, text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    text = cp.stderr or ""
    starts = [float(x) for x in re.findall(r"silence_start:\s*([0-9.+-]+)", text)]
    ends = [float(x) for x in re.findall(r"silence_end:\s*([0-9.+-]+)", text)]
    if not starts or starts[0] > 0.05 or not ends:
        return 0.0
    silence_end = max(0.0, ends[0])
    if silence_end < min_silence:
        return 0.0
    # Keep a tiny pre-roll so a transient at the first audible sample is not clipped.
    return max(0.0, silence_end - 0.03)


def preprocess_audio(
    source: Path,
    target: Path,
    noise_db: float = -50.0,
    min_silence: float = 0.25,
) -> dict[str, float | bool]:
    exe = which("ffmpeg")
    if not exe:
        raise RuntimeError("ffmpeg not found on PATH")
    target.parent.mkdir(parents=True, exist_ok=True)
    source_duration = ffprobe_duration(source)
    trim_start = detect_leading_silence(source, noise_db=noise_db, min_silence=min_silence)
    if trim_start >= max(0.0, source_duration - 0.10):
        raise RuntimeError("The input audio appears to be almost entirely silent; refusing to trim the whole track.")

    cmd = [exe, "-hide_banner", "-loglevel", "error", "-nostdin", "-y", "-i", str(source), "-vn"]
    if trim_start > 0:
        cmd += ["-af", f"atrim=start={trim_start:.6f},asetpts=PTS-STARTPTS"]
    cmd += ["-ar", "44100", "-ac", "2", "-c:a", "pcm_s16le", str(target)]
    cp = subprocess.run(cmd)
    if cp.returncode != 0:
        raise RuntimeError(f"FFmpeg could not preprocess the input audio: exit code {cp.returncode}")
    processed_duration = ffprobe_duration(target)
    return {
        "trimmed": bool(trim_start > 0),
        "trimmed_leading_silence_seconds": round(trim_start, 6),
        "source_duration": round(source_duration, 6),
        "processed_duration": round(processed_duration, 6),
        "silence_noise_db": float(noise_db),
        "silence_min_duration": float(min_silence),
    }


def rms_energy_analysis(wav_path: Path, bucket_seconds: float = 0.25) -> tuple[list[dict[str, float]], list[dict[str, Any]]]:
    import numpy as np

    values: list[float] = []
    centers: list[float] = []
    with wave.open(str(wav_path), "rb") as wf:
        channels = wf.getnchannels()
        sample_width = wf.getsampwidth()
        sample_rate = wf.getframerate()
        if sample_width != 2:
            raise RuntimeError(f"Expected 16-bit PCM WAV, got sample width {sample_width}")
        frames_per_bucket = max(1, int(round(sample_rate * bucket_seconds)))
        frame_index = 0
        while True:
            raw = wf.readframes(frames_per_bucket)
            if not raw:
                break
            samples = np.frombuffer(raw, dtype="<i2").astype(np.float32)
            if channels > 1:
                usable = (samples.size // channels) * channels
                samples = samples[:usable].reshape(-1, channels).mean(axis=1)
            samples /= 32768.0
            rms = float(np.sqrt(np.mean(samples * samples))) if samples.size else 0.0
            actual_frames = samples.size
            center = (frame_index + actual_frames / 2.0) / sample_rate
            values.append(rms)
            centers.append(center)
            frame_index += actual_frames

    if not values:
        return [], []

    arr = np.asarray(values, dtype=float)
    db = 20.0 * np.log10(np.maximum(arr, 1e-8))
    lo = float(np.percentile(db, 10))
    hi = float(np.percentile(db, 95))
    if hi - lo < 3.0:
        norm = np.full_like(db, 0.5, dtype=float)
    else:
        norm = np.clip((db - lo) / (hi - lo), 0.0, 1.0)
    points = [
        {"time": round(float(t), 4), "value": round(float(v), 5)}
        for t, v in zip(centers, norm)
    ]

    def label(v: float) -> str:
        if v < 0.28:
            return "low"
        if v < 0.58:
            return "medium"
        if v < 0.82:
            return "high"
        return "very_high"

    zones: list[dict[str, Any]] = []
    current = label(float(norm[0]))
    start = 0.0
    vals = [float(norm[0])]
    for i in range(1, len(points)):
        lab = label(float(norm[i]))
        boundary = max(0.0, float(points[i]["time"]) - bucket_seconds / 2.0)
        if lab != current and boundary - start >= 0.75:
            zones.append(
                {
                    "start": round(start, 4),
                    "end": round(boundary, 4),
                    "energy": current,
                    "mean": round(sum(vals) / len(vals), 5),
                }
            )
            start = boundary
            current = lab
            vals = [float(norm[i])]
        else:
            vals.append(float(norm[i]))
    end = float(points[-1]["time"]) + bucket_seconds / 2.0
    zones.append(
        {
            "start": round(start, 4),
            "end": round(end, 4),
            "energy": current,
            "mean": round(sum(vals) / len(vals), 5),
        }
    )
    return points, zones


def all_in_one_analysis(audio: Path, device: str, model: str, multiprocess: bool) -> tuple[dict[str, Any], str]:
    import allin1_infer

    version = str(getattr(allin1_infer, "__version__", "unknown"))
    result = allin1_infer.analyze(
        str(audio),
        model=model,
        device=device,
        keep_byproducts=False,
        multiprocess=multiprocess,
    )
    if isinstance(result, list):
        if len(result) != 1:
            raise RuntimeError(f"Expected one analysis result, got {len(result)}")
        result = result[0]

    segments_value = getattr(result, "segments", None)
    segments = []
    for seg in ([] if segments_value is None else list(segments_value)):
        segments.append(
            {
                "start": float(getattr(seg, "start")),
                "end": float(getattr(seg, "end")),
                "label": str(getattr(seg, "label")),
            }
        )
    beats_value = getattr(result, "beats", None)
    downbeats_value = getattr(result, "downbeats", None)
    positions_value = getattr(result, "beat_positions", None)
    payload = {
        "bpm": float(getattr(result, "bpm")) if getattr(result, "bpm", None) is not None else None,
        "beats": [float(x) for x in ([] if beats_value is None else list(beats_value))],
        "downbeats": [float(x) for x in ([] if downbeats_value is None else list(downbeats_value))],
        "beat_positions": [int(x) for x in ([] if positions_value is None else list(positions_value))],
        "segments": segments,
    }
    return payload, version


def nearest_energy(points: list[dict[str, float]], t: float) -> float:
    if not points:
        return 0.5
    idx = min(range(len(points)), key=lambda i: abs(float(points[i]["time"]) - t))
    return float(points[idx]["value"])


def resolve_multiprocess(mode: str) -> bool:
    if mode == "on":
        return True
    if mode == "off":
        return False
    # macOS uses the spawn start method and MPS has narrower multiprocessing support;
    # default to single-process there unless the user explicitly opts in.
    return (not is_macos()) and os.name != "nt"


def analyze(
    audio_path: str | Path,
    out_path: str | Path,
    device_request: str = "gpu",
    model: str = "harmonix-all",
    multiprocess_mode: str = "auto",
    allow_cpu: bool = False,
    processed_audio_path: str | Path | None = None,
    silence_noise_db: float = -50.0,
    silence_min_duration: float = 0.25,
) -> dict[str, Any]:
    source_audio = Path(audio_path).expanduser().resolve()
    if not source_audio.is_file():
        raise FileNotFoundError(source_audio)
    device = pick_device(device_request, allow_cpu=allow_cpu)
    multiprocess = resolve_multiprocess(multiprocess_mode)
    out = Path(out_path).expanduser().resolve()
    if processed_audio_path is None:
        processed = out.parent / f"{out.stem}.processed.wav"
    else:
        processed = Path(processed_audio_path).expanduser().resolve()

    preprocessing = preprocess_audio(
        source_audio, processed, noise_db=silence_noise_db, min_silence=silence_min_duration
    )
    duration = float(preprocessing["processed_duration"])
    result, version = all_in_one_analysis(processed, device, model, multiprocess)
    energy_points, energy_zones = rms_energy_analysis(processed)

    beats = [round(x, 5) for x in result["beats"] if 0 <= x <= duration + 0.10]
    downbeats = [round(x, 5) for x in result["downbeats"] if 0 <= x <= duration + 0.10]
    beat_positions = list(result["beat_positions"])
    if len(beat_positions) != len(result["beats"]):
        beat_positions = []
    elif len(beats) != len(result["beats"]):
        pairs = [
            (float(t), int(p))
            for t, p in zip(result["beats"], beat_positions)
            if 0 <= float(t) <= duration + 0.10
        ]
        beat_positions = [p for _, p in pairs]

    sections = []
    for seg in result["segments"]:
        start = min(max(float(seg["start"]), 0.0), duration)
        end = min(max(float(seg["end"]), start), duration)
        if end > start:
            sections.append({"start": round(start, 5), "end": round(end, 5), "label": str(seg["label"])})

    profile = {
        "schema_version": 4,
        "source_audio": str(source_audio),
        "source_audio_hash": sha256_file(source_audio),
        # The processed WAV is the canonical edit time base and final render audio.
        "audio": str(processed),
        "audio_hash": sha256_file(processed),
        "duration": round(duration, 5),
        "preprocessing": preprocessing,
        "device": device,
        "gpu_backend": (
            "mps" if device == "mps"
            else "rocm" if device.startswith("cuda") and _torch_uses_rocm()
            else "cuda" if device.startswith("cuda")
            else None
        ),
        "mps_available": bool(_torch_mps_available()),
        "cpu_user_approved": bool(device == "cpu" and allow_cpu),
        "multiprocess": multiprocess,
        "analysis_audio": {"format": "pcm_s16le", "sample_rate": 44100, "channels": 2},
        "model_backend": {"name": "all-in-one-infer", "version": version, "model": model},
        "bpm": round(float(result["bpm"]), 5) if result["bpm"] is not None else None,
        "beats": beats,
        "downbeats": downbeats,
        "beat_positions": beat_positions,
        "sections": sections,
        "energy_backend": "pcm-rms",
        "energy_curve": energy_points,
        "energy_zones": energy_zones,
    }
    json_dump(out, profile)
    return profile


def _torch_uses_rocm() -> bool:
    try:
        import torch
        return bool(getattr(torch.version, "hip", None))
    except Exception:
        return False


def _torch_mps_available() -> bool:
    try:
        import torch
        return _mps_available(torch)
    except Exception:
        return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Preprocess audio and analyze it with All-In-One-Infer only")
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--processed-audio", default=None, help="Persistent normalized/leading-silence-trimmed WAV path")
    ap.add_argument("--device", choices=["gpu", "cuda", "mps", "cpu", "auto"], default="gpu")
    ap.add_argument("--model", default="harmonix-all")
    ap.add_argument("--multiprocess", choices=["auto", "on", "off"], default="auto")
    ap.add_argument("--silence-noise-db", type=float, default=-50.0)
    ap.add_argument("--silence-min-duration", type=float, default=0.25)
    ap.add_argument(
        "--allow-cpu",
        action="store_true",
        help="Required when the user explicitly chose CPU mode.",
    )
    args = ap.parse_args()
    profile = analyze(
        args.audio, args.out, args.device, args.model, args.multiprocess, args.allow_cpu,
        args.processed_audio, args.silence_noise_db, args.silence_min_duration
    )
    trimmed = float(profile.get("preprocessing", {}).get("trimmed_leading_silence_seconds", 0.0))
    print(
        f"Wrote {args.out}: {len(profile['beats'])} beats, "
        f"{len(profile['downbeats'])} downbeats, {len(profile['sections'])} sections, "
        f"BPM={profile['bpm']}, leading_silence_trimmed={trimmed:.3f}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
