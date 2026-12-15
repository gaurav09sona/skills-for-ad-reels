---
name: scimotion-renderer
description: |
  Render SciMotion HTML animations to MP4 video using Puppeteer screencast + ffmpeg.
  Takes an animation.html + audio files and produces a final MP4 with merged narration audio.
  
  Use when: (1) rendering an HTML animation to video, (2) converting GSAP animation to MP4,
  (3) recording a web page as video with audio, (4) producing final video output from SciMotion pipeline.
  
  Triggers: "render video", "渲染视频", "export MP4", "screencast", "record animation",
  "produce video", "出片", "导出视频".
---

# SciMotion Renderer

Render HTML animation → MP4 video via Puppeteer screencast.

## Quick Start

1. Copy `scripts/render.js` into your project directory
2. Ensure `animation.html` and `audio/manifest.json` exist
3. Run: `node render.js`
4. Output: `output/final.mp4`

## Pipeline

```
animation.html?render
       ↓ Puppeteer headless
   recording.webm (VP9, screencast)
       ↓ ffmpeg
   video-only.mp4 (H.264, CRF 20)
       +
   audio/scene*.mp3 → audio-merged.mp3 (with 0.8s gaps)
       ↓ ffmpeg -shortest
   final.mp4
```

## Requirements

```bash
npm install puppeteer
# ffmpeg and ffprobe must be in PATH
```

## How It Works

1. **Launch Puppeteer** in `headless: 'new'` mode, viewport 1920×1080
2. **Load** `animation.html?render` — the `?render` flag triggers auto-play and exposes `window.totalDuration`
3. **Screencast** via CDP `page.screencast()` → WebM (VP9)
4. **Wait** for animation to finish (duration from manifest + 3s buffer)
5. **Convert** WebM → MP4 with ffmpeg (H.264, CRF 20, yuv420p, 30fps)
6. **Merge audio**: concatenate all scene MP3s with 0.8s silence gaps
7. **Final merge**: video + audio with `-shortest` flag

## Video Spec

| Param | Value |
|-------|-------|
| Resolution | 1920×1080 |
| Codec | H.264 (libx264) |
| CRF | 20 |
| Pixel format | yuv420p |
| Frame rate | 30fps |
| Audio | AAC 192kbps |
| Target size | ≤ 20MB |

## Puppeteer Launch Args

```javascript
{
  headless: 'new',
  args: [
    '--no-sandbox',
    '--disable-setuid-sandbox',
    '--disable-dev-shm-usage',
    '--disable-gpu',
    '--window-size=1920,1080'
  ]
}
```

## Known Pitfalls

| Issue | Solution |
|-------|----------|
| Chrome translation bar appears | `translate="no"` + notranslate meta |
| Mouse cursor in recording | headless mode eliminates this |
| Chrome UI visible | `headless: 'new'` — no address bar, no tabs |
| Shared memory crash | `--disable-dev-shm-usage` |
| Recording too long | Trim with `ffmpeg -t <duration>` |
| Audio/video out of sync | Use manifest timing, not hardcoded values |

## Customization

Edit `render.js` constants:
- `GAP` — silence duration between scenes (default 0.8s)
- `EXTRA` — buffer after animation ends (default 3s)
- `HTML_FILE` — animation filename (default `animation.html`)
