# Episode Plan Schema

`episode_plan.json` is the neutral, rebuildable representation of the episode. Use seconds for all times.

## Minimal Example

```json
{
  "episode": {
    "title": "Episode title",
    "slug": "episode-v1",
    "show": "LingoPunk",
    "target_duration_minutes": "70-80"
  },
  "master": {
    "integrated_lufs": -16,
    "true_peak_db": -1.5,
    "lra": 11,
    "sample_rate": 48000,
    "mp3_bitrate": "192k",
    "ducking": {
      "threshold": 0.018,
      "ratio": 10,
      "attack_ms": 18,
      "release_ms": 400
    }
  },
  "timeline": [
    {
      "id": "cold_open_quote_01",
      "kind": "dialogue",
      "track": "dialogue",
      "source": "work/denoise/recording_01.wav",
      "source_in": 1258.42,
      "source_out": 1272.86,
      "timeline_start": 0.8,
      "fade_in": 0.02,
      "fade_out": 0.06,
      "gain_db": 0,
      "role": "cold_open"
    },
    {
      "id": "cold_open_music",
      "kind": "music",
      "track": "music",
      "source": "work/music/theme_intro.wav",
      "source_in": 0,
      "source_out": 62,
      "timeline_start": 0,
      "fade_in": 0.5,
      "fade_out": 4,
      "gain_db": -11,
      "role": "cold_open_theme"
    }
  ],
  "chapters": [
    {
      "title": "Cold open",
      "start_time": 0.8,
      "clip_id": "cold_open_quote_01"
    }
  ],
  "excluded_ranges": [
    {
      "source": "recording_01.wav",
      "source_in": 1800,
      "source_out": 1860,
      "reason": "Guest requested removal"
    }
  ],
  "music_provenance": [
    {
      "source": "work/music/theme_intro.wav",
      "provider": "music generation API",
      "model": "model-id",
      "prompt_file": "work/music/theme_intro.prompt.txt",
      "seed": 12345,
      "generated_at": "2026-01-01T00:00:00Z",
      "instrumental": true,
      "selection_reason": "Leaves space for dialogue and supports the episode theme."
    }
  ]
}
```

## Required Fields

Top level:

- `episode`: metadata
- `timeline`: ordered or unordered list of clips

Every timeline item:

- `id`: unique stable identifier
- `kind`: `dialogue` or `music`
- `source`: source path, absolute or relative to the plan
- `source_in`: source start in seconds
- `source_out`: source end in seconds
- `timeline_start`: placement in the final episode

## Optional Timeline Fields

- `track`: logical track; default is the item kind
- `fade_in`, `fade_out`: seconds
- `gain_db`: clip gain
- `role`: editorial purpose
- `speaker`: normalized speaker label
- `reason`: why the clip is kept
- `confidence`: editorial confidence
- `allow_overlap`: allow intentional overlap with another dialogue clip
- `overlap_group`: group intentional overlapping dialogue

## Duration Targets

Use one of:

```json
{"target_duration_seconds": 3600}
```

```json
{
  "target_duration_min_seconds": 4200,
  "target_duration_max_seconds": 4800
}
```

```json
{"target_duration_minutes": "70-80"}
```

The validator also recognizes `episode.editorial_processing.target_duration_minutes`.

## Source Paths

Portable plans should use paths relative to the plan file or project root. Absolute paths are acceptable for local renders but make migration harder.

The plan must reference immutable original or derived source files. Do not reference temporary files that will be deleted before the version is archived.

## Exclusions

Store exclusions in `excluded_ranges` or pass a selection JSON containing an `excluded` list to the validator. Match exclusions against the original recording identity even if the timeline uses a derived denoised file.

## Rendering Model

The bundled renderer:

1. trims every source clip
2. resets timestamps
3. applies gain and short fades
4. places clips using timeline delay
5. mixes dialogue and music buses
6. applies light dialogue filtering, compression, and limiting
7. sidechain-ducks music against dialogue
8. performs two-pass loudness normalization
9. exports WAV, MP3, and a render report
