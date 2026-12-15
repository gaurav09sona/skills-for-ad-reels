# Rendering, Audio Assembly, and Release Identity

Read this for any multi-scene production, revision of an existing video, or final delivery. The main risk is not merely a failed render: it is reviewing one artifact and accidentally delivering another, or combining current sources with stale cached segments, subtitles, or audio.

## 1. Use a two-stage master pipeline

Keep these outputs distinct:

1. **animation master:** final-resolution picture from the animation engine, without relying on it as the only audio source;
2. **delivery master:** animation picture plus authoritative narration, subtitles, padding, color adjustment, and final encoding.

Use the delivery master for all final visual and technical review. An animation-only review cannot certify subtitle overlap, final typography, audio continuity, or post-processing scale.

Do not use whole-frame scaling as the default finishing step. Design the authored scene inside its final content region. Post-processing may add a planned subtitle band or encode the video, but should not rescue a crowded internal layout.

## 2. Make scene audio authoritative

Long animation renders may fail to preserve every later scene sound even when the output contains an audio stream. Therefore:

- retain one narration file per scene;
- record each scene's actual duration and start time in a timeline manifest;
- assemble the master narration explicitly with FFmpeg or another deterministic audio tool;
- mix the final audio into the delivery master independently of the animation engine's embedded track;
- verify the final video for long silence, not merely the presence of an AAC stream.

A timeline manifest may use this form:

```json
{
  "entries": [
    {"path": "audio/01.wav", "start": 0.0},
    {"path": "audio/02.wav", "start": 43.3}
  ]
}
```

Use `scripts/assemble_audio.py` to build a WAV master from such a manifest. Align subtitles to the same scene starts. A change to scene gaps, narration duration, or transition duration requires rebuilding both audio and subtitles.

For scenes with clause-sensitive actions, retain the beat manifest, generated cue map, and synchronization report as authoritative sources alongside the scene timeline. A voice or punctuation change can invalidate within-scene action timing without creating an obvious total-duration mismatch.

## 3. Invalidate stale render evidence

After changing geometry, z-order, text, animation timing, camera framing, or composition logic:

- disable the renderer cache for the verification render, or render into a fresh media directory;
- do not infer freshness from the command succeeding;
- inspect the final output modification time and hash;
- extract new frames from that exact output.

Cached partial scenes can make a broken layout appear fixed or a fixed layout appear unchanged. The same principle applies to copied subtitles, audio masters, contact sheets, and QA reports.

## 4. Track artifact lineage

The project log should identify:

- authoritative source files;
- animation master path;
- final audio master or timeline manifest;
- beat manifest, cue map, and synchronization report when clause-level synchronization is used;
- subtitle source;
- finishing script or command;
- delivery master path;
- modification time and SHA-256 of the reviewed delivery master.

Run `scripts/verify_release.py` with the delivery master and all relevant source paths. It fails when a source is newer than the purported final output and writes a hash-bearing release report.

Never reuse a prior QA verdict after the exact output bytes change. Rerun, at minimum:

- representative original-resolution frame review;
- before/at/after cue review for important synchronized beats;
- subtitle and typography review;
- full decode and stream inspection;
- silence scan;
- output hash capture.

## 5. Diagnose screenshot feedback systematically

When a user points to a bad frame:

1. locate the approximate timestamp and extract neighboring frames from the exact delivered file;
2. classify the defect as geometry, connector routing, z-order, animation midpoint, subtitle composition, stale cache, or wrong artifact identity;
3. identify the specific source objects involved;
4. fix the source-level cause rather than masking the screenshot;
5. rerender with cache disabled;
6. rebuild the delivery master;
7. reopen the same timestamp and neighboring frames at original resolution;
8. invalidate and rerun final QA.

For z-order defects, remember that setting a layer on a group may not establish the intended layer for every child. Assign and inspect backgrounds, tracks, fills, labels, connectors, and titles explicitly.

## 6. Release gate

Do not call a video final until all are true:

- the animation master reflects current sources without stale cached segments;
- the final audio is complete and aligned to the same scene timeline as subtitles;
- the delivery master is newer than all authoritative source and finishing files;
- the exact delivery master passed technical validation and original-resolution visual review;
- the QA report contains the final hash;
- the file linked to the user is the same file named in the QA report.
