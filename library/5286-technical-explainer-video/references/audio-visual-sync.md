# Clause-Level Audio and Visual Synchronization

Read this reference when a scene contains multiple visible operations tied to narration, when changing voice/backend/speed/punctuation, or when a user reports that audio and picture do not align. Scene-level timing remains sufficient for a simple scene with one stable visual state and no clause-sensitive action.

## Use one semantic timing source

Do not independently estimate animation cues, subtitles, and audio placement. Define named narration beats such as `push_a`, `route_expert`, `cancel_term`, or `show_tradeoff`, then derive all timing artifacts from the generated or recorded beat audio:

- scene WAV files and scene timeline;
- speech start and end for each beat;
- animation cue times;
- subtitle cue times;
- scene durations.

The beat identifier, not a percentage such as `0.47 * scene_duration`, is the durable connection between narration and animation. Percentages are acceptable only for decorative holds or scenes whose internal cadence does not need to match spoken clauses.

## Manifest

Use a project manifest with stable scene and beat IDs. The bundled `scripts/build_synced_narration.py` accepts this shape:

```json
{
  "model": "mlx-community/Kokoro-82M-bf16",
  "voice": "zf_xiaoxiao",
  "language": "z",
  "speed": 1.0,
  "beat_gap_ms": 80,
  "scene_preroll_ms": 850,
  "scene_gap": 0.45,
  "scenes": [
    {
      "id": "01",
      "beats": [
        {"id": "setup", "text": "先建立问题。", "review": false},
        {"id": "first_action", "text": "现在执行第一步。", "review": true}
      ]
    }
  ]
}
```

Mark visually consequential beats with `review: true`. Keep each beat long enough to sound natural but narrow enough to correspond to one coherent visual action or stable explanatory state. Excessive fragmentation makes speech choppy and creates unnecessary timing complexity.

## Trim model padding before using durations

Short TTS generations often include substantial leading and trailing silence. Concatenating many raw beat files can add tens of seconds and make cues fire before audible speech. Detect and trim only the outer silence of every beat while preserving:

- a small lead, normally 50–100 ms;
- a small tail, normally 80–150 ms;
- intentional silence inside the sentence;
- a configurable beat gap, normally 60–140 ms.

Record the threshold, trim window, retained lead/tail, and measured speech bounds in the synchronization report. Do not use raw file duration as speech duration until this padding is handled.

## Establish the scene before speech

When a chapter begins with a title, axes, containers, or architecture frame, add a short scene preroll so the viewer can orient before narration starts. Roughly 0.6–1.0 seconds is a useful starting range. The preroll must be part of the authoritative scene WAV and subtitle timeline, not an animation-only delay.

Chapter transitions should likewise exist in the audio timeline. A scene gap, animation fade, and next-scene preroll must not be maintained as unrelated timing systems.

## Cue contract

For a beat that names a visible action:

- keep the prior visual state intact before the spoken clause;
- begin the animation at speech onset or slightly before it, usually by 50–150 ms;
- make the semantic change legible while the clause is being spoken;
- avoid completing the whole action before the viewer hears the operative word;
- avoid waiting until after the clause ends unless the narration explicitly creates anticipation.

Use speech start for actions and speech end for holds, replacements, or conclusions when appropriate. Not every beat needs motion: a beat can intentionally hold an already established state.

## Animation integration

Load generated cues by stable IDs:

```python
from sync_cues import CUES

self.wait_until(scene_started, CUES["04"]["remove_first"])
self.play(remove_animation, run_time=0.8)
```

Keep generated timing files separate from hand-authored scene geometry. Regenerating narration may update cue values and durations, but should not rewrite animation source code. Non-Python animation systems can consume the generated JSON cue and duration files.

## Subtitle timing

Use actual speech start and end, not character-count weighting, for beat subtitles. Merge adjacent beats only when the combined subtitle remains readable and the merge does not hide which spoken clause drives an animation. Do not let subtitles begin during scene preroll or remain through a chapter transition unless speech is actually present.

## Three-frame synchronization review

For each `review: true` beat, inspect at least:

1. `cue - 0.25 s`: prior state is still visible;
2. `cue`: the intended transition is beginning;
3. `cue + 0.50 s`: the new state is visibly underway or established.

Adjust offsets for unusually slow or fast motion, but keep a before/at/after review. Also watch the exact delivery master at normal speed; frame review cannot reveal unnatural prosody, a word-specific mismatch inside a long sentence, or an abrupt audio edit.

```bash
python scripts/make_sync_review.py outputs/final.mp4 \
  --sync-report audio/sync-report.json \
  --output qa/sync-review.png \
  --frames-dir qa/sync-frames
```

## Invalidation rules

Regenerate beat audio and all derived timing after changing any of:

- voice or speaker;
- model or backend;
- speed;
- punctuation or wording;
- beat boundaries;
- silence trimming parameters;
- beat gap, scene preroll, or scene gap.

After regeneration, rerender the animation with cache disabled, rebuild the delivery master, rerun subtitle review, make a new synchronization review sheet, and capture a new release hash. Do not reuse a prior synchronization verdict merely because the narration text is unchanged.

The bundled builder fingerprints every beat from its text, model, voice, language, and speed. Existing beat WAVs are reused only when their metadata fingerprint matches. Prefer `--overwrite` after any intentional narration change; use `--trust-existing` only for a deliberate migration after verifying the cached audio's provenance.

## Human recordings and forced alignment

For supplied long-form human recordings, do not cut audio into independent TTS beats. Use transcript alignment or manually verified markers to produce the same cue structure. Preserve the original recording, record alignment confidence, and manually review technical terms, equations, and code where automatic alignment is less reliable.
