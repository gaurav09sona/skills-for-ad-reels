# macOS notes

## Apple Silicon vs Intel

- Apple Silicon (arm64) supports CPU and an experimental PyTorch MPS path.
- Intel Macs are CPU-only; MPS is not available.

## Setup

```bash
xcode-select --install          # if the command line tools are missing
brew install ffmpeg uv
uv python install 3.12

cd /path/to/music-beat-video-composer
uv run --python 3.12 python scripts/mvc.py doctor
```

If `python3` is already 3.11–3.14 and `uv` is present, `python3 scripts/mvc.py ...` also works.

If Homebrew's `ffmpeg` is not on the host agent's `PATH`, point the skill at it:

```bash
export MVC_FFMPEG_BIN_DIR=/opt/homebrew/bin      # Apple Silicon
# export MVC_FFMPEG_BIN_DIR=/usr/local/bin       # Intel Homebrew
```

Persist it with:

```bash
python3 scripts/mvc.py configure-paths --ffmpeg-bin-dir /opt/homebrew/bin
```

## Compute choice

CPU is the supported macOS path and requires explicit user consent:

```bash
python3 scripts/mvc.py bootstrap --accelerator cpu --allow-cpu
```

Apple Silicon MPS is experimental. Select it explicitly:

```bash
python3 scripts/mvc.py bootstrap --accelerator mps
```

`--accelerator gpu` also maps to MPS on an arm64 Mac.

If MPS analysis fails, do not silently switch to CPU. Surface the error and ask the user whether to rerun with:

```bash
python3 scripts/mvc.py analyze ... --device cpu --allow-cpu
```

## Multiprocessing

`--multiprocess auto` defaults to **off** on macOS because the spawn start method and MPS have narrower compatibility. If you have verified multiprocessing in your environment, opt in explicitly:

```bash
python3 scripts/mvc.py analyze ... --multiprocess on
```

## Paths

| Purpose | Path |
|---|---|
| Config | `~/Library/Application Support/music-beat-video-composer` |
| Runtime | `~/Library/Caches/music-beat-video-composer/runtime` |
| Model cache | `~/Library/Caches/music-beat-video-composer/model-cache` |
| Hugging Face cache | `~/Library/Caches/music-beat-video-composer/hf-cache` |
| Offline root | `~/Library/Caches/music-beat-video-composer/offline` |

All can be overridden with `MVC_*`, `TORCH_HOME`, `HF_HOME`, or `NUMBA_CACHE_DIR`.

## Troubleshooting

- **`python3` is 3.9**: use `uv run --python 3.12 python scripts/mvc.py ...` or `bootstrap --python <path>`.
- **FFmpeg not found**: install with `brew install ffmpeg` or set `MVC_FFMPEG_BIN_DIR`.
- **`libx264` missing**: install a full Homebrew FFmpeg build.
- **MPS unavailable**: confirm Apple Silicon and a PyTorch build with MPS; otherwise use CPU with consent.
- **First analyze is slow**: model weights download on first use; subsequent runs reuse the caches.

## Status

macOS CPU support is implemented and covered by path/unit tests. MPS is experimental and has not been validated on every Apple Silicon model/macOS version. Run `doctor` and `selftest` on the target Mac before relying on MPS for production work.
