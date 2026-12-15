# video-comprehension

A Claude Code skill for deep video and course analysis. Gemini watches the actual video (every
frame, every second), Whisper transcribes the audio, a second LLM analyzes the transcript
independently, and Claude synthesizes everything into a master analysis with frameworks,
verbatim quotes, an implementation plan, and a comprehension test suite.

Also includes a one-shot script for short social clips (Instagram reels, TikToks, YouTube
Shorts, X videos): download, transcribe, summarize, in one command.

## Install

Copy the folder into your Claude Code skills directory:

```bash
git clone https://github.com/testedmedia/video-comprehension-skill.git
cp -r video-comprehension-skill ~/.claude/skills/video-comprehension
```

Claude Code picks it up automatically. Trigger it with things like "analyze this video",
"watch this course", "what does this teach", or by pasting a reel/short link.

## Requirements

- `ffmpeg` + `ffprobe` on PATH
- `yt-dlp` (for URL inputs)
- `pip install google-genai httpx`
- OpenAI Whisper CLI (`pip install openai-whisper`) for local transcription
- API keys via environment variables:

| Env var | Used for | Required? |
|---------|----------|-----------|
| `GEMINI_API_KEY` | Video understanding + summaries | Yes |
| `OPENAI_API_KEY` | Whisper API transcription (faster than local) | No |
| `SCRAPECREATORS_API_KEY` | Instagram without cookies | No |
| `INSTAGRAM_COOKIES` / `TIKTOK_COOKIES` | Path to Netscape cookie file for yt-dlp | No |

## Quick start

Short clip:

```bash
python3 scripts/social-reel-transcribe.py "https://www.instagram.com/reel/..." --pdf
```

Long video / course (the skill walks Claude through the full 8-step pipeline; the core step):

```bash
python3 scripts/gemini_watch.py lecture.mp4 analysis.md "Lecture Title" "Optional business context"
```

## How it works

See `SKILL.md` for the full pipeline: compress → split if >2.5h → Gemini video understanding →
Whisper transcript → independent second-model analysis → Claude synthesis → optional deploy as
an interactive playbook page.

## License

MIT
