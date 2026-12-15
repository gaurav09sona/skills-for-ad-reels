# Whisper API Transcription

This skill uses OpenAI's Whisper API (or compatible services) for speech-to-text transcription.

## Cross-Platform Support

This skill works on macOS, Windows, and Linux. It automatically uses **Shutter Encoder's** built-in ffmpeg and ffprobe:

- **macOS:** `/Applications/Shutter Encoder.app/Contents/app/Library/`
- **Windows:** `C:\Program Files\Shutter Encoder\` or `%LOCALAPPDATA%\Shutter Encoder\`
- **Linux:** `/opt/ShutterEncoder/` or `~/.local/ShutterEncoder/`

Download Shutter Encoder: https://www.shutterencoder.com/

If Shutter Encoder is not installed, the skill falls back to system ffmpeg/ffprobe from PATH.

## Supported Services

### OpenAI
```bash
export OPENAI_API_KEY="sk-..."
scripts/run.sh input.mp4 --output-dir ./output
```

### Groq (Fast, Free Tier)
```bash
export OPENAI_API_KEY="gsk_..."
export OPENAI_BASE_URL="https://api.groq.com/openai/v1"
export WHISPER_MODEL="whisper-large-v3"
scripts/run.sh input.mp4 --output-dir ./output
```

### Together AI
```bash
export OPENAI_API_KEY="..."
export OPENAI_BASE_URL="https://api.together.xyz/v1"
export WHISPER_MODEL="whisper-large-v3"
scripts/run.sh input.mp4 --output-dir ./output
```

### Local Whisper Server
If you run a local OpenAI-compatible Whisper server:
```bash
export OPENAI_BASE_URL="http://localhost:8000/v1"
export OPENAI_API_KEY="dummy-key"
scripts/run.sh input.mp4 --output-dir ./output
```

## Models

Common models supported by different providers:

| Provider | Models |
|----------|--------|
| OpenAI | `whisper-1` |
| Groq | `whisper-large-v3`, `whisper-medium`, `whisper-small` |
| Together AI | `whisper-large-v3`, `whisper-medium`, `whisper-small` |

Check your provider's documentation for available models.

## Language Codes

Common language codes:
- `zh` - Chinese
- `en` - English
- `ja` - Japanese
- `ko` - Korean
- `es` - Spanish
- `fr` - French
- `de` - German

Omit for automatic detection.

## API Pricing

OpenAI Whisper pricing (as of 2024):
- $0.006 / minute for `whisper-1`

Groq offers a generous free tier.

Check your provider's current pricing.

## Rate Limits

The skill automatically splits long audio into chunks (default 10 minutes) to:
- Stay within API file size limits
- Improve reliability
- Enable resume after interruptions

## Error Handling

If a chunk fails to transcribe:
1. The error is logged
2. The chunk is skipped (empty transcript)
3. Other chunks continue
4. You can retry by deleting the failed ASR JSON cache file

Cache files are in `output/asr/chunk_XXXX.json`.

## Troubleshooting

### "OPENAI_API_KEY not set"
Create a config file or set the environment variable:
```bash
export OPENAI_API_KEY="your-key-here"
```

### "Request timed out"
Increase timeout:
```bash
export REQUEST_TIMEOUT=1200
```

### "File too large"
The skill automatically splits audio. If still failing, reduce chunk size:
```bash
scripts/run.sh input.mp4 --output-dir ./output --chunk-seconds 300
```

### "Invalid API key"
Verify your API key is correct and active.