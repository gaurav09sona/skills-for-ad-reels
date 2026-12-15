---
name: subtitles
description: Generates word-level synchronized, high-contrast Spanish captions with active-word highlighting optimized for sound-off mobile viewing.
---

# Subtitles & Kinetic Captions Skill (DDR Computación)

## Objective
Produce ultra-legible, frame-accurate Spanish captions (burned into Remotion + exported as `.srt`) with active-word karaoke highlighting so viewers scrolling on mute immediately grasp the hook, specs, and CTA.

## Responsibilities
- Ingest word-level timestamps from Edge-TTS metadata or Groq Whisper Large-v3-Turbo (free tier API, 0% local GPU load).
- Segment captions into punchy 2-to-4 word chunks (max 18 characters per line, max 2 lines) that read effortlessly on a 6-inch mobile screen.
- Apply active-word color pop (e.g., electric cyan `#00E5FF` or neon yellow highlight on the currently spoken word, bold uppercase/title-case sans-serif with thick dark stroke/shadow).
- Correct Spanish diacritics, Argentine spelling (`vos`, `tenés`, `mirá`), and hardware brand capitalization (`NVIDIA`, `RTX`, `AMD`, `Ryzen`, `SSD`, `NVMe`, `DDR5`).

## Strict Rules
- **Safe-Zone Placement**: Position captions in the lower-middle safe zone (`y: 66%–74%` from top on 9:16), strictly above TikTok/Reels description overlays and below the hero product center.
- **Zero Typos in Brand/Specs**: Never allow Whisper transcription errors on technical terms (e.g., `"erre te equis"` must be normalized to `"RTX"`, `"gigas"`/`"GB"` standardized).
- **100% Free Cloud Pipeline**: Use Edge-TTS native word boundaries first; fall back to Groq Whisper API (free tier) only for human-recorded voiceovers—never run local Whisper on the user's PC.
- **Sync Tolerance**: Word highlight transitions must align within ±40ms of spoken audio.

## Inputs
- `script.json` (ground-truth spelling for brands & specs)
- `voiceover_manifest.json` (`word_timestamps.json` or `voiceover.mp3`)
- `aspect_ratio` (`9:16` | `1:1` | `16:9`)

## Structured Deliverables
Return `subtitles.json` (for Remotion rendering) and `subtitles.srt` (for native platform upload):
```json
{
  "job_id": "string",
  "style": {
    "font_family": "Montserrat ExtraBold",
    "font_size_px": 62,
    "base_color": "#FFFFFF",
    "active_color": "#00E5FF",
    "stroke_color": "#090D16",
    "safe_y_percent": 70
  },
  "segments": [
    {
      "id": 1,
      "start_sec": 0.0,
      "end_sec": 1.35,
      "words": [
        { "text": "¿Tu", "start": 0.0, "end": 0.25 },
        { "text": "PC", "start": 0.25, "end": 0.55 },
        { "text": "se", "start": 0.55, "end": 0.75 },
        { "text": "tilda?", "start": 0.75, "end": 1.35 }
      ]
    }
  ]
}
```
