# Director timeline schema

`director_timeline.json` is the only creative scheduling interface. The LLM director writes it directly after reading `material_catalog.json`, `music_profile.json`, and the user brief. Local code does not choose clips or cut points.

## Top level

```json
{
  "kind": "mbvc.director_timeline",
  "schema_version": 1,
  "music_hash": "<music_profile.audio_hash>",
  "output": { "name": "漫威英雄" },
  "render": {
    "aspect_ratio": "16:9",
    "resolution": [1920, 1080],
    "fps": 30,
    "presentation_mode": "fullscreen",
    "speed_min": 0.85,
    "speed_max": 1.2
  },
  "variants": []
}
```

`output.name` must be an intuitive Chinese deliverable name. The compiler writes `<name>_<variant_index:03d>.mp4` under the CLI `--output-dir`; JSON cannot redirect output elsewhere.

For portrait centered widescreen, `render` also carries:

```json
{
  "aspect_ratio": "9:16",
  "resolution": [1080, 1920],
  "presentation_mode": "centered_widescreen",
  "background_style": "black",
  "content_aspect_ratio": "16:9",
  "background_blur_strength": 24
}
```

`background_style` is `black`, `blur`, or `solid`. Solid additionally requires `background_color` such as `#202020`.

## Variants and shots

```json
{
  "variant_index": 1,
  "name": "漫威英雄",
  "duration": 18.75,
  "shots": [
    {
      "clip_id": 12,
      "timeline_start": 0.0,
      "timeline_end": 1.5,
      "source": { "mode": "whole_clip" },
      "director_note": "开场人物亮相，第一记重拍切出"
    },
    {
      "clip_id": 27,
      "timeline_start": 1.5,
      "timeline_end": 2.25,
      "source": { "mode": "range", "start": 0.4, "end": 1.15 },
      "director_note": "副歌动作命中"
    }
  ]
}
```

Rules:

- The director chooses every `clip_id`, shot order, timeline boundary, source mode, source range, and variant duration.
- Shots are contiguous: first start is `0`; each start equals the previous end; the final end equals `variant.duration`.
- `variant.duration` cannot exceed `music_profile.duration`.
- `whole_clip` uses the complete indexed source. It accepts no start/end fields. A task that forbids source cutting compiles with `--whole-clip-only`, making this a hard constraint.
- `range` requires `0 <= start < end <= indexed clip duration`.
- Playback speed is derived as `(source_end - source_start) / (timeline_end - timeline_start)` and must be within `render.speed_min..speed_max`.
- The model writes `clip_id`, never a source path, crop, probed duration, or FFmpeg filter. The compiler injects trusted media fields from SQLite.
- A `clip_id` may appear once per variant by default. JSON cannot grant repeat permission. Explicit user consent requires `--allow-repeat-clips` on both compile and render.
- Batch and multi-theme work use multiple variants. A variant may override `name`, so one director file can produce independently directed themes.
- `director_note` records creative intent and is not interpreted by local code.
