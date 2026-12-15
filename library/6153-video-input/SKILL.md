---
name: video-input
description: "Analyzes video files by extracting frames and transcribing audio to understand what a video shows. Use this skill whenever the user provides or references a video file (.mp4, .mov, .webm, .avi, .mkv), asks about video content, wants to understand or replicate what a video demonstrates, mentions reels, screen recordings, tutorials, demos, or any task involving video — even if they don't explicitly say 'analyze'. This includes when users drop a video file path, share a reel they want to replicate, say 'watch this' or 'look at this clip', or reference any video content they want to understand or act on."
triggers:
  - "analyze this video"
  - "watch this"
  - "what's in this video"
  - "what does this show"
  - "look at this"
  - "check out this clip"
  - "process this reel"
  - "look at this recording"
  - video
  - reel
  - screen recording
  - tutorial video
  - .mp4
  - .mov
  - .webm
  - .avi
  - .mkv
---

# Video Content Understanding

Extract meaning from video files through frame extraction, audio transcription, and visual analysis. Everything runs locally — no paid APIs, no data leaves the machine.

## When This Skill Applies

- User provides a video file path or mentions a video they want understood
- Need to see what a video demonstrates: tools, workflows, code, UI steps
- Analyzing screen recordings, tutorials, reels, demos, presentations
- User wants to replicate something they saw in a video

## Prerequisites

**Required:** `ffmpeg` (includes `ffprobe`) — handles all frame and audio extraction.

**Optional:** `whisper-cpp` / `whisper-cli` — local audio transcription. Most short-form videos have on-screen captions, so this is a nice-to-have rather than essential.

Check before starting:
```bash
command -v ffmpeg &>/dev/null && echo "ffmpeg: ready" || echo "ffmpeg: MISSING — brew install ffmpeg"
command -v whisper-cli &>/dev/null && echo "whisper: ready" || echo "whisper: not installed (optional — brew install whisper-cpp)"
```

## Workflow

### Step 1: Extract frames, audio, and metadata

Run the bundled extraction script — it handles everything automatically, including choosing the right frame rate based on video duration:

```bash
bash ~/.claude/skills/video-input/scripts/analyze-video.sh "<video-path>"
```

The script:
- Detects video duration and picks an appropriate extraction rate (more frames for short videos, scene-detection for long ones)
- Extracts frames to `.video-input/frames/`
- Extracts and transcribes audio if whisper is available
- Writes metadata and a starter `analysis.md`

### Step 2: Analyze frames visually

Read each extracted frame using vision capabilities. Focus on:

- **On-screen text and captions** — most short-form videos have burned-in text that captures the narration
- **Code, terminal commands, and outputs** — exact syntax matters for replication
- **UI elements** — app names, tool interfaces, menus, settings shown
- **URLs, tool names, configuration** — anything needed to replicate the workflow

### Step 3: Use sub-agents for videos with many frames

This is critical for context efficiency. When a video produces more than ~15 frames, loading all images into one conversation burns through the context window fast. Instead:

1. **Main agent** runs the extraction script and gets the frame count
2. **Spawn sub-agents** to analyze batches of 5-10 frames each — each sub-agent reads its frames visually and writes text descriptions to a file (e.g., `batch_1_notes.txt`)
3. **Main agent reads the text summaries** (not images) to synthesize the final understanding

This cuts context usage by ~90%. The main agent never loads frame images directly — it works from the text notes the sub-agents produced.

### Step 4: Synthesize understanding

Combine frame analysis with any transcription to produce:

1. **What the video shows** — tools, workflows, techniques demonstrated
2. **Key details** — commands, configurations, URLs, tool names extracted verbatim
3. **Actionable next steps** — install a tool, build a workflow, apply a technique, create something

Write the synthesis to `.video-input/analysis.md`.

## Short-Form Video Notes

Videos under 90 seconds (reels, shorts, TikToks, clips) are the most common input:

- Frame extraction at 0.5 fps (one frame every 2 seconds) captures everything meaningful
- Burned-in captions are near-universal — frame analysis alone usually captures all spoken content
- The typical pattern: identify the tool shown → find its docs → replicate the workflow
- After understanding the video, the natural next step is usually to act on it (install something, build something, create a skill from it)

## Cleanup

After analysis is complete and the user has what they need:
```bash
rm -rf .video-input
```

## Working Directory Structure

```
.video-input/
├── frames/           # Extracted video frames (JPGs)
├── audio.wav         # Extracted audio (if audio stream present)
├── transcription.srt # Whisper output (if whisper available)
├── analysis.md       # Final synthesis
└── metadata.json     # Video metadata (duration, resolution, frame count)
```
