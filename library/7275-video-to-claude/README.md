# video-to-claude

Video understanding for Claude Code, via Gemini.

## Install

```bash
git clone https://github.com/rohunvora/video-to-claude ~/.claude/skills/video-to-claude
pip install google-genai
```

Set `GEMINI_API_KEY` in your environment. [Get one free](https://aistudio.google.com/apikey).

## Usage

```
/video https://youtube.com/watch?v=...
/video ./screen-recording.mp4
/video https://dribbble.com/shots/...
```

Or just paste a video URL with any instruction.

## How it works

1. **Video → Gemini** - The script uploads the video to Gemini's multimodal API
2. **Gemini → Spec** - Gemini analyzes frame-by-frame and outputs structured JSON
3. **Spec → Claude** - Claude reads the spec and builds

The key is the prompt. Generic "describe this video" prompts miss details. The prompt is tuned to extract implementable specs:

```
Extract EVERY detail:
- Container: dimensions, border-radius, background color (hex), box-shadow
- Typography: font-family, sizes, weights, colors per state
- Colors: exact hex codes for all states
- Animations: property, start→end values, duration (ms), easing (cubic-bezier)
- State transitions: what changes between default/hover/active
```

For micro-interactions, the prompt includes a "delight details" checklist that catches commonly-missed effects:

- Ring/border animations (SVG stroke-dasharray)
- Text effects (shimmer, blur-to-sharp, character-by-character)
- Press states and scale feedback
- Overshoot/spring easing on transitions
- Shadow morphing for depth changes

## Examples

[video-to-claude.vercel.app](https://video-to-claude.vercel.app)

## Modes

- `--micro` - Detailed extraction for micro-interactions (CSS values, easing curves, exact timing)
- `--bug` - Format output as reproduction steps
- `--build` - Implementation-focused analysis
- `--context "user's words"` - Shape analysis based on what user said

## Requirements

- Claude Code
- Gemini API key (free tier: ~100-250 requests/day)
- `pip install google-genai`
- `brew install ffmpeg` (for GIF support)
