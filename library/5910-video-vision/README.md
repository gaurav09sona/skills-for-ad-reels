# Video Vision — Agent Skill

Give Claude (or any skill-aware agent) the ability to **watch and understand local video files**. The skill extracts sampled frames with `ffmpeg` and generates a timestamped transcript with local Whisper, then Claude reasons over both — answering questions with `[MM:SS]` timestamp citations.

Fully offline after the first Whisper model download. No API keys. No cloud round-trips.

## What it can do

1. Generate a full word-for-word transcript with timestamps
2. Summarize long videos (lectures, meetings, podcasts, keynotes)
3. Answer audio questions ("what did they say about X?")
4. Answer visual questions ("what's on screen at 1:30?")
5. Find specific moments — topics, objects, events
6. Read on-screen text (slides, whiteboards, code, UI, signs)
7. Produce meeting minutes and action items
8. Generate chapter markers / timestamped table of contents
9. Cross-check transcript drift against burned-in captions or slide text
10. Turn tutorials into step-by-step written docs
11. Describe scenes for accessibility (audio descriptions, caption drafting)

## Install

### Claude Code

```bash
git clone https://github.com/Moh4696/claude-video-vision ~/.claude/skills/video-vision
```

Or project-scoped:

```bash
git clone https://github.com/Moh4696/claude-video-vision .claude/skills/video-vision
```

Claude Code auto-discovers the skill on next launch.

### Other skill-aware agents

Drop the `video-vision/` folder wherever your agent loads skills from. The `SKILL.md` frontmatter is the standard Anthropic Agent Skill format.

## Requirements

- `ffmpeg` and `ffprobe` on PATH — `brew install ffmpeg` (macOS) or `apt install ffmpeg` (Debian/Ubuntu)
- Python 3.9+
- `pip install -U openai-whisper` — first run downloads ~150 MB for the `base` model to `~/.cache/whisper`

## Usage

Just mention a video path in chat. The skill triggers automatically:

> "Summarize `~/Movies/keynote.mp4`"
> "What's on screen at 3:20 in `demo.mov`?"
> "Find the moment they mention pricing in `podcast.mp4`"

Under the hood the agent runs:

```bash
python3 scripts/analyze_video.py --video /path/to/video.mp4 \
    [--fps 1] [--max-width 1024] [--whisper-model base] [--no-transcribe]
```

Returns a JSON manifest with frame paths + a timestamped transcript. The agent reads only the frames relevant to the question.

## How it works

```
video.mp4 ─┬─► ffmpeg  ──► sampled frames (JPEG on disk)
           └─► Whisper ──► timestamped transcript (JSON)
                                  │
                                  ▼
                              Claude reasons,
                              cites [MM:SS]
```

- **Frame sampling** — ffmpeg `fps` filter at a configurable rate, scaled to `--max-width`. Frames land in an ephemeral `$TMPDIR` dir. Claude only `Read`s the frames it actually needs.
- **Transcription** — `openai-whisper` (local). Model sizes: `tiny` → `base` → `small` → `medium` → `large-v3`.
- **Orchestration** — `analyze_video.py` runs both stages in parallel and prints one combined JSON manifest.

## Parameter guide

| Intent | `--fps` | `--max-width` | Whisper |
|---|---|---|---|
| Summarize long video (>20 min) | `0.25` | `768` | `base` |
| General Q&A, short clip | `1` | `1024` | `base` |
| Detailed visual / OCR | `2` | `1280` | `base` |
| Noisy audio / accents | — | — | `small` or `medium` |
| Audio-only question | skip frames | — | `base` |
| Visual-only question | `1`–`2` | `1024` | `--no-transcribe` |

## Limits

- Local files only (no YouTube / URL input — use `yt-dlp` to download first)
- No speaker diarization (Whisper segments by silence, not speaker)
- No non-speech audio events (music, laughter, alarms)
- Frame timestamps are sampling-interval midpoints, not exact decode PTS

## Credits

Inspired by [jordanrendric/claude-video-vision](https://github.com/jordanrendric/claude-video-vision) (MCP-based plugin). This version is a **portable Agent Skill** — pure Python scripts, no Node.js, no MCP server, drops into any skill-aware agent.

## License

MIT
