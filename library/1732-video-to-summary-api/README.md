# Video to Summary API

Cross-platform video transcription and summarization skill using Whisper API.原项目地址 https://gitee.com/yossi-lee/skills-video-to-summary

## Features

- **Cross-platform:** macOS, Windows, Linux
- **Automatic ffmpeg detection:** Uses Shutter Encoder's built-in tools
- **URL download:** Supports B站, YouTube, TikTok, and more via yt-dlp
- **API-based transcription:** No local AI model required
- **Fast processing:** Groq API offers free tier with excellent speed
- **Resumable:** Caches intermediate results for long videos

## Quick Start

### 1. Install Dependencies

#### macOS
```bash
# Download Shutter Encoder from https://www.shutterencoder.com/
# Drag to /Applications

pip install openai requests yt-dlp
```

#### Windows
```bash
# Install Shutter Encoder from https://www.shutterencoder.com/

pip install openai requests yt-dlp
```

#### Linux
```bash
# Install Shutter Encoder from https://www.shutterencoder.com/

pip install openai requests yt-dlp
```

### 2. Configure API Key

Create `~/.config/video-to-summary-api/config.sh`:

```bash
#!/usr/bin/env bash
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="https://api.groq.com/openai/v1"
export WHISPER_MODEL="whisper-large-v3-turbo"
```

### 3. Run

```bash
cd ~/.pi/agent/skills/video-to-summary-api
bash scripts/run.sh "https://www.bilibili.com/video/BV..." --output-dir ./output
```

## Shutter Encoder Integration

This skill automatically detects Shutter Encoder on all platforms:

| Platform | Detection Path |
|----------|----------------|
| macOS | `/Applications/Shutter Encoder.app/Contents/app/Library/` |
| Windows | `C:\Program Files\Shutter Encoder\` |
| Windows | `%LOCALAPPDATA%\Shutter Encoder\` |
| Linux | `/opt/ShutterEncoder/` |
| Linux | `~/.local/ShutterEncoder/` |

If Shutter Encoder is not found, falls back to system ffmpeg/ffprobe from PATH.

## Supported Video Sites

- Bilibili (B站)
- YouTube
- TikTok / 抖音
- Twitter / X
- Instagram
- And many more via yt-dlp

## Output Structure

```
output/
├── source/                 # Downloaded video/audio
├── audio.wav               # 16kHz mono PCM
├── chunks/                 # Segments for long videos
├── asr/                    # API response cache
├── transcript.txt          # Timestamped text
├── transcript.json         # Structured data
├── run.json                # Metadata
└── summary.md              # Generated summary
```

## License

MIT License