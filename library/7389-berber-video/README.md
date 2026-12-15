<p align="center">
  <img src="static/video-use-banner.png" alt="Berber Video" width="100%">
</p>

# Berber Video

**Berber Video** — edit videos with **Grok** (xAI). 100% open source.

Drop raw footage in a folder, chat with Grok, get `final.mp4` back. Works for any content — talking heads, montages, tutorials, travel, interviews — without presets or menus.

Powered by Grok from xAI. The entire video processing pipeline runs **locally on your machine**. Only audio transcription (optional) goes to ElevenLabs. Your videos never leave your computer.

Based on the original [browser-use/video-use](https://github.com/browser-use/video-use) project, adapted and rebranded for seamless use with Grok.

## What it does

- **Cuts out filler words** (`umm`, `uh`, false starts) and dead space between takes
- **Auto color grades** every segment (warm cinematic, neutral punch, or any custom ffmpeg chain)
- **30ms audio fades** at every cut so you never hear a pop
- **Burns subtitles** in your style — 2-word UPPERCASE chunks by default, fully customizable
- **Generates animation overlays** via [HyperFrames](https://github.com/heygen-com/hyperframes), [Remotion](https://www.remotion.dev/), [Manim](https://www.manim.community/), or PIL — spawned in parallel
- **Self-evaluates the rendered output** at every cut boundary before showing you anything
- **Persists session memory** in `project.md` so next week's session picks up where you left off

## Setup with Grok

### Option A — Chat with Grok (recommended)

1. Go to [grok.com](https://grok.com) or the Grok app / X and start a conversation with Grok.
2. Paste this setup prompt:

```text
Set up Berber Video for me.

Read install.md first to install this repo, wire up ffmpeg, register the skill if possible, and set up the ElevenLabs API key — ask me to paste it when you need it. Then read SKILL.md for daily usage, and always read helpers/ because that's where the editing scripts live. After install, don't transcribe anything on your own — just tell me it's ready and wait for me to drop footage into a folder.
```

3. Grok will guide you through cloning, installing dependencies, and configuring the API key.
4. Once ready, `cd` into your footage folder and continue chatting with Grok (or any coding agent that supports Grok / xAI).

### Option B — Manual install

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/berber-video.git ~/Developer/berber-video
cd ~/Developer/berber-video

# 2. Install deps
uv sync                         # or: pip install -e .
# Install ffmpeg (required)
# macOS: brew install ffmpeg
# Ubuntu: sudo apt install ffmpeg
# Windows: use winget or download from https://ffmpeg.org

# optional
# brew install yt-dlp   or   pip install yt-dlp

# 3. Add your ElevenLabs API key (for transcription)
cp .env.example .env
# Edit .env and put:
# ELEVENLABS_API_KEY=your_key_here
# Optional: XAI_API_KEY=your_xai_key_here
```

### Option C — Use with coding agents that support Grok / xAI

Many agents (Cursor, Continue, Aider, custom OpenAI-compatible clients, etc.) can point to the xAI API (`https://api.x.ai/v1`) with model `grok-3` or `grok-4`.  

Symlink the skill if your agent supports skills directories:

```bash
ln -sfn ~/Developer/berber-video ~/.your-agent/skills/berber-video
```

Or simply reference / import `SKILL.md` in the conversation.

## How it works

The LLM (Grok) never watches the video. It **reads** it — through two layers that together give it everything it needs to cut with word-boundary precision.

**Layer 1 — Audio transcript (always loaded).** One ElevenLabs Scribe call per source gives word-level timestamps, speaker diarization, and audio events. All takes pack into a single ~12KB `takes_packed.md` — the primary reading view for Grok.

**Layer 2 — Visual composite (on demand).** `timeline_view` produces a filmstrip + waveform + word labels PNG for any time range. Called only at decision points.

> Naive approach: 30,000 frames × 1,500 tokens = **45M tokens of noise**.  
> Berber Video: **12KB text + a handful of PNGs**.

## Pipeline

```
Transcribe ──> Pack ──> Grok Reasons ──> EDL ──> Render ──> Self-Eval
                                                              │
                                                              └─ issue? fix + re-render (max 3)
```

## Requirements

- Python ≥ 3.10
- ffmpeg + ffprobe
- ElevenLabs API key (free tier available) — only for transcription
- Optional: xAI API key if you want to call Grok programmatically
- Optional: yt-dlp, Node.js (for HyperFrames/Remotion), Manim

## License

MIT

---

**Original project**: [browser-use/video-use](https://github.com/browser-use/video-use)  
**This edition**: **Berber Video** — Optimized for seamless use with **Grok by xAI**.
