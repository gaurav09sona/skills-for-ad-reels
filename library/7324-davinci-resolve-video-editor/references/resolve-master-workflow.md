# Resolve Master Workflow

Use this reference before final delivery, live project updates, fragile camera conforms, or workflows that mix Resolve timelines with external AI assets.

## Principle

Resolve is the editor and source of truth. External tools may analyze, generate, transcode, or prepare media assets, but the final timeline, markers, tracks, captions, and render should live in the Resolve project.

## Recommended Timeline Layout

- `V1`: edited picture clips or Resolve-ready intermediate segments.
- `V2+`: graphic captions, logos, replacement-slot cards, overlays, adjustment layers, or generated inserts.
- `A1`: final approved mix used for the render, or the primary dialogue/voice track if mixing in Resolve.
- `A2`: editable voice-over/source dialogue.
- `A3`: editable music bed.
- `A4+`: natural sound, effects, ambience, or reference audio.

Name tracks clearly. If using a baked final mix for reliable render parity, keep separate source voice/music tracks imported and muted so the project remains editable.

## Prepared Intermediates

Use prepared intermediates when:

- original camera media has timecode offsets, variable start times, HEVC/10-bit/API trim problems, or black frames after `AppendToTimeline`;
- the edit requires exact short segments from long clips;
- the source footage is high-bitrate or rotated and Resolve scripting behaves inconsistently;
- the platform deliverable needs a fixed frame rate, aspect ratio, and duration.

Create intermediates only after a shot audit and beat sheet. Do not use them as an excuse to flatten the whole edit into one final MP4. Each beat should remain a replaceable timeline item.

Recommended settings for vertical social masters:

- 1080x1920, square pixels, 24 or project-native fps;
- H.264 MP4 for video intermediates unless alpha is needed;
- QuickTime Animation/QTRLE or another alpha-capable format for overlays;
- 48 kHz PCM WAV for dialogue/music/mix stems.

Use `scripts/prepare_resolve_media_plan.py` to create segment files and a manifest.

Use each segment's `speed` multiplier for deterministic speed-ups. `duration` is the output timeline duration; the preparer reads `duration * speed` from the source unless `source_duration` is set explicitly.

## Manifest Plan Shape

Use a JSON plan with `project`, `timeline`, `width`, `height`, `fps`, and optional `segments`, `overlays`, and `audio` arrays.

Example:

```json
{
  "project": "Restaurant Reel",
  "timeline": "Restaurant Reel 40s Master",
  "width": 1080,
  "height": 1920,
  "fps": 24,
  "segments": [
    {
      "name": "01_hook_table",
      "input": "C:/media/table.mp4",
      "start": 4.0,
      "duration": 3.0,
      "track": 1,
      "role": "Hook: human/table context"
    }
  ],
  "overlays": [
    {
      "name": "01_hook_caption",
      "input": "C:/graphics/hook.png",
      "start": 0.0,
      "duration": 3.0,
      "track": 2,
      "label": "Graphic caption"
    }
  ],
  "audio": [
    {
      "name": "final_mix",
      "input": "C:/audio/final_mix.wav",
      "start": 0.0,
      "duration": 40.0,
      "track": 1,
      "enabled": true,
      "label": "FINAL mix"
    }
  ]
}
```

## Resolve AI In Final Projects

Use AI APIs when they improve the actual edit:

- `AnalyzeForIntellisearch` for searchable media before or after import.
- `SmartReframe` for platform reframing.
- `Stabilize` for clips that visibly benefit.
- `SetVoiceIsolationState` for real dialogue/source voice tracks.
- `CreateSubtitlesFromAudio` for a first subtitle pass.

Treat `CreateSubtitlesFromAudio` carefully. If graphic captions are already on the timeline, Resolve auto subtitles can create double text in renders even when the track appears disabled. For final masters, either style and use the auto subtitle track intentionally or remove the auto subtitle track before final render.

## AI Placeholder Slots

When a final concept depends on generated city, product, travel, or dream inserts:

- mark each slot with timeline markers and a visible placeholder;
- give each placeholder a duration, city/topic, prompt note, and replacement status;
- report the deliverable as a draft/final candidate with intentional placeholders, not a finished final;
- replace placeholders with generated media in Resolve as soon as assets exist.

## Render And QC

Render from Resolve, then inspect the rendered file:

- `ffprobe` duration, resolution, frame rate, codecs, audio sample rate;
- `blackdetect` for black frames;
- `ebur128` or Resolve meters for loudness and peak;
- contact sheet or sampled frames for captions, crops, transition frames, placeholders, and outro;
- creative pass against the beat sheet.

If a QC failure is visual or editorial, revise the Resolve timeline rather than only fixing the exported file.

Run `scripts/qc_render.py` to collect ffprobe metadata, EBU R128 loudness, true peak, black intervals, and representative frames into a JSON report.

For music or graphic replacements, prefer `scripts/generate_resolve_revision_lua.py` over rebuilding the entire project. It duplicates the named source timeline, clears only requested tracks, places replacements, saves, and optionally renders with an installed preset.
