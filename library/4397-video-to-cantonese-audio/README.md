# Video to Cantonese Audio & Subtitle Harness (粵語影音在地化轉譯工具)

> Extract audio from English videos, translate dialogue into authentic, colloquial Hong Kong Cantonese, synthesize duration-matched female voiceovers with MiniMax TTS, and generate editor-ready SubRip (`.srt`) / WebVTT (`.vtt`) subtitles and merged video. Zero external npm dependencies.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Node: 18+](https://img.shields.io/badge/Node-18%2B-green.svg)](https://nodejs.org/)

---

## 🌟 Features (核心亮點)

- **Authentic Hong Kong Cantonese (道地口語化粵語)**: Powered by Gemini 2.5 Flash, translating spoken English directly into natural spoken Cantonese (「咪再」、「掣」、「傾偈」、「買單」、「燒錢」), rather than stiff written Chinese.
- **Strict Video Duration Lock (精確影片時長對齊)**: The merged output `.mp4` video duration strictly matches the input video down to the millisecond (e.g. 6.00s in $\rightarrow$ 6.00s out).
- **Natural Reading Speed (保持原速，絕不拖沓拉長)**: Synthesized at natural human speaking pace without artificial stretching. Leaves a clean natural tail buffer at the end of the clip.
- **Editor-Ready Subtitles (剪輯專屬字幕)**: Outputs standard `.srt` and `.vtt` segmented into concise 6–12 character reading cards with millisecond timestamps, ready to drop onto timelines in Premiere Pro, Final Cut Pro, DaVinci Resolve, or CapCut.
- **MiniMax High-Definition TTS**: Native Cantonese speech synthesis via MiniMax API (`speech-01-hd`) with female host voice (`Cantonese_ProfessionalHost（F)`).
- **Zero NPM Dependencies**: Built purely with native Node.js (Node 18+) standard modules (`node:child_process`, `node:fs`, `fetch`) and standard CLI tools (`ffmpeg`, `ffprobe`).

---

## 📦 Pipeline Architecture (處理管線)

```text
[Input English Video] (.mp4 / .mov / .webm)
         │
         ├──► 1. ffprobe & ffmpeg
         │       └── Detect video duration & extract audio track
         │
         ├──► 2. Gemini 2.5 Flash API
         │       └── English transcription + colloquial Cantonese translation (constrained by video duration)
         │
         ├──► 3. MiniMax TTS API (speech-01-hd)
         │       └── Synthesize natural Cantonese speech (Language Boost: Chinese,Yue)
         │
         ├──► 4. Subtitle Generator
         │       └── Segment and timestamp .srt & .vtt files to match actual spoken audio length
         │
         └──► 5. ffmpeg Muxer
                 └── Output final synchronized MP4 (exact duration), MP3, SRT & VTT
```

---

## 🚀 Quick Start (快速開始)

### Prerequisites

- **Node.js**: v18.0.0 or higher.
- **FFmpeg & FFprobe**: Installed and available in your `PATH`.
  ```bash
  # macOS
  brew install ffmpeg
  ```

### Environment Setup

Set your API keys in your environment (or in `~/.zshrc`):

```bash
export MINIMAX_API_KEY="your-minimax-api-key"
export GEMINI_API_KEY="your-google-ai-studio-gemini-api-key"
```

### Usage

```bash
# Clone the repository
git clone https://github.com/jefflee1990710/video-to-cantonese-audio.git
cd video-to-cantonese-audio

# Process a single video
node harness.mjs /path/to/video.mp4

# Process multiple videos in batch
node harness.mjs video1.mp4 video2.mp4 video3.mp4

# Only generate audio & subtitles (skip video remuxing)
node harness.mjs video.mp4 --no-video

# Custom voice or fixed speed
node harness.mjs video.mp4 --voice "Cantonese_GentleLady" --speed 1.05
```

---

## 📄 Output Files (產出檔案)

For every input `sample.mp4`, the harness outputs:

| Output File | Description |
|---|---|
| `sample_cantonese.mp4` | Localized video with Cantonese voiceover (100% matched duration). |
| `sample_cantonese.mp3` | Standalone MiniMax Cantonese voiceover audio track. |
| `sample_cantonese.srt` | Standard SubRip subtitle track for Premiere / DaVinci / FCPX / CapCut. |
| `sample_cantonese.vtt` | WebVTT subtitle track for web players. |

---

## ⚙️ CLI Options (參數說明)

| Flag | Description | Default |
|---|---|---|
| `--voice <id>` | MiniMax voice ID (`Cantonese_ProfessionalHost（F)`, `Cantonese_GentleLady`) | `Cantonese_ProfessionalHost（F)` |
| `--speed <num>` | MiniMax speech speed multiplier | `1.0` (natural reading pace) |
| `--no-video` | Skip generating the merged `.mp4` video | `false` |
| `--model <model>` | MiniMax TTS model | `speech-01-hd` |
| `--out <path>` | Custom output base path (single file mode) | `<input>_cantonese` |

---

## 🤖 Claude Code / Agent Skill Integration

This repository can also function as a skill for Claude Code and AI agents. Simply place or symlink the folder into `~/.claude/skills/video-to-cantonese-audio/` or `~/.agents/skills/video-to-cantonese-audio/`. The included `SKILL.md` defines the agent discovery metadata.

---

## 📄 License

MIT License © 2026 Jeff Lee
