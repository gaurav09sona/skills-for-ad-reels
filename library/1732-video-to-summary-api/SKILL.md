---
name: video-to-summary-api
description: Download or ingest online/local video and audio, extract and normalize speech, transcribe content using Whisper API (OpenAI or compatible), and create a structured fast-reading summary with source traceability. Use for video-to-text, audio transcription, long-video notes, lecture or podcast summaries, timestamped transcripts, and workflows starting from a video URL or local media file.
---

# Video to Summary (Whisper API)

Turn a URL or local media file into reusable transcript artifacts and a concise Markdown summary using Whisper API for transcription.

## Platform Support

This skill works on **macOS, Windows, and Linux**. It automatically uses Shutter Encoder's built-in ffmpeg/ffprobe when available, falling back to system tools if present.

**Shutter Encoder** is a free, cross-platform video processing tool that includes ffmpeg:
- **Download:** https://www.shutterencoder.com/
- **No installation required on macOS** - just drag the app to /Applications
- **Windows/Linux** - Install the desktop application

The skill will automatically detect and use Shutter Encoder's tools.

## Workflow

1. Confirm that the user is authorized to download/process the source. Never bypass DRM, paywalls, authentication, or site restrictions.
2. Check dependencies with `scripts/setup.sh --check`. Install Shutter Encoder if ffmpeg/ffprobe is missing.
3. Set up Whisper API credentials:
   - Create `~/.config/video-to-summary-api/config.sh` with your API key:
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```
   - For OpenAI-compatible services, also set:
   ```bash
   export OPENAI_BASE_URL="https://your-endpoint.example.com/v1"
   ```
4. Run `scripts/run.sh INPUT --output-dir OUTPUT`. `INPUT` may be a local audio/video path or any URL supported by yt-dlp.
5. Inspect `run.json`, `transcript.txt`, and `transcript.json`. If a chunk failed or the transcript is visibly corrupt, repair the failing stage before summarizing.
6. Summarize from the transcript and write `summary.md` beside it. For long input, summarize chunk texts first, then synthesize them; do not truncate the tail of the transcript.
7. Report the source, duration, transcript path, summary path, model, detected/requested language, and important ASR uncertainty.

## Default command

```bash
scripts/run.sh "<URL-or-local-file>" \
  --output-dir "<output-directory>"
```

Useful options:

```bash
--language zh              # Omit for auto-detection (zh, en, ja, ko, etc.)
--model whisper-1          # Default model (whisper-1, large-v3, etc.)
--chunk-seconds 600        # Split long audio into chunks (min 30s)
--cache-dir ~/.cache/video-to-summary-api
--download-only            # Only download media, skip transcription
```

Use explicit, narrowly scoped output directories. The script is resumable: it reuses completed downloads, normalized audio, chunks, and per-chunk ASR JSON.

## Environment responsibility

Treat environment setup as part of the task:

- **Required:** Python 3, yt-dlp (pip install yt-dlp), openai, requests
- **Optional:** Shutter Encoder (auto-detects ffmpeg/ffprobe) or system ffmpeg/ffprobe
- If Shutter Encoder is not found and ffmpeg/ffprobe are missing in PATH, install Shutter Encoder
- Python packages: `pip install openai requests yt-dlp`
- No local AI model required; transcription happens via Whisper API
- Do not ask the user to manually install a routine missing dependency unless installation fails because of external restrictions

## Platform-specific Setup

### macOS

1. Download Shutter Encoder from https://www.shutterencoder.com/
2. Drag `Shutter Encoder.app` to `/Applications`
3. Install Python packages: `pip install openai requests yt-dlp`

The skill automatically uses `/Applications/Shutter Encoder.app/Contents/app/Library/ffmpeg` and `ffprobe`.

### Windows

1. Download and install Shutter Encoder from https://www.shutterencoder.com/
2. Install Python packages: `pip install openai requests yt-dlp`

The skill automatically detects Shutter Encoder in:
- `C:\Program Files\Shutter Encoder\`
- `C:\Program Files (x86)\Shutter Encoder\`
- `%APPDATA%\Shutter Encoder\`
- `%LOCALAPPDATA%\Shutter Encoder\`

### Linux

1. Download and install Shutter Encoder from https://www.shutterencoder.com/
2. Install Python packages: `pip install openai requests yt-dlp`

The skill automatically detects Shutter Encoder in:
- `/opt/ShutterEncoder/`
- `/usr/local/ShutterEncoder/`
- `/usr/ShutterEncoder/`
- `~/.local/ShutterEncoder/`

## API Configuration

Create `~/.config/video-to-summary-api/config.sh`:

```bash
#!/usr/bin/env bash
# OpenAI API key (required)
export OPENAI_API_KEY="sk-..."

# Optional: Use compatible API endpoint (e.g., Groq, Together AI, local server)
# export OPENAI_BASE_URL="https://api.groq.com/openai/v1"

# Optional: Default model (whisper-1, large-v3, medium, small, base)
export WHISPER_MODEL="whisper-1"

# Optional: Request timeout in seconds
export REQUEST_TIMEOUT=600
```

Or set environment variables directly:

```bash
export OPENAI_API_KEY="your-key"
scripts/run.sh input.mp4 --output-dir ./output
```

Compatible services:
- OpenAI: `https://api.openai.com/v1` (default)
- Groq: `https://api.groq.com/openai/v1` (fast, free tier)
- Together AI: `https://api.together.xyz/v1`
- Local: `http://localhost:8000/v1` (if you run a local Whisper server)

## Summary contract

Create `summary.md` in the output directory with this structure when the user provides no other format:

```markdown
# <title>

## 一句话结论

## 核心观点

## 内容脉络

## 关键事实与例子

## 可执行启示

## 不确定性与待核验项
```

Keep claims faithful to the transcript. Distinguish the speaker's claims from verified facts. Preserve useful timestamps from `transcript.json`. Flag suspicious names, numbers, technical terms, and obvious homophone errors instead of silently inventing corrections.

## Output layout

```text
OUTPUT/
├── source/                 # downloaded media when input is a URL
├── audio.wav               # 16 kHz mono PCM
├── chunks/*.wav            # bounded ASR inputs for long media
├── asr/*.json              # cached per-chunk API responses
├── transcript.txt          # readable timestamped text
├── transcript.json         # structured segments and metadata
├── run.json                # reproducibility manifest
└── summary.md              # generated by the agent
```

## Guardrails

- Prefer `yt-dlp`'s generic extractor; do not hard-code a specific site, playlist, or video ID.
- Do not download an entire playlist unless explicitly requested. Process one item by default.
- Respect API rate limits; the script splits long audio into chunks to stay within token/size limits.
- Use 16 kHz mono PCM for deterministic audio preparation and split long input to limit API request size.
- Never claim the summary is fact-checked merely because it matches the transcript.
- Never delete downloaded media or intermediate artifacts outside the selected output directory.
- Keep generated manifests portable: do not record API keys or full local absolute paths. Treat transcripts, downloaded media, source metadata, URLs, and API responses as private unless the user explicitly approves sharing them.
- Never hardcode or expose API keys in manifests or logs.