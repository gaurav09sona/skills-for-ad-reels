# Video Subtitles — Web App Integration

## YSub Web App
- **Path:** ~/workspace/ysub/
- **Extends:** This CLI pipeline with a web UI
- **Stack:** FastAPI + SQLite + BackgroundTasks

## How It Integrates
1. User submits YouTube URL via web form
2. API creates job in SQLite
3. BackgroundTasks triggers Worker
4. Worker uses this pipeline's logic:
   - `_download_video()` → yt-dlp
   - `_download_subtitles()` → yt-dlp
   - `_translate_subtitles()` → OpenRouter AI
5. Results stored in SQLite
6. UI auto-refreshes to show progress

## Worker Pattern
```python
class JobWorker:
    def process_job(self, job_id):
        # 1. Download video
        # 2. Download subtitles
        # 3. Translate subtitles (chunked, 40 lines)
        # 4. Store results
        # 5. Update status
```

## Key Difference from CLI
- CLI: Single video, manual process
- Web App: Queue multiple videos, automatic processing, history
