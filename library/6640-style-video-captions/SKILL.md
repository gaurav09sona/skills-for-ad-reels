---
name: style-video-captions
description: Design and burn polished captions into vertical or horizontal videos using an existing SRT/VTT transcript or optional faster-whisper tiny transcription. Use when Codex needs non-generic social-video subtitles, branded typography, white and accent-color captions, animated ASS/libass captions, readable Shorts/Reels/TikTok captions, or a reusable caption design workflow.
---

# Style Video Captions

Create a new captioned video while preserving the source. Prefer an existing `.srt`; transcribe with faster-whisper tiny only when no timed transcript exists.

## Default Design Direction

Use the bundled **Archivo** variable font with this editorial-tech system:

- White primary text: `#FFFFFF`
- Electric-blue keyword: `#2F80FF`
- Blue keyword set in lightweight Barlow Condensed Italic and approximately 16% larger
- Ink-blue translucent box/outline: `#071A33`
- Maximum two lines and short phrases
- Bottom-center placement above mobile UI safe zones
- Short pop entrance and fade; avoid constant bouncing or per-letter chaos

Read [references/design-guidelines.md](references/design-guidelines.md) when changing the visual direction.

## Workflow

1. Inspect the video dimensions and duration.
2. Find a matching `.srt` or `.vtt`. If unavailable, generate an SRT with `scripts/transcribe_tiny.py`.
3. Generate styled ASS with `scripts/make_styled_ass.py`.
4. Render with a full ffmpeg build containing `subtitles/libass`; CapCut's bundled ffmpeg may not contain these filters.
5. Verify the final duration, video stream, audio stream, and readability from a captured frame.
6. Keep the input video and transcript.

## Standard Command

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>\scripts\style-video-captions.ps1" `
  -InputVideo "C:\path\video.mp4"
```

Use an existing SRT:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "<skill-dir>\scripts\style-video-captions.ps1" `
  -InputVideo "C:\path\video.mp4" `
  -SubtitleFile "C:\path\captions.srt"
```

Outputs:

- `<video>_subtitulos_estilo.ass`
- `<video>_subtitulos_estilo.mp4`
- `<video>_subtitulos_preview.jpg`

## Design Judgment

Use blue as emphasis, not as the only text color. White remains more reliable across changing footage. Maintain dark outline/box contrast because captions sit on images with unpredictable luminance.

Do not highlight filler words. Prefer nouns, verbs, numbers, and longer meaningful terms. Keep animation subordinate to reading.
