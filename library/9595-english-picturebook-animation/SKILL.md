---
name: english-picturebook-animation
description: >
  Generate vertical (720x1280) English picture-book story videos from a story
  storyboard JSON: AI illustrations (WorkRally MCP or any image generator),
  free neural TTS narration (edge-tts), Ken Burns motion, word-synced subtitles
  (ASS burn-in), and optional branded logo overlay. One command produces the
  final publish-ready MP4. 生成英文绘本故事短视频：分镜JSON → 插画 → 英文旁白 →
  Ken Burns 运镜 → 同步字幕 → logo 角标 → 成片。
license: MIT
metadata:
  author: Yingying Zhang
  contact-wechat: "15010148141"
  output: 720x1280 vertical MP4
  tts: edge-tts (free, no API key)
---

# English Picture Book Animation

Turn a picture-book storyboard into a finished vertical video:
**storyboard JSON → illustrations → narration → motion + subtitles + logo → final MP4**.

## When to use

- Making English story videos for kids (YouTube Shorts / 小红书 / 视频号)
- Batch-producing picture-book content from a reusable storyboard library

## Prerequisites

- Python 3.10+ with `pip install edge-tts pillow`
- `ffmpeg` / `ffprobe` on PATH (or set `FFMPEG` / `FFPROBE` env vars)
- Illustrations: any image generator. Recommended: WorkRally MCP
  (`canvas_generate_image`, model for children-book style, 9:16). Prompts come
  from `stories.json` `image_prompt` fields.

## Workflow

1. **Storyboard** — add a book entry to `stories.json` (see
   `examples/stories.example.json`). Each page: `image_prompt`, `narration`
   (2–4 short English sentences ≈ 8–15 s per page).
   - Keep a fixed **character anchor phrase** per character and repeat it in
     every `image_prompt` for cross-page consistency.
   - Always end prompts with `no text, no words, no watermark`.
2. **Illustrations** — generate one 9:16 image per page, save as
   `<book_id>/png/p01.png … p06.png`. After downloading, dedupe:
   `md5 <book_id>/png/*.png | sort | uniq -d` must output nothing.
3. **Narration** — `python scripts/make-voice.py --story <book_id>`
   (default voice `en-US-AriaNeural`, rate −10%).
4. **Assemble** — `python scripts/make-video.py --story <book_id>`
   Auto: per-page Ken Burns zoom (alternating in/out), page duration matched to
   narration, sentence-split subtitles burned via explicit ASS
   (PlayRes 720×1280), logo overlay if `logo_alpha.png` exists
   (create it from a black-background white logo via `scripts/make-logo.py`).
5. **Verify** — check `<book_id>/<book_id>-branded.mp4`: sample frames for
   logo/subtitle position, `ffmpeg volumedetect` for audio.

## Key files

| File | Purpose |
|---|---|
| `stories.json` | The single source of content (style anchor + books + pages) |
| `scripts/make_voice.py` → `make-voice.py` | edge-tts narration generator |
| `scripts/make-video.py` | One-command final assembly |
| `scripts/make-logo.py` | Black-bg logo → transparent PNG with dark outline |

## Tunables (top of make-video.py)

`FONT / FS / OUTL / MARGIN_V / MARGIN_LR` (subtitle style),
`LOGO_X / LOGO_Y / LOGO_W` (logo), `LEAD / TAIL / MIN_DUR` (page pacing).

## Contact

WeChat: **15010148141**
