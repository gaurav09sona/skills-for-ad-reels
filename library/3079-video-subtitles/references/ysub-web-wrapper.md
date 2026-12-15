# YSub Web App Wrapper

## Overview

YSub is a FastAPI web wrapper around the CLI subtitle pipeline. It provides a web UI for non-technical users while reusing the same core translation logic.

**Tested and working:** Real YouTube link (`https://youtu.be/sboNwYmH3AY`) → video + subtitles generated successfully.

## Architecture

```
Browser → FastAPI (main.py) → SQLite (jobs) → Background Thread → Worker → yt-dlp + AI
                ↓
        translator.py (AI translation)
        downloader.py (yt-dlp wrapper)
```

## Project Structure

```
ysub/
├── app/
│   ├── main.py          # FastAPI routes + inline HTML templates
│   ├── config.py        # Settings from .env
│   ├── models.py        # SQLite schema (jobs, translations)
│   ├── translator.py    # AI translation logic
│   ├── downloader.py    # yt-dlp wrapper
│   └── worker.py        # Background job processor
├── tests/               # TDD test suite (60 tests)
├── downloads/           # Output directory
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Working Background Task Pattern

FastAPI BackgroundTasks fails silently on Windows. Use threading:

```python
def process_job_background(job_id: int):
    import threading
    def _process():
        try:
            from app.config import settings
            from app.models import Database
            from app.worker import JobWorker
            db = Database(settings.download_dir / "ysub.db")
            w = JobWorker(db=db, download_dir=settings.download_dir)
            w.process_job(job_id)
            db.close()
        except Exception as e:
            print(f"Background task error: {e}")
    thread = threading.Thread(target=_process, daemon=True)
    thread.start()
```

## Database Init Pattern

Use app.state instead of module-level variables:

```python
@app.on_event("startup")
async def startup():
    app.state.db = Database(settings.download_dir / "ysub.db")
    app.state.worker = JobWorker(db=app.state.db, download_dir=settings.download_dir)

def get_db():
    return app.state.db
```

## Test Fixture Pattern

```python
@pytest.fixture(autouse=True)
def setup_db():
    test_db_path = settings.download_dir / "test.db"
    app.state.db = Database(test_db_path)
    app.state.worker = None
    yield
    try:
        app.state.db.close()
    except Exception:
        pass
    import os
    try:
        if test_db_path.exists():
            os.remove(test_db_path)
    except PermissionError:
        pass
```

## Windows Testing

```bash
/c/Users/SMANSA/AppData/Local/Programs/Python/Python314/python.exe -m pytest tests/ -p no:asyncio
```

## Dark Theme

```python
BASE_STYLES = """*{box-sizing:border-box;margin:0;padding:0}
body{background:#1a1a2e;color:#eaeaea;font-family:'Segoe UI',system-ui,sans-serif}
h1{color:#e94560}.card{background:#16213e;border:1px solid #0f3460;border-radius:12px;padding:25px}
button{background:#e94560;color:#fff;border:none;border-radius:8px;padding:12px 24px}
"""
```

## Cloudflare Tunnel

```bash
"C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://localhost:8000
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Main UI (Download page) |
| GET | /library | Job list |
| GET | /library/{id} | Job detail + translate link |
| GET | /settings | Configuration page |
| POST | /api/jobs | Create job |
| GET | /api/jobs | List jobs |
| GET | /api/jobs/{id} | Get job |
| DELETE | /api/jobs/{id} | Delete job |
| GET | /download/{id}/subtitle-en | Download English SRT |
| GET | /download/{id}/subtitle | Download translated SRT |
| GET | /download/{id}/video | Download video |

## Subtitle Translation Flow

YSub downloads video + subtitles. Translation is handled by subtitle-translator (separate service).

```
YSub (localhost:8000)              subtitle-translator (localhost:3000)
┌─────────────────────┐           ┌─────────────────────────────┐
│ 1. Paste URL        │           │                             │
│ 2. Download video   │           │                             │
│ 3. Download .srt    │           │                             │
│ 4. Click "Translate"│ ────────→ │ 5. Upload .srt              │
│                     │           │ 6. Translate (120+ bahasa)  │
│                     │ ←──────── │ 7. Download .id.srt         │
└─────────────────────┘           └─────────────────────────────┘
```

## TDD Workflow

1. RED: Write failing test
2. Verify RED: Confirm test fails
3. GREEN: Write minimal code
4. Verify GREEN: Confirm test passes
5. REFACTOR: Clean up

Test count: 65 tests, all passing.

## Real Test Results

For `https://youtu.be/sboNwYmH3AY` (17 min):
- video.mp4: 95MB
- subtitle.en.srt: 112KB
- subtitle.id.srt: 116KB

## Configuration

Create .env:
```
OPENROUTER_API_KEY=your-key
OPENROUTER_API_URL=https://rk7xybk.abc-tunnel.us/v1/chat/completions
SUBTITLE_TRANSLATOR_URL=http://localhost:3000
```

Without API key: subtitles downloaded but not translated (keeps English).