from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from common import (
    CPU_SLOW_WARNING,
    configure_runtime_environment,
    gpu_unavailable_message,
    is_macos,
    is_windows,
    json_dump,
    load_path_config,
    offline_only,
    offline_root,
    require_cpu_approval,
    runtime_marker,
    runtime_root,
    venv_python,
    which,
)

ALL_IN_ONE_VERSION = "3.1.0"
ALL_IN_ONE_PACKAGE = f"all-in-one-infer=={ALL_IN_ONE_VERSION}"
DEFAULT_NVIDIA_INDEX = "https://download.pytorch.org/whl/cu130"
DEFAULT_AMD_INDEX = "https://repo.amd.com/rocm/whl-multi-arch/"
AMD_TORCH = "torch[device-all]==2.12.0+rocm7.14.0"
AMD_TORCHVISION = "torchvision[device-all]==0.27.0+rocm7.14.0"
AMD_TORCHAUDIO = "torchaudio==2.11.0+rocm7.14.0"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def find_uv() -> str | None:
    return shutil.which("uv")


def current_python_compatible() -> bool:
    return (3, 11) <= sys.version_info[:2] <= (3, 14)


def _python_version(exe: str) -> str | None:
    try:
        cp = subprocess.run(
            [exe, "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"],
            text=True, encoding="utf-8", errors="replace",
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        )
    except OSError:
        return None
    if cp.returncode != 0:
        return None
    value = (cp.stdout or "").strip().splitlines()[-1] if (cp.stdout or "").strip() else ""
    return value if value in {"3.11", "3.12", "3.13", "3.14"} else None


def _configured_python() -> str | None:
    candidates = [os.environ.get("MVC_PYTHON_EXE"), str(load_path_config().get("python_executable") or "")]
    for raw in candidates:
        if not raw:
            continue
        exe = str(Path(raw).expanduser())
        if Path(exe).is_file() and _python_version(exe):
            return exe
    return None


def _uv_python() -> str | None:
    uv = find_uv()
    if not uv:
        return None
    for version in ("3.12", "3.11", "3.13", "3.14"):
        try:
            cp = subprocess.run(
                [uv, "python", "find", version],
                text=True, encoding="utf-8", errors="replace",
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            )
        except OSError:
            return None
        if cp.returncode == 0:
            exe = (cp.stdout or "").strip().splitlines()[-1] if (cp.stdout or "").strip() else ""
            if exe and Path(exe).is_file() and _python_version(exe):
                return exe
    return None


def _launcher_exe(prefix: list[str]) -> str | None:
    exe = shutil.which(prefix[0])
    if not exe:
        return None
    cp = subprocess.run(
        [exe, *prefix[1:], "-c", "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}'); print(sys.executable)"],
        text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    if cp.returncode != 0:
        return None
    lines = [line.strip() for line in (cp.stdout or "").splitlines() if line.strip()]
    if len(lines) < 2 or lines[-2] not in {"3.11", "3.12", "3.13", "3.14"}:
        return None
    return lines[-1]


def find_compatible_python() -> str | None:
    configured = _configured_python()
    if configured:
        return configured
    order = ["3.12", "3.11", "3.13", "3.14"] if is_macos() else ["3.11", "3.12", "3.13", "3.14"]
    candidates: list[list[str]] = []
    if is_windows():
        for ver in order:
            candidates.append(["py", f"-{ver}"])
        for name in [f"python{ver}" for ver in order] + ["python"]:
            candidates.append([name])
    else:
        for name in [f"python{ver}" for ver in order] + ["python3"]:
            candidates.append([name])
    for prefix in candidates:
        resolved = _launcher_exe(prefix)
        if resolved:
            return resolved
    uv_python = _uv_python()
    if uv_python:
        return uv_python
    if current_python_compatible():
        return sys.executable
    return None


def create_venv(root: Path, rebuild: bool, python_exe: str | None = None) -> Path:
    venv_dir = root / ".venv"
    if rebuild and venv_dir.exists():
        shutil.rmtree(venv_dir)
    py = venv_python(root)
    if py.exists():
        return py
    root.mkdir(parents=True, exist_ok=True)
    compatible = python_exe or find_compatible_python()
    if not compatible:
        raise RuntimeError(
            "Could not find Python 3.11-3.14 for the analysis runtime. "
            "Install one (recommended: `uv python install 3.12`, or use your OS package manager) "
            "and rerun bootstrap with --python <path> if it is not on PATH."
        )
    uv = find_uv()
    if uv:
        try:
            run([uv, "venv", "--python", compatible, str(venv_dir)])
            return venv_python(root)
        except subprocess.CalledProcessError:
            print("uv venv failed; falling back to python -m venv", file=sys.stderr)
    run([compatible, "-m", "venv", str(venv_dir)])
    return venv_python(root)


def pip_install(py: Path, args: list[str]) -> None:
    run([str(py), "-m", "pip", "install", "--disable-pip-version-check", *args])


def install_with_best_installer(py: Path, args: list[str], *, allow_uv: bool = True) -> None:
    uv = find_uv() if allow_uv else None
    if uv:
        run([uv, "pip", "install", "--python", str(py), *args])
    else:
        pip_install(py, args)


def nvidia_smi_probe() -> dict:
    exe = shutil.which("nvidia-smi")
    if not exe:
        return {"available": False, "reason": "nvidia-smi not found on PATH"}
    cp = subprocess.run(
        [exe, "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader,nounits"],
        text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    rows = [line.strip() for line in cp.stdout.splitlines() if line.strip()]
    if cp.returncode != 0 or not rows:
        return {"available": False, "path": exe, "reason": (cp.stderr or cp.stdout).strip()}
    return {"available": True, "path": exe, "gpus": [row.split(",", 1)[0].strip() for row in rows]}


def windows_video_adapters() -> list[str]:
    if not is_windows():
        return []
    powershell = shutil.which("powershell") or shutil.which("powershell.exe")
    if not powershell:
        return []
    script = "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name"
    cp = subprocess.run(
        [powershell, "-NoProfile", "-Command", script], text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    if cp.returncode != 0:
        return []
    return [line.strip() for line in cp.stdout.splitlines() if line.strip()]


def linux_amd_present() -> bool:
    if is_windows() or is_macos():
        return False
    if Path("/dev/kfd").exists():
        return True
    lspci = shutil.which("lspci")
    if lspci:
        cp = subprocess.run([lspci], text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE)
        return "amd" in cp.stdout.lower() or "advanced micro devices" in cp.stdout.lower()
    return False


def hardware_probe() -> dict:
    nvidia = nvidia_smi_probe()
    adapters = windows_video_adapters()
    amd_names = [x for x in adapters if "amd" in x.lower() or "radeon" in x.lower()]
    amd = bool(amd_names) or linux_amd_present()
    machine = platform.machine()
    return {
        "platform": platform.system(),
        "sys_platform": sys.platform,
        "machine": machine,
        "mps_candidate": bool(is_macos() and machine == "arm64"),
        "nvidia": nvidia,
        "windows_adapters": adapters,
        "amd_available": amd,
        "amd_names": amd_names,
    }


def choose_accelerator(requested: str, probe: dict, allow_cpu: bool) -> str:
    value = requested.lower()
    if is_macos():
        if value in {"gpu", "mps"}:
            if not probe.get("mps_candidate"):
                raise RuntimeError(
                    "Apple Silicon MPS requires an arm64 Mac. On Intel Macs, rerun with "
                    "--accelerator cpu --allow-cpu after the user explicitly agrees to CPU."
                )
            return "mps"
        if value in {"nvidia", "amd"}:
            raise RuntimeError(
                f"{value} is not available on macOS. Use --accelerator mps on Apple Silicon, "
                "or --accelerator cpu --allow-cpu after the user explicitly agrees to CPU."
            )
        if value == "cpu":
            require_cpu_approval(allow_cpu)
            return value
        raise ValueError(value)
    if value == "gpu":
        if probe["nvidia"].get("available"):
            return "nvidia"
        if probe.get("amd_available"):
            return "amd"
        raise RuntimeError(gpu_unavailable_message() + "\nNo NVIDIA/AMD GPU path was detected after the user selected GPU.")
    if value == "nvidia":
        if not probe["nvidia"].get("available"):
            raise RuntimeError(gpu_unavailable_message() + "\nRequested NVIDIA GPU, but nvidia-smi did not find one.")
        return value
    if value == "amd":
        if not probe.get("amd_available"):
            raise RuntimeError(gpu_unavailable_message() + "\nRequested AMD GPU, but no AMD/Radeon adapter was detected.")
        return value
    if value == "mps":
        raise RuntimeError("MPS is only available on Apple Silicon macOS. Use --accelerator gpu or --accelerator cpu.")
    if value == "cpu":
        require_cpu_approval(allow_cpu)
        return value
    raise ValueError(value)


def wheelhouse_for(accelerator: str) -> Path:
    return offline_root() / "wheelhouse" / accelerator


def offline_wheels_available(accelerator: str) -> bool:
    d = wheelhouse_for(accelerator)
    return d.is_dir() and any(d.glob("*.whl"))


def install_from_wheelhouse(py: Path, accelerator: str) -> None:
    wheelhouse = wheelhouse_for(accelerator)
    print(f"Using offline wheelhouse: {wheelhouse}", flush=True)
    if accelerator in {"cpu", "mps", "nvidia"}:
        reqs = ["torch>=2", "torchaudio>=2", ALL_IN_ONE_PACKAGE]
    elif accelerator == "amd":
        reqs = [AMD_TORCH, AMD_TORCHVISION, AMD_TORCHAUDIO, ALL_IN_ONE_PACKAGE]
    else:
        raise ValueError(accelerator)
    pip_install(py, ["--no-index", "--find-links", str(wheelhouse), *reqs])


def install_packages(py: Path, accelerator: str, nvidia_index: str, amd_index: str, allow_cpu: bool) -> None:
    if accelerator == "cpu":
        require_cpu_approval(allow_cpu)
        print(CPU_SLOW_WARNING, file=sys.stderr)

    if offline_wheels_available(accelerator):
        install_from_wheelhouse(py, accelerator)
        return

    if offline_only():
        raise RuntimeError(
            f"Offline wheelhouse is missing for '{accelerator}': {wheelhouse_for(accelerator)}. "
            "MVC_OFFLINE_ONLY=1 forbids network probing/downloads. "
            "Unset MVC_OFFLINE_ONLY or provision the wheelhouse."
        )

    print(
        f"No offline wheelhouse found for {accelerator}; a network install is required "
        "(torch + model packages can be several GB).",
        file=sys.stderr,
    )
    if not find_uv():
        pip_install(py, ["--upgrade", "pip", "setuptools", "wheel"])
    if is_macos() and accelerator in {"cpu", "mps"}:
        # macOS CPU/MPS support lives in the default PyPI wheels; do not use the CUDA-only indexes.
        install_with_best_installer(py, ["torch>=2", "torchaudio>=2"])
    elif accelerator == "cpu":
        install_with_best_installer(py, ["torch>=2", "torchaudio>=2", "--index-url", "https://download.pytorch.org/whl/cpu"])
    elif accelerator == "nvidia":
        install_with_best_installer(py, ["torch>=2", "torchaudio>=2", "--index-url", nvidia_index])
    elif accelerator == "amd":
        install_with_best_installer(py, [AMD_TORCH, AMD_TORCHVISION, AMD_TORCHAUDIO, "--index-url", amd_index])
    else:
        raise ValueError(accelerator)
    install_with_best_installer(py, [ALL_IN_ONE_PACKAGE])


def verify(py: Path) -> dict:
    code = (
        "import json,torch,torchaudio,numpy,scipy,allin1_infer;"
        "d={'torch':torch.__version__,'torchaudio':getattr(torchaudio,'__version__','unknown'),"
        "'numpy':numpy.__version__,'scipy':scipy.__version__,"
        "'all_in_one_infer':getattr(allin1_infer,'__version__','unknown'),"
        "'gpu_available':bool(torch.cuda.is_available()),"
        "'gpu_device_count':torch.cuda.device_count() if torch.cuda.is_available() else 0,"
        "'cuda_runtime':getattr(torch.version,'cuda',None),"
        "'hip_runtime':getattr(torch.version,'hip',None),"
        "'mps_built':bool(getattr(getattr(torch.backends,'mps',None),'is_built',lambda: False)()),"
        "'mps_available':bool(getattr(getattr(torch.backends,'mps',None),'is_available',lambda: False)()),"
        "'gpu_device_name':torch.cuda.get_device_name(0) if torch.cuda.is_available() else ('Apple Silicon MPS' if bool(getattr(getattr(torch.backends,'mps',None),'is_available',lambda: False)()) else None)};"
        "print(json.dumps(d))"
    )
    cp = subprocess.run([str(py), "-c", code], text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if cp.returncode != 0:
        raise RuntimeError(f"Runtime verification failed:\n{cp.stderr}")
    return json.loads(cp.stdout.strip().splitlines()[-1])


def verify_backend(accelerator: str, versions: dict) -> None:
    if accelerator == "cpu":
        return
    if accelerator == "mps":
        if not versions.get("mps_available"):
            raise RuntimeError(
                "MPS was selected, but PyTorch cannot use the Apple Silicon GPU. No CPU fallback will occur.\n"
                + CPU_SLOW_WARNING
                + "\nAsk the user whether to switch to CPU (--accelerator cpu --allow-cpu), "
                "or repair the macOS/PyTorch installation."
            )
        return
    if not versions.get("gpu_available"):
        raise RuntimeError(
            f"{accelerator.upper()} was selected, but PyTorch cannot use the GPU. No CPU fallback will occur.\n"
            + CPU_SLOW_WARNING
            + "\nAsk the user whether to switch to CPU, or repair the GPU driver/runtime."
        )
    if accelerator == "nvidia" and not versions.get("cuda_runtime"):
        raise RuntimeError("PyTorch sees a GPU but is not using an NVIDIA CUDA runtime.")
    if accelerator == "amd" and not versions.get("hip_runtime"):
        raise RuntimeError(
            "PyTorch sees a GPU but is not using an AMD ROCm/HIP runtime. This AMD GPU/driver may not be supported."
        )


def ensure_ffmpeg() -> None:
    missing = [name for name in ("ffmpeg", "ffprobe") if not which(name)]
    if not missing:
        return
    raise RuntimeError(
        "Missing required media tools: " + ", ".join(missing) + ".\n"
        "Install FFmpeg (includes ffprobe):\n"
        "  Windows: winget install Gyan.FFmpeg\n"
        "  macOS:   brew install ffmpeg\n"
        "  Debian/Ubuntu: sudo apt install ffmpeg\n"
        "  Arch:    sudo pacman -S ffmpeg\n"
        "Alternatively set MVC_FFMPEG_BIN_DIR to a directory containing both binaries."
    )


def main() -> int:
    configure_runtime_environment()
    ap = argparse.ArgumentParser(
        description="Create the isolated All-In-One-Infer runtime after an explicit CPU/GPU/MPS choice"
    )
    ap.add_argument(
        "--accelerator", required=True, choices=["gpu", "nvidia", "amd", "mps", "cpu"],
        help=(
            "Required. Ask the user CPU vs GPU/MPS before invoking bootstrap. "
            "'gpu' auto-detects NVIDIA/AMD on Linux/Windows and MPS on Apple Silicon."
        ),
    )
    ap.add_argument("--nvidia-torch-index-url", default=os.environ.get("MVC_NVIDIA_TORCH_INDEX", DEFAULT_NVIDIA_INDEX))
    ap.add_argument("--amd-torch-index-url", default=os.environ.get("MVC_AMD_TORCH_INDEX", DEFAULT_AMD_INDEX))
    ap.add_argument("--python", default=None, help="Python 3.11-3.14 executable to create the runtime venv from.")
    ap.add_argument("--allow-cpu", action="store_true", help="Required when the user explicitly chose CPU.")
    ap.add_argument("--rebuild", action="store_true")
    args = ap.parse_args()

    ensure_ffmpeg()
    probe = hardware_probe()
    accelerator = choose_accelerator(args.accelerator, probe, args.allow_cpu)
    print(f"Selected accelerator: {accelerator}", flush=True)
    root = runtime_root()
    py = create_venv(root, args.rebuild, args.python)
    install_packages(py, accelerator, args.nvidia_torch_index_url, args.amd_torch_index_url, args.allow_cpu)
    versions = verify(py)
    verify_backend(accelerator, versions)

    marker = {
        "schema_version": 3,
        "requested_mode": args.accelerator,
        "accelerator": accelerator,
        "cpu_user_approved": bool(accelerator == "cpu" and args.allow_cpu),
        "offline_only": offline_only(),
        "offline_root": str(offline_root()),
        "wheelhouse": str(wheelhouse_for(accelerator)) if offline_wheels_available(accelerator) else None,
        "versions": versions,
        "hardware_probe": probe,
        "torch_home": os.environ.get("TORCH_HOME"),
    }
    json_dump(runtime_marker(root), marker)
    print(json.dumps(marker, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
