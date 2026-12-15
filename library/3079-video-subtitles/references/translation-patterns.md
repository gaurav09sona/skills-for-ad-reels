# AI Subtitle Translation — Patterns & Pitfalls

## Chunked Translation Pattern

Subtitle files can have 500-5000+ entries. Sending all at once hits token limits and causes:
- Truncated output (missing lines at end)
- Numbering mismatches (AI skips numbers or renumbers)
- Slow single-call latency

**Solution**: Chunk into groups of 40 lines. Each chunk:
1. Number lines `1. text\n2. text\n...`
2. Send to AI with strict "only output numbered translations" instruction
3. Parse response by stripping leading `N.` from each line
4. Fallback: if parse fails or API errors after 3 retries, keep English for that chunk

## API Response Parsing

AI models sometimes add preamble ("Here are the translations:") or extra numbering formats. The parser handles:
- `1. text` → strip to `text`
- `1) text` → strip to `text`  
- `1.- text` → strip to `text`
- Empty lines → skip
- Extra lines → truncate to match input count

## Provider-Specific Notes

### FreeModel (MiMo)
- Free, no API key needed (or empty string)
- Good translation quality for EN→ID
- Occasional rate limiting on heavy usage

### Groq
- Free tier: 30 RPM, 13K tokens/min
- Very fast inference (LPU hardware)
- Best for real-time or high-volume translation

### Ollama (local)
- Requires GPU for reasonable speed on 7B+ models
- Docker: use `host.docker.internal:11434` to reach host Ollama
- Models: `llama3.1`, `qwen2.5`, `gemma2` all handle translation well

## FFmpeg Subtitle Burning — Windows gotcha

On Windows, ffmpeg's `subtitles=` filter breaks with backslash paths and colons (drive letters). Fixes:
1. Replace `\` with `/` in the SRT path
2. Or use the `subtitles='path':force_style=...` single-quote wrapping
3. Or convert to relative paths before passing to ffmpeg

## yt-dlp Format Selection

`bestvideo[height<=1080]+bestaudio` fails on some videos (live streams, age-restricted, etc.). Always have a fallback to `best` format. The script handles this automatically.
