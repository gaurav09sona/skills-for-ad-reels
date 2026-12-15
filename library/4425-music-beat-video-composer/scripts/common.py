from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SKILL_NAME = "music-beat-video-composer"
WORKSPACE_DIR_NAME = ".mbvc"
OUTPUT_DIR_NAME = "mbvc-output"

CPU_SLOW_WARNING = (
    "WARNING: GPU/MPS acceleration is unavailable or CPU mode was selected. "
    "All-In-One-Infer can be much slower on CPU, especially during source separation. "
    "The skill must not fall back to CPU silently. Only continue on CPU after the user explicitly agrees."
)


def is_windows() -> bool:
    return os.name == "nt"


def is_macos() -> bool:
    return sys.platform == "darwin"


def is_linux() -> bool:
    return not is_windows() and not is_macos()

REPEAT_CLIP_WARNING = (
    "WARNING: The current material library/constraints do not contain enough unique usable clips to fill this video "
    "without reusing a source clip. Reusing a clip inside one output video is blocked by default. "
    "Only continue after the user explicitly agrees to repeated source clips for this job."
)


def require_cpu_approval(allow_cpu: bool) -> None:
    if allow_cpu:
        return
    raise RuntimeError(
        CPU_SLOW_WARNING
        + "\nCPU execution is blocked. After the user explicitly approves CPU mode, rerun with --allow-cpu."
    )


def gpu_unavailable_message() -> str:
    return (
        "GPU/MPS acceleration is not available to PyTorch. No automatic CPU fallback will be used.\n"
        + CPU_SLOW_WARNING
        + "\nAsk the user whether they want to continue with CPU. "
        "If they explicitly agree, use --device cpu --allow-cpu for analysis "
        "and --accelerator cpu --allow-cpu when rebuilding the runtime."
    )


def cuda_unavailable_message() -> str:
    """Backward-compatible alias used by older callers."""
    return gpu_unavailable_message()


def app_config_root() -> Path:
    """Return the host-neutral per-user config directory for this skill."""
    if is_windows():
        base = Path(os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming"))
        return base / SKILL_NAME / "config"
    if is_macos():
        return Path.home() / "Library" / "Application Support" / SKILL_NAME
    base = os.environ.get("XDG_CONFIG_HOME")
    if base:
        return Path(base).expanduser() / SKILL_NAME
    return Path.home() / ".config" / SKILL_NAME


def path_config_file() -> Path:
    return app_config_root() / "runtime-paths.json"


def python_pointer_file() -> Path:
    return app_config_root() / "python-executable.txt"


def load_path_config() -> dict[str, Any]:
    path = path_config_file()
    if not path.is_file():
        return {}
    try:
        payload = json_load(path)
        return payload if isinstance(payload, dict) else {}
    except Exception:
        return {}


def save_path_config(updates: dict[str, Any], *, replace: bool = False) -> dict[str, Any]:
    current: dict[str, Any] = {} if replace else load_path_config()
    for key, value in updates.items():
        if value is None:
            continue
        if isinstance(value, str):
            value = value.strip()
            if not value:
                continue
        current[key] = value
    current.setdefault("version", 1)
    json_dump(path_config_file(), current)
    python_exe = str(current.get("python_executable") or "").strip()
    if python_exe:
        pointer = python_pointer_file()
        pointer.parent.mkdir(parents=True, exist_ok=True)
        pointer.write_text(python_exe + "\n", encoding="utf-8")
    return current


def _configured_path(env_name: str, config_key: str) -> Path | None:
    raw = os.environ.get(env_name)
    if not raw:
        raw = str(load_path_config().get(config_key) or "").strip()
    if not raw:
        return None
    return Path(raw).expanduser()


def resolved_path_settings() -> dict[str, Any]:
    cfg = load_path_config()
    return {
        "config_file": str(path_config_file()),
        "persisted": cfg,
        "resolved": {
            "runtime_dir": str(runtime_root()),
            "offline_root": str(offline_root()),
            "ffmpeg_bin_dir": str(ffmpeg_bin_dir()) if ffmpeg_bin_dir() else None,
            "torch_home": os.environ.get("TORCH_HOME"),
            "hf_home": os.environ.get("HF_HOME"),
            "numba_cache_dir": os.environ.get("NUMBA_CACHE_DIR"),
            "numba_disable_jit": os.environ.get("NUMBA_DISABLE_JIT"),
            "output_root": str(default_output_root()) if default_output_root() else None,
        },
    }


def runtime_root() -> Path:
    """Return the isolated ML runtime directory for this skill."""
    configured = _configured_path("MVC_RUNTIME_DIR", "runtime_dir")
    if configured:
        return configured
    if is_windows():
        base = Path(os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local"))
        return base / SKILL_NAME / "runtime"
    if is_macos():
        return Path.home() / "Library" / "Caches" / SKILL_NAME / "runtime"
    base = os.environ.get("XDG_CACHE_HOME")
    if base:
        return Path(base) / SKILL_NAME / "runtime"
    return Path.home() / ".cache" / SKILL_NAME / "runtime"


def offline_root() -> Path:
    configured = _configured_path("MVC_OFFLINE_ROOT", "offline_root")
    if configured:
        return configured
    return runtime_root().parent / "offline"


def offline_only() -> bool:
    return os.environ.get("MVC_OFFLINE_ONLY", "").strip().lower() in {"1", "true", "yes", "on"}


def _configure_windows_numba_environment(runtime_parent: Path, cfg: dict[str, Any]) -> None:
    """Keep Numba/librosa caches on a writable path.

    All-In-One-Infer reaches librosa lazily during functional-structure postprocessing.
    librosa.core.notation contains cache=True Numba decorators, and Numba may otherwise
    probe the source package's __pycache__ directory. On Windows a restricted runtime can
    make that directory read-only, so keep a writable cache path and disable JIT there.
    The affected frames_to_time path is NumPy-only.
    """
    configured_cache = os.environ.get("NUMBA_CACHE_DIR") or str(cfg.get("numba_cache_dir") or "").strip()
    cache_dir = Path(configured_cache).expanduser() if configured_cache else runtime_parent / "numba-cache"
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        # JIT is disabled on Windows below, so an unwritable cache directory must not
        # block analysis. Keep the configured value for diagnostics instead of
        # probing it repeatedly with tempfile.
        pass
    os.environ.setdefault("NUMBA_CACHE_DIR", str(cache_dir))
    if is_windows():
        os.environ.setdefault("NUMBA_DISABLE_JIT", "1")


def configure_runtime_environment() -> None:
    root = runtime_root()
    cfg = load_path_config()
    runtime_parent = root.parent
    torch_home = os.environ.get("TORCH_HOME") or str(cfg.get("torch_home") or "").strip()
    hf_home = os.environ.get("HF_HOME") or str(cfg.get("hf_home") or "").strip()
    os.environ.setdefault("TORCH_HOME", torch_home or str(runtime_parent / "model-cache"))
    os.environ.setdefault("HF_HOME", hf_home or str(runtime_parent / "hf-cache"))
    os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(Path(os.environ["HF_HOME"]).expanduser() / "hub"))
    _configure_windows_numba_environment(runtime_parent, cfg)


def venv_python(root: Path | None = None) -> Path:
    root = root or runtime_root()
    if os.name == "nt":
        return root / ".venv" / "Scripts" / "python.exe"
    return root / ".venv" / "bin" / "python"


def runtime_marker(root: Path | None = None) -> Path:
    return (root or runtime_root()) / "runtime.json"


def json_dump(path: str | Path, obj: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.replace(path)


def json_load(path: str | Path) -> Any:
    with Path(path).open("r", encoding="utf-8-sig") as f:
        return json.load(f)


def sha256_file(path: str | Path, chunk_size: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ffmpeg_bin_dir() -> Path | None:
    return _configured_path("MVC_FFMPEG_BIN_DIR", "ffmpeg_bin_dir")


def default_output_root(base_dir: str | Path | None = None) -> Path:
    configured = _configured_path("MVC_OUTPUT_ROOT", "output_root")
    if configured:
        return configured
    base = Path(base_dir).expanduser().resolve() if base_dir else Path.cwd()
    if base.name == OUTPUT_DIR_NAME:
        return base
    return base / OUTPUT_DIR_NAME


def default_library_db(library_root: str | Path) -> Path:
    return Path(library_root).expanduser().resolve() / WORKSPACE_DIR_NAME / "library.sqlite3"


def which(name: str) -> str | None:
    lowered = name.lower()
    if lowered in {"ffmpeg", "ffmpeg.exe", "ffprobe", "ffprobe.exe"}:
        exe_name = lowered if lowered.endswith(".exe") else lowered + ".exe"
        configured_bin = ffmpeg_bin_dir()
        if configured_bin:
            for candidate in (configured_bin / exe_name, configured_bin / lowered):
                if candidate.is_file():
                    return str(candidate)
    return shutil.which(name)


def run(cmd: list[str], *, check: bool = True, capture: bool = False, cwd: str | Path | None = None) -> subprocess.CompletedProcess[str]:
    kwargs: dict[str, Any] = {
        "text": True,
        "encoding": "utf-8",
        "errors": "replace",
        "cwd": str(cwd) if cwd else None,
    }
    if capture:
        kwargs["stdout"] = subprocess.PIPE
        kwargs["stderr"] = subprocess.PIPE
    return subprocess.run(cmd, check=check, **kwargs)


def ffprobe_video_info(path: str | Path) -> dict[str, Any]:
    exe = which("ffprobe")
    if not exe:
        raise RuntimeError("ffprobe not found on PATH or MVC_FFMPEG_BIN_DIR")
    cp = run(
        [
            exe, "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height:format=duration",
            "-of", "json", str(path),
        ],
        capture=True,
    )
    try:
        payload = json.loads(cp.stdout or "{}")
        streams = payload.get("streams") or []
        stream = streams[0] if streams else {}
        duration = float((payload.get("format") or {}).get("duration"))
        return {
            "duration": duration,
            "width": int(stream.get("width") or 0),
            "height": int(stream.get("height") or 0),
        }
    except Exception as exc:
        raise RuntimeError(f"Could not read video metadata for {path}: {(cp.stdout or '').strip()!r}") from exc


def ffprobe_audio_info(path: str | Path) -> dict[str, Any]:
    exe = which("ffprobe")
    if not exe:
        raise RuntimeError("ffprobe not found on PATH or MVC_FFMPEG_BIN_DIR")
    cp = run(
        [
            exe, "-v", "error", "-show_entries", "format=duration,size,bit_rate:stream=sample_rate,channels",
            "-of", "json", str(path),
        ],
        capture=True,
    )
    try:
        payload = json.loads(cp.stdout or "{}")
        streams = payload.get("streams") or []
        stream = streams[0] if streams else {}
        fmt = payload.get("format") or {}
        duration = float(fmt.get("duration") or stream.get("duration") or 0.0)
        return {
            "duration": duration,
            "sample_rate": int(stream.get("sample_rate") or 44100),
            "channels": int(stream.get("channels") or 2),
            "size": int(fmt.get("size") or 0),
        }
    except Exception as exc:
        raise RuntimeError(f"Could not read audio metadata for {path}: {(cp.stdout or '').strip()!r}") from exc


def ffprobe_duration(path: str | Path) -> float:
    try:
        return float(ffprobe_video_info(path)["duration"])
    except Exception:
        return float(ffprobe_audio_info(path)["duration"])


def platform_summary() -> dict[str, Any]:
    return {
        "os": platform.system(),
        "os_release": platform.release(),
        "sys_platform": sys.platform,
        "machine": platform.machine(),
        "python": sys.version.split()[0],
        "python_executable": sys.executable,
        "mps_candidate": bool(is_macos() and platform.machine() == "arm64"),
    }


def norm_tag(value: str) -> str:
    return " ".join(value.strip().lower().split())


def ensure_parent(path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    return p
