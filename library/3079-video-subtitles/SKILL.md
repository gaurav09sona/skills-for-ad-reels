---
name: video-subtitles
description: "Download YouTube videos with subtitles, AI-translate subtitle languages, burn subtitles into video. Self-hosted pipeline."
platforms: [linux, macos, windows]
tags: [youtube, subtitles, translation, ai, ffmpeg, yt-dlp, docker]
---

# Video Subtitle Pipeline

## When to use

Use when the user wants to:
- Download a YouTube video WITH its subtitle files
- Auto-translate subtitles from one language to another using AI
- Burn translated subtitles into the video (hardcoded captions)
- Set up a self-hosted VPS service for repeated subtitle translation

**Do NOT use for**: transcript extraction → content formats (summaries, threads, blogs). Use `youtube-content` for that.

## Dependencies

```bash
pip install yt-dlp pysrt requests
# ffmpeg required for subtitle burning (apt install ffmpeg / brew install ffmpeg)
```

## Pipeline

```
YouTube URL
  → yt-dlp download video + auto-sub (e.g. .en.srt)
  → pysrt parse SRT entries
  → AI translate in chunks (40 lines/chunk) to target language
  → Write translated .id.srt
  → (optional) ffmpeg burn subtitles into video
```

## Core Script

The main script lives at the project path. Key operations:

### 1. Download video + subtitles (no video download, subtitles only)
```bash
yt-dlp --write-auto-sub --sub-lang en --convert-subs srt \
       --skip-download -o "video" "URL"
```

### 2. Download video + subtitles (with video)
```bash
yt-dlp -f "bestvideo[height<=1080]+bestaudio/best[height<=1080]" \
       --merge-output-format mp4 \
       --write-auto-sub --sub-lang en --convert-subs srt \
       -o "video.%(ext)s" "URL"
```

### 3. AI Translation approach
- Parse SRT with `pysrt` into structured entries (index, start, end, text)
- Chunk subtitles into groups of ~40 lines (avoids token limits, allows progress tracking)
- Send each chunk to AI with numbered format, parse numbered response back
- Fallback: if translation fails, keep original English text for that chunk

### 4. Burn subtitles into video
```bash
ffmpeg -i video.mp4 \
  -vf "subtitles='subtitle.id.srt':force_style='FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,Outline=2'" \
  -c:a copy output.mp4
```

## AI Provider Options

| Provider | Cost | Endpoint | Notes |
|----------|------|----------|-------|
| 9router (self-hosted) | Free | rk7xybk.abc-tunnel.us/v1/chat/completions | User's own proxy |
| FreeModel (MiMo) | Free | api.freemodel.dev/v1/chat/completions | Good quality |
| Groq | Free tier | api.groq.com/openai/v1/chat/completions | Fast inference |
| Ollama | Free (local) | localhost:11434/v1/chat/completions | Needs GPU for speed |
| OpenAI | Paid | api.openai.com/openai/v1/chat/completions | Most reliable |

Environment variables:
- `OPENROUTER_API_URL` — chat completions endpoint (default: 9router)
- `OPENROUTER_API_KEY` — API key
- `OPENROUTER_MODEL` — model identifier (default: mimo/mimo-v2.5)

### 9router Integration Notes

**Available models on 9router:**
- `mimo/mimo-v2.5-pro` — best quality
- `mimo/mimo-v2.5` — good balance (recommended)
- `mimo/mimo-v2-omni` — multimodal
- `mimo/mimo-v2-flash` — fastest

**SSE Response Format:** 9router returns responses with `data: ` prefix (Server-Sent Events format). Must strip before JSON parsing:
```python
import json
resp_text = response.text
if resp_text.startswith("data: "):
    resp_text = resp_text[6:]
content = json.loads(resp_text)["choices"][0]["message"]["content"]
```

**Model naming:** Use full path `mimo/mimo-v2.5`, not `google/gemini-*` (those don't work on 9router).

## Subtitle Translator Integration

For batch translation with 120+ languages, use [subtitle-translator](https://github.com/rockbenben/subtitle-translator) instead of custom translation. See `references/subtitle-translator-integration.md` for the integration pattern.

**When to use:** User says "use X instead of building", or you need batch processing / 120+ languages / bilingual output.

**Pattern:** YSub downloads video + .srt, subtitle-translator handles translation via browser. One-click flow with "Translate Subtitle" button.

## Web App Integration

The CLI pipeline can be wrapped in a web app for easier use. See `self-hosted-webapp` skill for the full workflow.

**YSub** (~/workspace/ysub/) is a web app that extends this pipeline:
- FastAPI backend with background job processing
- SQLite for job history
- Dark theme UI with progress tracking
- Download links for completed translations

**Architecture:**
```
User → Web UI → API → BackgroundTasks → Worker (this pipeline) → Results
```

## Self-Hosted VPS Deployment (Docker)

```yaml
# docker-compose.yml pattern
services:
  yt-subtitle:
    build: .
    environment:
      AI_API_URL: "https://api.freemodel.dev/v1/chat/completions"
      AI_API_KEY: ""
      AI_MODEL: "mimo/mimo-v2-pro"
    volumes:
      - ./downloads:/app/downloads
```

```bash
docker compose build
docker compose run yt-subtitle "URL_YOUTUBE"
docker compose run yt-subtitle --burn "URL_YOUTUBE"
```

## Web App Wrapper

For a full web UI wrapper around this pipeline, see `references/ysub-web-wrapper.md`. It covers:
- FastAPI + SQLite architecture
- Windows testing patterns (pytest with system Python)
- Inline HTML MVP approach
- Dark theme for developer tools
- Cloudflare tunnel for sharing

## Pitfalls

1. **No auto-subtitles**: Some videos have no auto-generated subtitles. yt-dlp silently skips — check for .srt file existence after download.
2. **SRT encoding**: Use `pysrt` with `error_handling='replace'` for non-UTF8 subtitle files.
3. **Translation chunking**: Don't send >50 lines per AI call — causes truncation and numbering mismatches. 40 lines/chunk is safe.
4. **FFmpeg subtitle path**: On Windows, SRT paths with backslashes break ffmpeg's subtitle filter. Use forward slashes or escape colons.
5. **yt-dlp format selection**: `bestvideo+bestaudio` may fail on some videos. Fallback to `best` if merge fails.
6. **API rate limits**: Add 0.5s delay between translation chunks. Handle 429 with exponential backoff.
7. **9router SSE response format**: 9router returns responses with `data: ` prefix (SSE format). Must strip prefix before JSON parsing: `json.loads(resp_text[6:])` not `response.json()`. See `references/9router-integration.md`.
8. **subtitle-translator is client-side**: It's a Next.js app with `output: export`. Cannot use `next start`. Must use `npx serve out -l 3000`. API keys are stored in browser localStorage, not config files — user must configure in browser UI.
9. **Windows SQLite file locking**: On Windows, SQLite connections may not close immediately. Use try/except on cleanup in tests: `try: db.close() except: pass` then `try: os.remove(path) except PermissionError: pass`.
10. **FastAPI app.state vs module variables**: When switching from module-level `db = None` to `app.state.db`, test fixtures must set `app.state.db` not `main.db`. Module variables aren't shared with app.state.
7. **Windows pytest**: Hermes venv may lack pytest. Use system Python: `/c/Users/SMANSA/AppData/Local/Programs/Python/Python314/python.exe -m pytest tests/ -p no:asyncio`
8. **SQLite Windows locking**: Test cleanup fails on Windows due to file locking. Wrap `os.remove()` in `try/except PermissionError`.
9. **FastAPI BackgroundTasks unreliable on Windows**: BackgroundTasks silently fails. Use threading instead:
   ```python
   import threading
   def process_job_background(job_id: int):
       def _process():
           worker.process_job(job_id)
       thread = threading.Thread(target=_process, daemon=True)
       thread.start()
   ```
10. **Database init with app.state**: Use `app.state.db` instead of module-level `db` variable. Tests must set `app.state.db` in fixture:
11. **Docker build fails on Windows**: `error getting credentials` when building Docker images. Workaround: use npm/yarn directly instead of Docker:
    ```bash
    # Instead of: docker build -t subtitle-translator .
    npm install && npm run build && npx serve@latest out -l 3000
    ```
12. **Playwright tab management**: When testing multi-app setups (e.g., YSub on :8000 + subtitle-translator on :3000), the browser may navigate away from the target app. Use `browser_tabs(action='new', url='http://localhost:3000/en')` to open a fresh tab instead of navigating the current one.
13. **subtitle-translator localStorage config**: Can be set programmatically via `page.evaluate()`. Key: `translation-method` = `"llm"`, `translation-configs` = `{"llm": {apiKey, url, model}}`. Must reload page after setting. See `references/subtitle-translator-integration.md`.
    ```python
    @pytest.fixture(autouse=True)
    def setup_db():
        app.state.db = Database(test_db_path)
        yield
        app.state.db.close()
    ```

## CEO Review Findings

See `references/ceo-review-findings.md` for the 7 improvements identified during CEO review (progress persistence, batch support, tests, etc.). Implement when requested.

## Output Files

| File | Description |
|------|-------------|
| `video.mp4` | Video without burned subtitles |
| `video.en.srt` | Original English auto-subtitles |
| `video.id.srt` | AI-translated Indonesian subtitles |
| `video_subtitle_id.mp4` | Video with burned-in Indonesian subtitles |
