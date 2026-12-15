# Setup and platform strategy

This skill is self-contained. It does not ship Python, FFmpeg, PyTorch, All-In-One-Infer, or model checkpoints. The host agent checks the environment and installs missing prerequisites only after the user agrees.

## 1. Prerequisites

| Requirement | Notes |
|---|---|
| Python | 3.11–3.14 for the isolated analysis runtime. `mvc.py` itself runs on 3.9+. |
| FFmpeg + ffprobe | Required for indexing, audio preprocessing, and rendering. A build with `libx264` is required. |
| Disk | Several GB for PyTorch and the All-In-One-Infer/Demucs model caches. |
| Network | Needed for the first `bootstrap` and the first `analyze` model download, unless offline assets are provided. |
| GPU (optional) | NVIDIA CUDA or AMD ROCm/HIP on Windows/Linux. Apple Silicon MPS on macOS is experimental. |

Recommended bootstrap path on all platforms:

```text
uv python install 3.12
python3 scripts/mvc.py doctor
python3 scripts/mvc.py bootstrap --accelerator <gpu|mps|cpu> [--allow-cpu]
```

On Windows use `py -3 scripts\mvc.py ...`. If the system `python3` is older than 3.11 on macOS, run `uv run --python 3.12 python scripts/mvc.py ...` or pass `--python <path>` to `bootstrap`.

## 2. Install FFmpeg

- Windows: `winget install Gyan.FFmpeg`
- macOS: `brew install ffmpeg`
- Debian/Ubuntu: `sudo apt install ffmpeg`
- Arch: `sudo pacman -S ffmpeg`
- Any platform: set `MVC_FFMPEG_BIN_DIR` to a directory containing `ffmpeg` and `ffprobe`.

`doctor` reports the FFmpeg version and whether `libx264` is available. Rendering requires `libx264`.

## 3. Explicit CPU/GPU/MPS choice

Do not select a compute backend before asking the user on a fresh runtime.

- **CPU** — highest compatibility, no vendor GPU stack, slower All-In-One-Infer/Demucs analysis. Requires explicit consent (`--allow-cpu`).
- **GPU** — NVIDIA CUDA or AMD ROCm/HIP on Windows/Linux. Significantly faster; requires a compatible driver and PyTorch runtime.
- **MPS** — Apple Silicon only, experimental. Select explicitly or via `--accelerator gpu` on an arm64 Mac. Never silently fall back to CPU if MPS fails.
- **Intel Mac** — CPU only.

After the choice:

```text
# CPU (after explicit user consent)
python3 scripts/mvc.py bootstrap --accelerator cpu --allow-cpu

# GPU (vendor detection happens only now)
python3 scripts/mvc.py bootstrap --accelerator gpu

# Apple Silicon MPS (experimental)
python3 scripts/mvc.py bootstrap --accelerator mps
```

If GPU/MPS setup fails, do not silently use CPU. Ask whether to switch.

## 4. Vulkan and DirectML are not production backends

Do not attempt to make All-In-One-Infer run through PyTorch Vulkan. The historical PyTorch Vulkan backend is not a maintained default desktop Torch backend and is not a drop-in path for this All-In-One-Infer + Demucs pipeline.

Do not substitute DirectML automatically. DirectML can run many PyTorch workloads on Windows but requires its own compatibility testing and is not a validated All-In-One-Infer backend in this skill.

## 5. Runtime isolation

Keep All-In-One-Infer/PyTorch outside the user's normal Python environment. The skill creates a private venv:

| Platform | Default runtime |
|---|---|
| Windows | `%LOCALAPPDATA%\music-beat-video-composer\runtime` |
| Linux | `${XDG_CACHE_HOME:-~/.cache}/music-beat-video-composer/runtime` |
| macOS | `~/Library/Caches/music-beat-video-composer/runtime` |

Override with `MVC_RUNTIME_DIR`. The runtime marker is `<runtime>/runtime.json`.

## 6. Persistent non-default paths

Persist custom locations in the skill's config file:

| Platform | Config file |
|---|---|
| Windows | `%APPDATA%\music-beat-video-composer\config\runtime-paths.json` |
| Linux | `${XDG_CONFIG_HOME:-~/.config}/music-beat-video-composer/runtime-paths.json` |
| macOS | `~/Library/Application Support/music-beat-video-composer/runtime-paths.json` |

Use:

```text
python3 scripts/mvc.py configure-paths --runtime-dir "/opt/mvc/runtime" --ffmpeg-bin-dir "/opt/ffmpeg/bin"
python3 scripts/mvc.py configure-paths --python-executable "/path/to/python3.12"
python3 scripts/mvc.py show-paths
```

Supported persisted keys: `python_executable`, `runtime_dir`, `offline_root`, `ffmpeg_bin_dir`, `torch_home`, `hf_home`, `numba_cache_dir`, and `output_root`. Environment variables override persisted values for a single run.

When `output_root` is not configured, the default rendered-output directory is `<material-library>/mbvc-output`. The library indexer excludes `.mbvc` and any resolved output root from recursive scans so runtime files and generated videos cannot become input clips on the next run.

## 7. Offline / air-gapped use (optional)

The normal path uses the network to install Python packages and download model weights. For an air-gapped deployment:

1. Set `MVC_OFFLINE_ROOT` to a directory containing wheelhouses:

   ```text
   <offline-root>/wheelhouse/
     cpu/
     nvidia/
     amd/
     mps/
   ```

2. Each wheelhouse must contain all transitive wheels for the selected backend, including the pinned `all-in-one-infer==3.1.0` dependency graph.
3. Set `MVC_OFFLINE_ONLY=1` to forbid network probing/downloads.
4. Pre-populate `TORCH_HOME` and `HF_HOME` with the model caches if fully offline first use is required.

`bootstrap` installs from the wheelhouse with `--no-index --find-links`. Keep third-party licenses/notices with redistributed wheels and weights.

## 8. GPU details

### NVIDIA

CUDA PyTorch wheels carry the normal CUDA user-space runtime. A full CUDA Toolkit is not required for inference, but a compatible NVIDIA driver is required.

### AMD

AMD support depends on the exact ROCm support matrix and driver. Detecting the word `Radeon` is not proof of ROCm compatibility. If the packaged AMD runtime cannot expose a HIP device, fail and offer CPU.

### Apple Silicon MPS

- MPS requires an arm64 Mac (Apple Silicon), macOS 13+, and a PyTorch build with MPS support.
- Demucs/All-In-One MPS operator coverage is narrower than CUDA/CPU. Treat MPS as experimental.
- `analyze --multiprocess auto` defaults to off on macOS; use `--multiprocess on` only if you have verified it works in your environment.
- If MPS analysis fails, surface the error and ask the user whether to switch to CPU. Do not switch automatically.

See `references/macos.md` for macOS-specific setup and troubleshooting.

## 9. FFmpeg and audio preprocessing

Require `ffmpeg` and `ffprobe` on `PATH` or in `MVC_FFMPEG_BIN_DIR`. Do not download them during normal first use.

Analysis first detects leading silence with FFmpeg, trims silence starting at t=0 when it meets the threshold, keeps a small pre-roll, and writes a persistent PCM WAV. All model/timeline/render timing uses this processed file.

Default silence settings:

- noise threshold: `-50 dB`;
- minimum duration: `0.25s`;
- pre-roll retained: approximately `0.03s`.

## 10. Windows Numba/librosa cache guard

On Windows, set `NUMBA_DISABLE_JIT=1` before All-In-One-Infer can lazily import librosa. This prevents a restricted-runtime failure mode where Numba `cache=True` decorators probe a read-only `site-packages\...\__pycache__` directory and `tempfile._mkstemp_inner` retries indefinitely. Keep `NUMBA_CACHE_DIR` on a writable persistent path; the default is `<runtime-parent>\numba-cache`. `mvc.cmd` sets the JIT guard automatically.

The affected All-In-One path reaches `librosa.frames_to_time`, which does not need Numba JIT for correctness. Treat this as a Windows compatibility guard, not a CPU/GPU performance selector.

## 11. All-In-One-Infer

Pin:

```text
all-in-one-infer==3.1.0
model=harmonix-all
```

Do not install NATTEN or a second learned beat tracker for normal operation.

All-In-One and Demucs normally download checkpoints on first use. The caches default to:

```text
<runtime-parent>/model-cache
<runtime-parent>/hf-cache
```

## 12. Troubleshooting

- **`doctor` says FFmpeg missing**: install it with the commands in section 2, or set `MVC_FFMPEG_BIN_DIR`.
- **`doctor` says `libx264` missing**: install a full FFmpeg build.
- **Python too old**: install Python 3.12 (`uv python install 3.12`) and rerun with `uv run --python 3.12 ...` or `bootstrap --python <path>`.
- **`analyze` says runtime missing**: run `bootstrap`; `index`/`catalog`/`compile`/`render` do not need it.
- **GPU selected but unavailable**: stop and ask the user; do not fall back to CPU silently.
- **MPS analysis fails**: retry with CPU only after explicit user consent.
- **Model download fails**: check network/proxy; for air-gapped use, follow section 7.
