---
name: video-subtitle-pipeline
description: Complete guide for running, debugging, and extending a video subtitle generation pipeline built on mlx-whisper (Apple Silicon) + pyannote speaker diarization. Use this skill whenever the user asks about: generating SRT subtitles from video, running transcribe.py, burning subtitles into video (burn_subs.py), speaker diarization, setting up HUGGINGFACE_TOKEN or .env, debugging any pipeline stage (audio extraction, ASR, diarize, merge, srt_writer), modifying the pipeline, or processing .mp4 files into .srt files. Trigger this skill whenever video + subtitles or video + transcription come up together.
---

# Video Subtitle Pipeline (mlx-whisper + pyannote)

A five-stage pipeline that converts MP4 → SRT subtitles with speaker-aware segmentation, plus an optional burn-in step.

## Pipeline Architecture

```
MP4
 └─ [1] audio.py      → .cache/<hash>/audio.wav       (ffmpeg, 16kHz mono)
 └─ [2] asr.py        → .cache/<hash>/asr.json         (mlx-whisper, word timestamps)
 └─ [3] diarize.py    → .cache/<hash>/diarization.json (pyannote, speaker segments)
 └─ [4] merge.py      → .cache/<hash>/segments.json    (assign speakers + split turns)
 └─ [5] srt_writer.py → <video>.srt

[Optional] burn_subs.py    → <video>_subtitled.mp4     (PIL frame-by-frame burn)
[Optional] mosaic_faces.py → <video>_mosaic.mp4        (MediaPipe detection + CSRT tracking)
```

Every stage caches its output — re-runs skip completed stages automatically.

## Environment Setup

Create a `.env` file in the project root:

```env
HUGGINGFACE_TOKEN=hf_xxxxxxxxxxxxxxxxxxxx
WHISPER_MODEL=large-v3          # optional, default: large-v3
MAX_SEGMENT_SECONDS=15          # optional, max subtitle duration
MAX_SEGMENT_CHARS=80            # optional, max chars per subtitle
```

**Getting the HuggingFace token:**
1. Create account at huggingface.co
2. Accept model licence at: `huggingface.co/pyannote/speaker-diarization-3.1`
3. Also accept: `huggingface.co/pyannote/segmentation-3.0`
4. Generate token at `huggingface.co/settings/tokens` (read access is enough)

## Running the Pipeline

```bash
# Single file
uv run transcribe.py path/to/video.mp4

# Entire folder
uv run transcribe.py path/to/folder/

# Force re-run (clear cache first)
uv run transcribe.py video.mp4 --no-cache

# Use a faster/lighter model
uv run transcribe.py video.mp4 --model medium
```

**Available models:**

| Model | Command | Notes |
|-------|---------|-------|
| `large-v3` | `--model large-v3` | Default, best general accuracy |
| `medium` | `--model medium` | Faster, slightly less accurate |
| Breeze-ASR v26 | `--model doggy8088/Breeze-ASR-26-MLX` | Recommended for Taiwanese Mandarin/Hokkien |
| Breeze-ASR v26 4-bit | `--model fredchu/breeze-asr-26-mlx-4bit` | Half the memory, ~2x faster |
| Breeze-ASR v26 fp16 | `--model fredchu/breeze-asr-26-mlx-fp16` | Full precision, community build |

Any HuggingFace repo in MLX Whisper format can be passed directly (e.g. `owner/repo-name`).  
For Taiwan Mandarin or mixed Mandarin/Taiwanese content, Breeze-ASR significantly outperforms base Whisper.

## Burning Subtitles into Video

After SRT files exist:

```bash
# Single file
uv run burn_subs.py path/to/video.mp4

# Process all .mp4 in current folder (skips *_subtitled.mp4)
uv run burn_subs.py .

# Specific folder
uv run burn_subs.py path/to/folder/
```

Output: `<video>_subtitled.mp4` alongside the original.

The burn uses PIL frame-by-frame (no libass dependency) — it's slower than ffmpeg subtitle filter but works universally.

## Installation & Dependencies

```bash
# Install dependencies
uv sync

# Required system tools
# ffmpeg — brew install ffmpeg
# Python 3.11+
```

Dependencies (pyproject.toml): `mlx-whisper`, `pyannote.audio`, `torch`, `pillow`, `pysrt`, `python-dotenv`

**Apple Silicon requirement:** `mlx-whisper` uses Apple's MLX framework — this pipeline only runs on Mac M-series chips. For Intel/Linux, swap `mlx-whisper` for `openai-whisper` and update `asr.py`.

## Debugging Each Stage

### Stage 1 — Audio extraction (`pipeline/audio.py`)
- Cache key: MD5 hash of the absolute file path (first 8 chars)
- Cache location: `.cache/<hash>/audio.wav`
- If ffmpeg fails, check that ffmpeg is installed: `which ffmpeg`
- Check audio with: `ffprobe .cache/<hash>/audio.wav`

### Stage 2 — ASR (`pipeline/asr.py`)
- Cache: `.cache/<hash>/asr.json`
- Contains `segments[]` each with `words[]` (each word has `start`, `end`, `word`)
- If transcription quality is poor, try `--model large-v3`
- Language auto-detected; force with env var if needed: check mlx_whisper docs

### Stage 3 — Diarization (`pipeline/diarize.py`)
- Cache: `.cache/<hash>/diarization.json`
- List of `{speaker, start, end}` segments
- Requires `HUGGINGFACE_TOKEN` — will raise `RuntimeError` if missing
- Runs on MPS (Apple Silicon GPU) — slow on first run, fast on subsequent (cached)
- Speaker labels are `SPEAKER_00`, `SPEAKER_01`, etc.

### Stage 4 — Merge (`pipeline/merge.py`)
- No separate cache — runs in-memory, output saved as `.cache/<hash>/segments.json`
- Logic: assign each word to closest speaker segment → group into speaker turns → split long turns
- Tunable via env: `MAX_SEGMENT_SECONDS` (default 15), `MAX_SEGMENT_CHARS` (default 80)
- Split priority: sentence boundaries (`[.?!。？！]`) > duration limit > char limit

### Stage 5 — SRT writer (`pipeline/srt_writer.py`)
- Writes `<video>.srt` next to the input file
- Standard SRT format: index, timestamp range, text, blank line

## Common Issues

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| `HUGGINGFACE_TOKEN is not set` | Missing .env | Create `.env` with token |
| `401 Unauthorized` from pyannote | Token wrong or licence not accepted | Accept both model licences on HuggingFace |
| Subtitles misaligned | Wrong speaker assignment at segment boundaries | Inspect `.cache/<hash>/diarization.json` and `asr.json` |
| All subtitles to same speaker | Short video or very overlapping speech | Check diarization JSON for single-speaker output |
| `burn_subs.py` produces no audio | ffmpeg mapping issue | The script maps audio from original — ensure original has audio track |
| `burn_subs.py` silently does nothing | Passed a file path, old script only accepted folders | Pass the `.mp4` directly: `uv run burn_subs.py video.mp4` (fixed in current version) |
| Cache not clearing | `--no-cache` hashes by file path | If you moved the file, hash changes — old cache left behind |

## Blurring Faces in Video

`mosaic_faces.py` detects and blurs all faces using MediaPipe + CSRT tracking. It auto-downloads the BlazeFace model on first run (~1 MB, stored in `.cache/`).

```bash
# Single file — output is <video>_mosaic.mp4
uv run mosaic_faces.py path/to/video.mp4

# Custom output path
uv run mosaic_faces.py input.mp4 output.mp4
```

**How it works:**
- MediaPipe detects faces every 8 frames (configurable via `FaceTrack.DETECT_INTERVAL`)
- OpenCV CSRT tracker fills in between detections — fast without re-detecting every frame
- Blur is Gaussian with kernel size proportional to face size
- Output is re-encoded with `libx264` and original audio preserved

**Combining with subtitles:**
```bash
uv run transcribe.py video.mp4          # generate SRT
uv run mosaic_faces.py video.mp4        # blur faces → video_mosaic.mp4
uv run burn_subs.py video_mosaic.mp4    # burn subs into mosaic version
```

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Faces not detected | Low confidence threshold | Lower `min_confidence` (default 0.3) |
| Blur lags behind fast movement | Tracker losing target | Reduce `DETECT_INTERVAL` (e.g. 4) |
| Model download fails | No internet / firewall | Manually download `.tflite` to `.cache/` |

## Manually Correcting Subtitles

When Whisper's transcription is wrong but the timing is acceptable, edit the SRT directly rather than re-running ASR:

1. Open `<video>.srt` and fix the text while keeping all timestamps intact
2. Re-burn: `uv run burn_subs.py <video>.mp4`

To replace the entire transcript with a known-correct script (e.g. a prepared speech):
- Read the existing SRT to get the time segments
- Distribute the correct text across those segments, preserving the `-->` lines
- Write the updated SRT, then re-burn

This is faster than a full pipeline re-run and avoids re-downloading models.

## Modifying the Pipeline

See `references/extending-the-pipeline.md` for guidance on:
- Adding a new pipeline stage
- Swapping the ASR backend
- Adding subtitle translation
- Changing output format (VTT, ASS)
