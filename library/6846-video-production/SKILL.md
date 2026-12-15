---
name: video-production
description: >-
  Poguelandia adapter for the Cursor video-production skill (DaVinci Resolve,
  ffmpeg video editor, local image gen). Use for trailers, captured gameplay,
  and stills — not for live battle simulation.
---

# Video production (Poguelandia adapter)

Upstream: [hiteshK03/video-production-skill](https://github.com/hiteshK03/video-production-skill).

This is a **post** pipeline (edit, grade, render, generate stills). It is not a game-engine cinematic director. In-fight camera shake on the web client is `visual-bridge.js`.

## Servers (install separately)

| Server | Role | When Poguelandia needs it |
|--------|------|---------------------------|
| DaVinci Resolve MCP | Timelines, color, render | Trailer of Seekers / Heart |
| Video Editor MCP | ffmpeg overlays, TTS | Capture of web battle → MP4 |
| MCP Image Gen | Local stills, no API key | Extra concept art into `frontend/public/lore/` only (illustrations, never IDE screenshots) |

Env vars (Video Editor MCP, optional): `FFMPEG_PATH`, `FFPROBE_PATH`, `ELEVENLABS_API_KEY`, `OPENAI_API_KEY`. Image gen: local OpenVINO, HuggingFace cache.

## Rules

1. Always `get_resolve_status` before Resolve edits.
2. Do not feed ffmpeg output into `GameEngine::processAction`.
3. Generated stills go to `poguelandia-web/frontend/public/lore/`. No code/editor screenshots.
4. Live battle presentation stays on the WASM client until a Unity client exists.
