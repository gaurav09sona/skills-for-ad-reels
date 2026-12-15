from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from common import CPU_SLOW_WARNING, configure_runtime_environment, json_dump, offline_only, offline_root, platform_summary, resolved_path_settings, runtime_marker, runtime_root, venv_python, which


def version_line(exe: str, arg: str = "--version") -> str | None:
    try:
        cp = subprocess.run([exe, arg], text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=15)
        return (cp.stdout or "").splitlines()[0] if cp.stdout else None
    except Exception:
        return None


def python_compatible() -> bool:
    return (3, 11) <= sys.version_info[:2] <= (3, 14)


def ffmpeg_has_libx264(exe: str | None) -> bool | None:
    if not exe:
        return None
    try:
        cp = subprocess.run(
            [exe, "-hide_banner", "-encoders"],
            text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=20,
        )
        return "libx264" in (cp.stdout or "")
    except Exception:
        return None


def nvidia_probe() -> dict:
    exe = which("nvidia-smi")
    if not exe:
        return {"available": False, "path": None, "reason": "nvidia-smi not found on PATH"}
    cp = subprocess.run(
        [exe, "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader,nounits"],
        text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20,
    )
    rows = [line.strip() for line in cp.stdout.splitlines() if line.strip()]
    if cp.returncode != 0 or not rows:
        return {"available": False, "path": exe, "reason": (cp.stderr or cp.stdout or f"exit {cp.returncode}").strip()}
    gpus = []
    for row in rows:
        parts = [x.strip() for x in row.split(",")]
        gpus.append({"name": parts[0], "driver_version": parts[1] if len(parts)>1 else None, "memory_mib": parts[2] if len(parts)>2 else None})
    return {"available": True, "path": exe, "gpus": gpus}


def windows_video_adapters() -> list[str]:
    if os.name != "nt":
        return []
    ps = which("powershell") or which("powershell.exe")
    if not ps:
        return []
    cp = subprocess.run(
        [ps, "-NoProfile", "-Command", "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"],
        text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    return [line.strip() for line in cp.stdout.splitlines() if line.strip()] if cp.returncode == 0 else []


def runtime_probe(py: Path) -> dict:
    if not py.exists():
        return {"exists": False}
    code = r'''
import json, os, sys
mods={}
for name in ["torch","torchaudio","numpy","scipy","soundfile","allin1_infer"]:
    try:
        m=__import__(name); mods[name]=getattr(m,"__version__","installed")
    except Exception:
        mods[name]=None
out={"exists":True,"modules":mods,"python_version":sys.version.split()[0],"python_compatible":bool((3,11) <= sys.version_info[:2] <= (3,14)),"numba_disable_jit":os.environ.get("NUMBA_DISABLE_JIT"),"numba_cache_dir":os.environ.get("NUMBA_CACHE_DIR")}
try:
    import librosa
    converted = librosa.frames_to_time([500,1200], sr=44100, hop_length=441)
    out["librosa_frames_to_time_ok"] = [float(x) for x in converted]
except Exception as e:
    out["librosa_probe_error"] = str(e)
try:
    import torch
    out["gpu_available"]=bool(torch.cuda.is_available())
    out["gpu_device_count"]=torch.cuda.device_count() if torch.cuda.is_available() else 0
    out["cuda_runtime"]=getattr(torch.version,"cuda",None)
    out["hip_runtime"]=getattr(torch.version,"hip",None)
    mps_backend=getattr(torch.backends,"mps",None)
    out["mps_built"]=bool(mps_backend is not None and getattr(mps_backend,"is_built",lambda: False)())
    out["mps_available"]=bool(mps_backend is not None and getattr(mps_backend,"is_available",lambda: False)())
    if out["hip_runtime"]:
        out["gpu_backend"]="rocm"
    elif out["cuda_runtime"] and out["gpu_available"]:
        out["gpu_backend"]="cuda"
    elif out["mps_available"]:
        out["gpu_backend"]="mps"
    else:
        out["gpu_backend"]=None
    out["gpu_device_name"]=torch.cuda.get_device_name(0) if torch.cuda.is_available() else ("Apple Silicon MPS" if out["mps_available"] else None)
except Exception as e:
    out["gpu_probe_error"]=str(e)
print(json.dumps(out))
'''
    try:
        cp = subprocess.run(
            [str(py), "-c", code],
            text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60,
        )
    except subprocess.TimeoutExpired:
        return {
            "exists": True,
            "probe_error": "runtime probe timed out after 60s; on Windows verify NUMBA_DISABLE_JIT=1 and a writable NUMBA_CACHE_DIR",
            "numba_guard_timeout": True,
        }
    if cp.returncode != 0:
        return {"exists": True, "probe_error": cp.stderr.strip()}
    return json.loads(cp.stdout.strip().splitlines()[-1])


def free_space(path: Path) -> dict:
    try:
        usage = shutil.disk_usage(path)
        gib = 1024 ** 3
        return {"path": str(path), "free_gib": round(usage.free / gib, 2), "total_gib": round(usage.total / gib, 2)}
    except Exception as exc:
        return {"path": str(path), "error": str(exc)}


def build_report() -> dict:
    root = runtime_root()
    py = venv_python(root)
    ffmpeg = which("ffmpeg")
    ffprobe = which("ffprobe")
    uv = which("uv")
    marker = None
    mp = runtime_marker(root)
    if mp.exists():
        try:
            marker = json.loads(mp.read_text(encoding="utf-8"))
        except Exception as exc:
            marker = {"error": str(exc)}
    probe = runtime_probe(py)
    modules = probe.get("modules", {}) if isinstance(probe, dict) else {}
    model_ready = bool(modules.get("allin1_infer"))
    librosa_ready = bool(isinstance(probe, dict) and probe.get("librosa_frames_to_time_ok"))
    gpu_ready = bool(isinstance(probe, dict) and (probe.get("gpu_available") or probe.get("mps_available")))
    gpu_backend = probe.get("gpu_backend") if isinstance(probe, dict) else None
    adapters = windows_video_adapters()
    amd_adapters = [x for x in adapters if "amd" in x.lower() or "radeon" in x.lower()]
    nvidia = nvidia_probe()
    libx264 = ffmpeg_has_libx264(ffmpeg)
    ready_for_render = bool(ffmpeg and ffprobe and libx264 is not False)
    ready_for_analysis = bool(ready_for_render and py.exists() and model_ready and librosa_ready)
    gpu_ready_for_analysis = bool(ready_for_analysis and gpu_ready)
    cpu_approved = bool(isinstance(marker, dict) and marker.get("cpu_user_approved"))
    requires_cpu_consent = bool(ready_for_analysis and not gpu_ready and not cpu_approved)

    next_steps: list[str] = []
    if isinstance(probe, dict) and probe.get("exists") and "python_compatible" in probe:
        runtime_python_compatible = bool(probe.get("python_compatible"))
        runtime_python_version = probe.get("python_version") or sys.version.split()[0]
    else:
        runtime_python_compatible = python_compatible()
        runtime_python_version = sys.version.split()[0]
    if not runtime_python_compatible:
        next_steps.append(
            f"Python {runtime_python_version} is not in the supported 3.11-3.14 range for the analysis runtime. "
            "Install Python 3.12 (e.g. `uv python install 3.12`) and rerun with that interpreter."
        )
    if not ffmpeg or not ffprobe:
        next_steps.append(
            "Install FFmpeg/ffprobe: Windows `winget install Gyan.FFmpeg`; macOS `brew install ffmpeg`; "
            "Debian/Ubuntu `sudo apt install ffmpeg`; Arch `sudo pacman -S ffmpeg`. "
            "Alternatively point MVC_FFMPEG_BIN_DIR at a directory containing both binaries."
        )
    if libx264 is False:
        next_steps.append("FFmpeg is missing the libx264 encoder. Install a full FFmpeg build or set MVC_FFMPEG_BIN_DIR to one.")
    if not py.exists():
        next_steps.append(
            "Analysis runtime is not installed. Ask the user to choose GPU/MPS or CPU, then run "
            "`python3 scripts/mvc.py bootstrap --accelerator gpu|mps|cpu` "
            "(CPU additionally requires --allow-cpu and explicit user consent)."
        )
    if ready_for_analysis and not gpu_ready and not cpu_approved:
        next_steps.append("No GPU/MPS is available; ask the user before switching to CPU, then rebuild with --accelerator cpu --allow-cpu.")
    if not next_steps:
        next_steps.append("Environment looks ready; reuse the recorded runtime and compute mode.")

    notes = [
        "All-In-One-Infer harmonix-all is the only learned music-analysis model in this skill.",
        "A fresh setup requires an explicit CPU, GPU, or Apple Silicon MPS choice; do not auto-select before asking the user.",
        "The analysis runtime is isolated under the per-user cache directory; system Python and system packages are never modified.",
        "On Windows, NUMBA_DISABLE_JIT=1 prevents the known librosa/Numba read-only cache deadlock during All-In-One functional-structure postprocessing.",
    ]
    if isinstance(probe, dict) and probe.get("librosa_probe_error"):
        notes.append(f"librosa/Numba preflight failed: {probe.get('librosa_probe_error')}")
    if isinstance(probe, dict) and probe.get("numba_guard_timeout"):
        notes.append("librosa/Numba preflight timed out; do not start analysis until the Windows Numba guard is active.")
    if gpu_ready_for_analysis:
        detail = probe.get("gpu_device_name") or probe.get("gpu_backend") or "unknown GPU backend"
        notes.append(f"Accelerated analysis is ready via {gpu_backend or 'unknown GPU backend'}: {detail}.")
    elif ready_for_analysis:
        notes += [CPU_SLOW_WARNING, "If the runtime marker records approved CPU mode, continue on CPU without asking again; otherwise ask first."]
    else:
        notes.append("No analysis runtime is ready. Ask the user CPU vs GPU/MPS, then bootstrap with --accelerator cpu --allow-cpu, --accelerator gpu, or --accelerator mps on Apple Silicon.")

    return {
        "platform": platform_summary(),
        "python": {
            "version": sys.version.split()[0],
            "executable": sys.executable,
            "compatible_for_runtime": runtime_python_compatible,
            "runtime_version": runtime_python_version,
        },
        "tools": {
            "ffmpeg": {"path": ffmpeg, "version": version_line(ffmpeg, "-version") if ffmpeg else None, "libx264": libx264},
            "ffprobe": {"path": ffprobe, "version": version_line(ffprobe, "-version") if ffprobe else None},
            "uv": {"path": uv, "version": version_line(uv) if uv else None},
            "nvidia": nvidia,
            "windows_video_adapters": adapters,
            "amd_adapters": amd_adapters,
        },
        "runtime": {"root": str(root), "python": str(py), "marker": marker, "probe": probe},
        "disk": free_space(root.parent if root.parent.exists() else Path.home()),
        "ready_for_render": ready_for_render,
        "ready_for_analysis": ready_for_analysis,
        "librosa_frames_to_time_ready": librosa_ready,
        "gpu_ready_for_analysis": gpu_ready_for_analysis,
        "gpu_backend": gpu_backend,
        "mps_available": bool(probe.get("mps_available")) if isinstance(probe, dict) else False,
        "mps_built": bool(probe.get("mps_built")) if isinstance(probe, dict) else False,
        "requires_cpu_consent": requires_cpu_consent,
        "cpu_user_approved": cpu_approved,
        "offline": {"root": str(offline_root()), "offline_only": offline_only()},
        "path_settings": resolved_path_settings(),
        "next_steps": next_steps,
        "notes": notes,
    }


def main() -> int:
    configure_runtime_environment()
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    args = ap.parse_args()
    report = build_report()
    if args.json:
        json_dump(args.json, report)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ready_for_render"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
