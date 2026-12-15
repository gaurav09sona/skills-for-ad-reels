# Installation

## Requirements

| What | Version | Notes |
|---|---|---|
| ffmpeg + ffprobe | **≥ 6.1** in `PATH` | needs libass, libx264, vid.stab (`vidstabdetect`), zscale, lut3d, geq, dblur. Tested: 9.0.2 (gyan.dev essentials, Windows), 6.1 (Ubuntu 24.04 `apt install ffmpeg`). macOS: `brew install ffmpeg`. |
| Python | **≥ 3.9** | engine and tools use the standard library only |
| faster-whisper | optional | only for `captions.py transcribe` — in a local venv (below) |
| VEGAS Pro 19 | optional | Windows only, with the `vegas-pro-19` skill, for editable `.veg` projects |

Check: `ffmpeg -hide_banner -filters | grep -E " ass | lut3d | vidstabdetect | zscale | geq | dblur"` → six lines.

## As a Claude Code skill

Copy (or clone) the folder as `video-editing-pro` into either:
- `~/.claude/skills/video-editing-pro/` — available in every project, or
- `<project>/.claude/skills/video-editing-pro/` — only in that project.

Claude Code picks it up from `SKILL.md`. The optional VEGAS engine expects the `vegas-pro-19` skill next to it
(`.../skills/vegas-pro-19`) or at the path in `VEP_VEGAS_SKILL`.

## Transcription (optional): faster-whisper in a local venv

Never install it globally; the venv lives inside the skill folder (ignored by git):

```bash
cd video-editing-pro
python3 -m venv .venv                      # Windows: py -3.12 -m venv .venv
.venv/bin/pip install faster-whisper        # Windows: .venv\Scripts\pip install faster-whisper
# NVIDIA GPU (Windows/Linux) — CUDA 12 runtime as pip wheels, inside the venv:
.venv/bin/pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"
```
`captions.py transcribe` re-runs itself with the venv's Python when the current one lacks faster-whisper, decodes
audio with your ffmpeg (no PyAV issues), uses the GPU when available and falls back to the CPU. Models are
downloaded on first use into `.models/` (override: `VEP_MODELS`): `small` ≈ 480 MB (default), `medium` ≈ 1.5 GB.
Python 3.12 is the safest choice for the venv (CTranslate2 wheels). Measured: 13 min of speech → 53 s on an
RTX 50-series GPU, 4 min 40 s on a 12-core CPU.

## Optional: vocal separation for song lyrics

`lyrics.py` uses demucs when it is importable from the skill venv (`.venv/Scripts/pip install demucs`, ~2 GB with
torch; a 3-minute song takes ~1 min on a GPU, several on a CPU, ~3-4 GB RAM). Without it, an ffmpeg vocal-focus chain
is used (no extra install). Whisper `medium` (~1.5 GB download, ~2.5 GB RAM) is markedly better than `small` on
singing.

## Example media

`python -I examples/fetch_media.py --dest /path/to/media` downloads ~1.75 GB of freely licensed media (credits in
`examples/CREDITS.md`), verifying size + SHA-256. Then `VEP_MEDIA=/path/to/media python -I examples/run_examples.py`.

## Tests

```bash
pip install pytest jsonschema      # or into the venv
python -m pytest -q tests          # synthetic media only, ~30 s
```
