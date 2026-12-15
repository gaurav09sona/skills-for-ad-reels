# video-subtitle-pipeline

MP4 → SRT subtitle pipeline using [mlx-whisper](https://github.com/ml-explore/mlx-examples) (Apple Silicon) and [pyannote](https://github.com/pyannote/pyannote-audio) speaker diarization. Includes optional subtitle burn-in and face blurring.

## Pipeline

```
MP4
 └─ [1] audio.py      → .cache/<hash>/audio.wav        (ffmpeg, 16kHz mono)
 └─ [2] asr.py        → .cache/<hash>/asr.json          (mlx-whisper, word timestamps)
 └─ [3] diarize.py    → .cache/<hash>/diarization.json  (pyannote, speaker segments)
 └─ [4] merge.py      → .cache/<hash>/segments.json     (assign speakers + split turns)
 └─ [5] srt_writer.py → <video>.srt

[Optional] burn_subs.py    → <video>_subtitled.mp4      (PIL frame-by-frame burn)
[Optional] mosaic_faces.py → <video>_mosaic.mp4         (MediaPipe detection + CSRT tracking)
```

Every stage caches its output — re-runs skip completed stages automatically.

## Requirements

- **macOS with Apple Silicon** (M1/M2/M3/M4) — mlx-whisper uses Apple's MLX framework
- Python 3.11+
- ffmpeg: `brew install ffmpeg`
- HuggingFace account with access to pyannote models (see setup below)

For Intel/Linux: swap `mlx-whisper` → `openai-whisper` in `pyproject.toml` and update `pipeline/asr.py`.

## Setup

```bash
# Install dependencies
uv sync

# Copy and fill in your token
cp .env.example .env
```

**.env**
```env
HUGGINGFACE_TOKEN=hf_xxxxxxxxxxxxxxxxxxxx
WHISPER_MODEL=large-v3       # optional, default: large-v3
MAX_SEGMENT_SECONDS=15       # optional, max subtitle duration
MAX_SEGMENT_CHARS=80         # optional, max chars per subtitle
```

**Getting the HuggingFace token:**
1. Create an account at [huggingface.co](https://huggingface.co)
2. Accept the licence at [pyannote/speaker-diarization-3.1](https://huggingface.co/pyannote/speaker-diarization-3.1)
3. Also accept [pyannote/segmentation-3.0](https://huggingface.co/pyannote/segmentation-3.0)
4. Generate a token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) (read access is enough)

## Usage

### Generate subtitles

```bash
# Single file → produces <video>.srt
uv run transcribe.py video.mp4

# Entire folder
uv run transcribe.py path/to/folder/

# Force re-run (ignore cache)
uv run transcribe.py video.mp4 --no-cache

# Choose model
uv run transcribe.py video.mp4 --model medium
```

### Available models

| Model | Flag | Notes |
|-------|------|-------|
| `large-v3` | `--model large-v3` | Default, best general accuracy |
| `medium` | `--model medium` | Faster, slightly less accurate |
| Breeze-ASR v26 | `--model doggy8088/Breeze-ASR-26-MLX` | Recommended for Taiwanese Mandarin / Hokkien |
| Breeze-ASR v26 4-bit | `--model fredchu/breeze-asr-26-mlx-4bit` | Half the memory, ~2× faster |
| Breeze-ASR v26 fp16 | `--model fredchu/breeze-asr-26-mlx-fp16` | Full precision community build |

Any HuggingFace repo in MLX Whisper format can be passed directly.

### Burn subtitles into video

```bash
# Single file → produces <video>_subtitled.mp4
uv run burn_subs.py video.mp4

# Entire folder (skips files already ending in _subtitled.mp4)
uv run burn_subs.py path/to/folder/
```

Uses PIL frame-by-frame rendering — no libass dependency.

### Blur faces

```bash
# Single file → produces <video>_mosaic.mp4
uv run mosaic_faces.py video.mp4

# Custom output path
uv run mosaic_faces.py input.mp4 output.mp4
```

MediaPipe detects faces every 8 frames; OpenCV CSRT tracker fills the gaps. BlazeFace model (~1 MB) is downloaded automatically on first run.

### Typical full workflow

```bash
uv run transcribe.py video.mp4          # 1. generate SRT
uv run mosaic_faces.py video.mp4        # 2. blur faces → video_mosaic.mp4
uv run burn_subs.py video_mosaic.mp4    # 3. burn subs into mosaic version
```

## Manually correcting subtitles

When Whisper's timing is good but the text is wrong, edit the SRT directly:

1. Open `<video>.srt` and fix the text — keep all `-->` timestamp lines intact
2. Re-burn: `uv run burn_subs.py video.mp4`

This is faster than a full re-run and avoids re-downloading models.

## Troubleshooting

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| `HUGGINGFACE_TOKEN is not set` | Missing `.env` | Create `.env` with token |
| `401 Unauthorized` from pyannote | Token wrong or licence not accepted | Accept both model licences on HuggingFace |
| All subtitles assigned to one speaker | Single-speaker output from pyannote | Inspect `.cache/<hash>/diarization.json` |
| Subtitles misaligned | Wrong speaker assignment at boundaries | Inspect `diarization.json` and `asr.json` |
| `burn_subs.py` produces no audio | Input has no audio track | Check with `ffprobe video.mp4` |
| Faces not detected | Low confidence | Lower `min_confidence` in `mosaic_faces.py` (default 0.3) |
| Face blur lags on fast movement | Tracker losing target | Reduce `FaceTrack.DETECT_INTERVAL` (default 8) |

## Extending the pipeline

See [`references/extending-the-pipeline.md`](references/extending-the-pipeline.md) for:
- Adding a new pipeline stage
- Swapping the ASR backend (Intel/Linux)
- Adding subtitle translation
- Changing output format (VTT, ASS)
