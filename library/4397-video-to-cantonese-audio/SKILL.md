---
name: video-to-cantonese-audio
description: Use when converting an English video or audio file to spoken Cantonese voiceover and subtitle tracks — extracts audio track, transcribes English dialogue, translates into natural colloquial Hong Kong Cantonese, generates duration-matched Cantonese MP3 via MiniMax TTS at natural reading speed (no audio stretching / no 拉長), outputs standard SRT/VTT subtitle files for video editing software, and generates a merged Cantonese MP4 video whose duration strictly matches the input video.
---

# Video to Cantonese Audio, Subtitle & Video Harness

Extract audio from an English video file, translate the spoken dialogue into authentic colloquial Cantonese, synthesize a female Cantonese voiceover MP3 (MiniMax TTS API) **at natural reading speed (never artificially stretched / 絕不拉長)** along with standard `.srt` and `.vtt` subtitle files, and automatically produce a localized `.mp4` video whose duration **strictly matches the input video**. Zero external npm dependencies.

## Key Principles

- **No Audio Stretching (絕不拉長語音)**:
  - The voiceover audio is synthesized at a consistent, crisp, natural human reading pace (`1.0x` default).
  - Audio is **never artificially slowed down or stretched** to fill dead air.
  - If speech ends before the video ends, it completes naturally with clean ending silence.
  - If speech ever exceeds the video duration, it is only accelerated slightly to prevent cutoff.
- **Strict Video Duration Lock**:
  - The output `.mp4` video duration **strictly matches the original input video** (e.g. 6.00s in $\rightarrow$ 6.00s out).
- **Accurate Subtitles**:
  - Subtitle timestamps (`.srt` and `.vtt`) correspond strictly to the actual spoken audio duration.
- **Natural Hong Kong Colloquial Phrasing**:
  - Automatically translates English speech into concise, punchy Cantonese (口語化繁體字，如「咪」、「唔好」、「嘅」、「傾偈」、「撳掣」).

## Usage

```bash
# Process single video (generates .mp4, .mp3, .srt, .vtt)
node ~/.claude/skills/video-to-cantonese-audio/harness.mjs <video-file>

# Process multiple videos in batch
node ~/.claude/skills/video-to-cantonese-audio/harness.mjs video1.mp4 video2.mp4 video3.mp4

# Skip generating the merged video (only generate .mp3 and subtitles)
node ~/.claude/skills/video-to-cantonese-audio/harness.mjs video.mp4 --no-video

# Custom voice & fixed speed
node ~/.claude/skills/video-to-cantonese-audio/harness.mjs video.mp4 --voice "Cantonese_GentleLady" --speed 1.05
```

## Generated Outputs per Input

For an input file `my_video.mp4`:
1. `my_video_cantonese.mp4`: Localized video with Cantonese audio (strictly identical length to `my_video.mp4`).
2. `my_video_cantonese.mp3`: MiniMax Cantonese voiceover at natural reading speed (not stretched).
3. `my_video_cantonese.srt`: Standard SubRip subtitle file for Premiere, FCPX, DaVinci, CapCut.
4. `my_video_cantonese.vtt`: WebVTT subtitle file.

## API Keys

Keys are automatically resolved from environment variables or `~/.zshrc`:

1. `MINIMAX_API_KEY`: MiniMax API authorization key.
2. `GEMINI_API_KEY` / `GOOGLE_API_KEY`: Google AI Studio API key for transcription/translation.

## Voice Settings

| Voice ID | Style / Role |
|---|---|
| `Cantonese_ProfessionalHost（F)` | **Default**. Female host, clear, punchy, professional, and energetic. |
| `Cantonese_GentleLady` | Female, softer, warmer, and conversational tone. |

## CLI Options

| Flag | Description | Default |
|---|---|---|
| `--voice <id>` | MiniMax voice ID | `Cantonese_ProfessionalHost（F)` |
| `--speed <num>` | Speech speed multiplier | `1.0` (natural reading pace) |
| `--no-video` | Skip generating the merged `.mp4` video | `false` |
| `--model <model>` | MiniMax speech model | `speech-01-hd` |
| `--out <path>` | Custom output base path (single file) | `<input>_cantonese` |

## Requirements

- `node` (Node 18+)
- `ffmpeg` & `ffprobe` (for audio extraction & video muxing)
