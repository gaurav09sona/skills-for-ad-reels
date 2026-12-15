# Music Beat Video Composer

A host-neutral agent skill for directing beat-synced videos from a local, filename-labeled clip library. The LLM is the sole creative director; local Python tools only index media facts, analyze music, validate/compile the authored timeline, and render with FFmpeg.

## What it does

1. Index a local clip library into SQLite (duration, geometry, tags, black-border/presentation status).
2. Analyze the chosen music track (BPM, beats, downbeats, sections, energy) with All-In-One-Infer.
3. Export a model-readable catalog and music profile.
4. Let the LLM director author `director_timeline.json`.
5. Compile the timeline with physical media facts and safety checks.
6. Render the finished video with FFmpeg.

No media is uploaded. No cloud renderer is used. The skill never chooses creative cuts by itself.

## Requirements

- Python 3.11–3.14 for the isolated analysis runtime (`mvc.py` itself runs on 3.9+).
- FFmpeg + ffprobe with `libx264` for rendering.
- Several GB of disk for PyTorch and model caches.
- Network for the first dependency/model download, unless you provide offline wheelhouses and caches.
- Optional: an NVIDIA/AMD GPU, or Apple Silicon for experimental MPS.

The skill does not bundle FFmpeg, PyTorch, All-In-One-Infer, or model weights. The host agent installs missing prerequisites after the user agrees.

## Install

Copy this folder into your host agent's skills directory. Any agent that reads `SKILL.md` can load it; no host-specific manifest is required.

Typical layout:

```text
<skills-dir>/music-beat-video-composer/
  SKILL.md
  scripts/
  references/
```

## First run

From the skill root:

```bash
python3 scripts/mvc.py doctor
```

Install missing prerequisites as reported. Recommended Python setup:

```bash
uv python install 3.12
uv run --python 3.12 python scripts/mvc.py doctor
```

Choose a compute mode and bootstrap the analysis runtime:

```bash
# GPU (NVIDIA/AMD; maps to MPS on Apple Silicon)
python3 scripts/mvc.py bootstrap --accelerator gpu

# Apple Silicon MPS explicitly (experimental)
python3 scripts/mvc.py bootstrap --accelerator mps

# CPU only after explicit user consent
python3 scripts/mvc.py bootstrap --accelerator cpu --allow-cpu
```

On Windows use `py -3 scripts\mvc.py ...` or `scripts\mvc.cmd ...`.

## Usage

```bash
# 1. Index the material library (default DB: <library>/.mbvc/library.sqlite3)
python3 scripts/mvc.py index --library /path/to/library

# 2. Export clip facts
python3 scripts/mvc.py catalog \
  --library-db /path/to/library/.mbvc/library.sqlite3 \
  --out /path/to/task/material_catalog.json

# 3. Analyze music
python3 scripts/mvc.py analyze \
  --audio /path/to/music.mp3 \
  --out /path/to/task/music_profile.json \
  --processed-audio /path/to/task/music.processed.wav \
  --device gpu

# 4. The director writes /path/to/task/director_timeline.json

# 5. Compile
python3 scripts/mvc.py compile \
  --director /path/to/task/director_timeline.json \
  --profile /path/to/task/music_profile.json \
  --library-db /path/to/library/.mbvc/library.sqlite3 \
  --out /path/to/task/compiled_timeline.json \
  --output-dir /path/to/task/output

# 6. Render
python3 scripts/mvc.py render --compiled /path/to/task/compiled_timeline.json
```

`index`, `catalog`, `compile`, and `render` run without the ML runtime. Only `analyze` needs it.

## Workspace

```text
<library>/.mbvc/library.sqlite3
<library>/.mbvc/<task>/material_catalog.json
<library>/.mbvc/<task>/music_profile.json
<library>/.mbvc/<task>/music.processed.wav
<library>/.mbvc/<task>/director_timeline.json
<library>/.mbvc/<task>/compiled_timeline.json
<library>/mbvc-output/*.mp4
```

Indexing excludes `.mbvc` and configured output roots so generated files never become source material.

## Platforms

| Platform | CPU | GPU |
|---|---|---|
| Windows | Yes | NVIDIA CUDA / AMD ROCm |
| Linux | Yes | NVIDIA CUDA / AMD ROCm |
| macOS Apple Silicon | Yes | MPS (experimental) |
| macOS Intel | Yes | Not available |

See `references/setup.md` and `references/macos.md` for details.

## Runtime paths

| Purpose | Windows | Linux | macOS |
|---|---|---|---|
| Config | `%APPDATA%\music-beat-video-composer\config` | `${XDG_CONFIG_HOME:-~/.config}/music-beat-video-composer` | `~/Library/Application Support/music-beat-video-composer` |
| Runtime | `%LOCALAPPDATA%\music-beat-video-composer\runtime` | `${XDG_CACHE_HOME:-~/.cache}/music-beat-video-composer/runtime` | `~/Library/Caches/music-beat-video-composer/runtime` |

Override with `MVC_RUNTIME_DIR`, `MVC_OFFLINE_ROOT`, `MVC_FFMPEG_BIN_DIR`, `MVC_PYTHON_EXE`, `MVC_OUTPUT_ROOT`, `TORCH_HOME`, `HF_HOME`, or `NUMBA_CACHE_DIR`.

## Troubleshooting

- **FFmpeg missing**: `winget install Gyan.FFmpeg` / `brew install ffmpeg` / `sudo apt install ffmpeg` / `sudo pacman -S ffmpeg`, or set `MVC_FFMPEG_BIN_DIR`.
- **`libx264` missing**: install a full FFmpeg build.
- **Python too old**: `uv python install 3.12` and use `uv run --python 3.12 ...`, or `bootstrap --python <path>`.
- **Analysis runtime missing**: run `bootstrap`; rendering does not need it.
- **GPU selected but unavailable**: stop and ask the user; never fall back to CPU silently.
- **MPS analysis fails**: ask the user before switching to CPU.
- **First analyze is slow**: model weights download on first use; later runs reuse the cache.

## Packaging

Build a SkillHub-ready zip:

```bash
python3 scripts/package_skill.py
```

The zip is written to `../dist/` and contains `SKILL.md` at its root. See `references/skillhub.md` for manual upload steps.

## Boundaries

- The LLM director alone decides clips, order, cuts, pacing, narrative, and ending.
- The skill does not install system packages silently.
- The skill does not upload media or provide a cloud rendering service.
- Apple Silicon MPS is experimental; failures require a user decision before switching to CPU.
- Output quality depends on the source library, the user brief, and the director's decisions.

## License

MIT. See `LICENSE`.
