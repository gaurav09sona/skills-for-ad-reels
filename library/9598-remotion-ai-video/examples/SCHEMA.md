# Script JSON Schema

Each video is described by one JSON file. Pass it to `python scripts/make_video.py --script ...`.

## Top-level fields

| Field | Type | Default | Notes |
|---|---|---|---|
| `name` | string | required | Lowercase, dash-separated. Becomes the composition name suffix (e.g. `my-topic` → `MyTopicHorizontal`). |
| `title` | string | optional | Human-readable title. |
| `voice` | string | `zh-CN-XiaoyiNeural` | Any `edge-tts` voice id. |
| `rate` | string | `+8%` | `edge-tts` rate adjustment. |
| `pitch` | string | `+8Hz` | `edge-tts` pitch adjustment. |
| `speed` | number | `1.32` | Multiplier applied to per-beat audio (and to per-beat duration). 1.32–1.48 are good ranges. |
| `beats` | array | required | One entry per narration clip. |

## Beat fields

| Field | Type | Notes |
|---|---|---|
| `id` | integer | 1-based. Determines audio filename `beat-{id:02d}.mp3` and beat order. |
| `chapter` | integer | Used by the visual layer to switch between major scene structures. |
| `stage` | integer | Within a chapter, picks the reveal stage (which `Reveal` shows). |
| `narration` | string | The full TTS text. Keep it short (1–2 sentences). |
| `caption` | string | The on-screen caption. Must be shorter and more punchy than narration. |

## Example

```json
{
  "name": "demo-3-beats",
  "title": "极简 3 段演示",
  "voice": "zh-CN-XiaoyiNeural",
  "speed": 1.3,
  "beats": [
    { "id": 1, "chapter": 0, "stage": 0, "narration": "这是第一句开场白。", "caption": "开场白" },
    { "id": 2, "chapter": 1, "stage": 0, "narration": "这是第二句核心内容。", "caption": "核心内容" },
    { "id": 3, "chapter": 2, "stage": 0, "narration": "这是最后一句收尾。", "caption": "收尾" }
  ]
}
```

See `demo-3-beats.json` and `demo-8-beats.json` in this directory for ready-to-run examples.

## What happens when you run it

`make_video.py --script demo-3-beats.json`:

1. Writes `public/audio-demo-3-beats/beat-{01..03}.mp3` (TTS).
2. Writes `src/data/demo-3-beatsDurations.json` (probed durations).
3. Writes `src/data/demo-3-beatsBeats.ts` (Remotion beat registry).
4. Writes `src/compositions/Demo-3-beats.tsx` (auto-generated visual wrapper that reuses the CodexNovel atoms).
5. Patches `Root.tsx` to register the new composition.
6. Runs `remotion render` → `out/demo-3-beats.mp4`.
7. Runs `ffprobe + blackdetect + volumedetect` + generates an 8s contact sheet.

The auto-generated wrapper shows: a left-aligned caption, three chapter dots, and the presenter on the right. For higher quality, edit the generated `{Name}.tsx` to add bespoke chapter visuals (see `CodexNovel.tsx` and `SkillGuide.tsx` in the project-template for the rich visual style).