# Plan schema

Save the production plan as UTF-8 JSON. Images and audio live in `public/`; all visible text is rendered by Remotion.

```json
{
  "topic": "为什么天空是蓝色的",
  "title": "天空为什么是蓝色？",
  "language": "zh-CN",
  "fps": 30,
  "width": 1080,
  "height": 1440,
  "targetDurationSeconds": 75,
  "style": {
    "id": "warm-editorial",
    "headingFont": "Noto Serif SC, Source Han Serif SC, SimSun, serif",
    "bodyFont": "Noto Sans SC, Microsoft YaHei, sans-serif"
  },
  "motion": {
    "id": "editorial-drift",
    "intensity": "medium"
  },
  "voice": {
    "provider": "fish-audio",
    "voiceId": "auto",
    "voiceName": "auto",
    "modelId": "s2.1-pro-free",
    "mode": "continuous",
    "fullAudio": "audio/narration.mp3"
  },
  "scenes": [
    {
      "id": "scene-01",
      "headline": "阳光不只是白色",
      "narration": "我们看到的白色阳光，其实由许多不同颜色的光组成。",
      "caption": "白色阳光，由许多颜色组成",
      "image": "images/scene-01.png",
      "imagePrompt": "text-free hand-drawn editorial illustration ...",
      "accent": "#D77B55",
      "audio": "",
      "audioDurationSeconds": 5.2,
      "durationInFrames": 174
    }
  ]
}
```

## Required fields

- Root: `topic`, `title`, `fps`, `width`, `height`, `scenes`.
- Scene: `id`, `headline`, `narration`.
- `style.id` defaults to `warm-editorial`; `voice.provider` can be `fish-audio` or `elevenlabs`.
- `motion.id` is optional. If omitted, Remotion maps the selected visual style to its default motion preset.
- `image`, `audio`, and timings receive safe defaults from `create_project.py`.

## Voice provider contract

Use `fish-audio` when the user has configured `FISH_API_KEY` or wants a Chinese-first cloud TTS option. Use `elevenlabs` only when the account has a usable Chinese/Mandarin voice. Do not cast Chinese narration with an English role voice unless the user explicitly asks for cross-language casting.

If a generated plan still contains the default ElevenLabs block, running `fish_audio_project.py` is allowed; the script updates `voice.provider`, `voice.voiceId`, `voice.voiceName`, and `voice.modelId` after successful generation.

Fish Audio fields:

| Field | Meaning |
|---|---|
| `voice.provider` | `fish-audio` |
| `voice.modelId` | Fish model, normally `s2.1-pro-free` for testing |
| `voice.mode` | `continuous` by default; `segmented` only when explicitly needed |
| `voice.fullAudio` | unified final narration file, normally `audio/narration.mp3` |
| `voice.voiceId` | optional Fish `reference_id`; use `auto` or omit for default |
| `voice.voiceName` | friendly label for the selected reference voice |

## Editorial constraints

- Use 6–12 scenes; 7–9 is the normal 60–90 second range.
- IDs must be unique and filesystem-safe.
- Headlines should normally be 4–22 Chinese characters and no more than two short lines.
- Narration should be conversational, concrete, and contain one spoken idea per scene.
- `caption` is a concise on-screen paraphrase, not a second headline. If omitted, the project script derives caption chunks from narration.
- Use the arc: hook → context → mechanism → examples or consequences → memorable takeaway.
- Verify time-sensitive or high-stakes claims. Never invent statistics or present financial, medical, or legal generalities as guarantees.

## Image prompt contract

Each `imagePrompt` must specify:

- no text, letters, numbers, signatures, logos, or watermark;
- 1080×1440 portrait composition with clear headline and caption safe areas;
- the selected style, palette, paper texture, line quality, and composition language;
- the same protagonist and visual identity across all scenes;
- one focal metaphor, simple background, and strong silhouette.

Do not use generic SVG primitives as the focal illustration. Generate every scene image and save it at the exact `image` path.

## Timing and subtitle contract

- Before TTS, use provisional durations of 5–9 seconds.
- Prefer continuous TTS for finished videos. `fish_audio_project.py` synthesizes the full script once, writes `public/audio/narration.mp3`, stores it as `voice.fullAudio`, and distributes scene durations across that single audio timeline.
- Segmented TTS is allowed only for debugging, provider limits, or explicit user request. In that mode, each scene has its own `audio/<scene-id>.mp3`.
- After TTS, scripts measure generated audio with `ffprobe` and write `audioDurationSeconds` and `durationInFrames`.
- Captions are mandatory by default. They use the Remotion `Caption` JSON type and scene-relative milliseconds, and every scene must have visible synchronized subtitles unless the user explicitly disables them.

## Motion contract

Use deterministic Remotion frame math only. Do not use CSS animations, random runtime values, or browser-only timing APIs. Every scene should visibly animate at least four layers: heading, focal illustration, subtitle/caption, and an accent or texture layer.

Supported `motion.id` values:

| Motion ID | Best paired with | Effect language |
|---|---|---|
| `calm-explainer` | any style | soft fade, small lift, gentle camera drift |
| `editorial-drift` | `warm-editorial` | slow paper drift, relaxed title/caption entrance |
| `grid-scan` | `modern-grid` | side rail slide, subtle grid scan |
| `notebook-flip` | `notebook` | page-like lift, taped note feeling |
| `poster-snap` | `ink-poster` | fast title snap, stamp accent, stronger image punch |
| `watercolor-float` | `watercolor-storybook` | soft float, slow image breathing |
| `scroll-reveal` | `calligraphy-scroll` | vertical reveal, ink-wipe accent |
| `newspaper-press` | `retro-newspaper` | press-like title drop, sidebar caption entrance |
| `chalk-write` | `chalk-classroom` | chalk dust texture, handwritten board feeling |
| `blueprint-scan` | `technical-blueprint` | scan line, grid drift, technical reveal |
| `sticker-pop` | `playful-sticker` | elastic pop, stamp accent, playful drift |

Use `motion.intensity` as a direction for future customization. The bundled template accepts `low`, `medium`, and `high`; default to `medium`.
