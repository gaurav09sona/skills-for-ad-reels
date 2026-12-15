# Manim Reels Skill

Production-level short-form vertical video generation with Manim + Qwen TTS voice cloning.

## Quick Start

```bash
# 1. User provides context
"Create a 30-second reel about why most AI agents fail in production for indie hackers"

# 2. Skill generates:
#    - Script with timing
#    - Voice persona selection
#    - Manim scenes using templates
#    - Qwen TTS voice calls
#    - Final voiced reel (1080x1920)

# 3. Output: final_reel.mp4 ready for Instagram/TikTok/YouTube Shorts
```

## Files

- `SKILL.md` — Main skill documentation and workflow
- `templates/scene_templates.py` — Production-ready vertical scene classes
- `references/voice_personas.md` — Proven Qwen TTS personas for different reel types
- `examples/why_ai_agents_fail.py` — Complete working example reel

## Supported Reel Types

- Tech/AI explainers
- Motivational content
- Product demos
- Hot takes / contrarian takes
- Educational hooks
- Storytelling
- B2B thought leadership

## Production Standards

- 1080 × 1920 (9:16 vertical)
- 30–60 FPS
- 15–60 seconds duration
- Burned-in subtitles
- Consistent voice persona
- High contrast for mobile

## Integration

This skill uses:
- `manim-video` patterns (adapted for vertical)
- `qwen-tts-voice-clone` for all voice generation

## Status

Ready for production use. First version created June 2026.