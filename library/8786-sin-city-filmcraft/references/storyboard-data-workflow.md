# Storyboard database workflow

## Purpose

Use a shot database as evidence and as a production control surface. Keep two databases separate:

1. **Reference evidence database**: measured or observed facts from supplied films, plus clearly labeled assisted/inferred fields.
2. **Original production database**: the canonical scene/shot plan for the new film, including storyboard, video, continuity, review, and accepted-asset status.

Never promote a reference row into an original production row by changing names. Transfer aggregate grammar and decision rules, not characters, dialogue, plot events, production design, or shot order.

## Supported reference database

The current analyzed-film schema is `shot-detail.csv`/`shot-detail.json`. Its core fields are:

| Group | Fields | Authority |
|---|---|---|
| Index | `shot_id`, `scene_id`, `scene_title`, `start_tc`, `end_tc`, `duration_seconds` | measured/indexed |
| Image | `representative_frame`, `mean_luma`, `black_ratio`, `white_ratio`, `chroma_ratio`, `accent_color` | extracted/measured, with accent label assisted |
| Story context | `scene_description`, `scene_characters`, `narrative_job` | authored scene alignment; verify against the supplied cut |
| Dialogue | `dialogue_ocr_zh`, `dialogue_ocr_en`, `dialogue_display`, `ocr_confidence`, `dialogue_function` | machine-assisted or authored; never a screenplay transcript without review |
| Camera | `shot_scale`, `camera_angle`, `camera_movement`, `camera_movement_confidence`, `camera_package` | assisted/inferred reproduction guidance unless source metadata proves otherwise |
| Direction | `performance`, `lighting`, `sound`, `environment`, `edit_continuity` | inferred reproduction guidance and scene analysis |
| Motion metrics | `dx_ratio`, `dy_ratio`, `scale`, `rotation_deg`, `inlier_ratio` | measured only when decoded from multiple frames; inspect `evidence_note` |
| Boundary | `evidence_note` | mandatory authority statement |

Do not call focal length, aperture, ISO, shutter angle, support, lighting fixture, blocking, performance direction, or sound design “original camera metadata” when the database identifies them as reproduction suggestions.

## Evidence labels

Apply one label to every imported fact or generated instruction:

- `MEASURED`: timecode, duration, fps, pixel statistic, multi-frame motion metric.
- `EXTRACTED`: representative frame or audio segment taken from supplied media.
- `ASSISTED`: cut detection, OCR, face/object/color classification, or another machine estimate.
- `OBSERVED`: a human-verifiable claim visible/audible in the supplied media.
- `INFERRED`: a plausible production method, narrative function, character mapping, or reproduction parameter.
- `ORIGINAL DESIGN`: a choice authored for the new project.
- `ACCEPTED ACTUAL`: an observed property of the selected filmed/generated asset after review.

If an upstream `evidence_note` narrows authority, preserve that boundary. Confidence does not turn an inference into a measurement.

## Align a real reference database

Run:

```powershell
python scripts/storyboard_pipeline.py audit-reference <shot-detail.csv> --output <reference-audit.md>
```

Optionally add `--scene <scene-id>` and `--limit <n>`. The audit validates the schema and writes both Markdown and JSON. Use it to extract:

- shot-duration distribution and punctuation holds;
- black/white/chroma magnitude;
- selective-color frequency, never exact franchise color assignments;
- OCR coverage and confidence limits;
- representative-frame links for human review;
- the evidence boundary carried by the source rows.

Before transferring a rule, inspect contiguous shots from at least three functions: dialogue/power negotiation, reveal/transition, and action/consequence. A frequency alone cannot explain dramatic purpose.

## Convert evidence into an original grammar

Write a short transfer ledger:

| Reference finding | Evidence | Dramatic function | Original transformation | New-film rule | Forbidden imitation |
|---|---|---|---|---|---|

Transform across at least three expressive axes. Examples:

- Convert “sparse red evidence” into a different semantic accent and story meaning.
- Convert “long confession close-up” into a surveillance hold controlled by a different narrator.
- Convert “white rain over black architecture” into dust, steam, insects, scan lines, or another world-specific moving texture.
- Preserve the `hold → burst → consequence` rhythm while changing the action, geography, participants, and exact durations.

Do not use nearest-neighbor retrieval to recreate an identifiable reference shot. Reference frames are analysis evidence, not identity, location, wardrobe, or composition references for generation.

## Original production database

Use [production-shot-template.csv](../assets/production-shot-template.csv) as the canonical row schema. One row equals one planned shot. Required production groups:

- **Identity**: project, scene, shot, version/status, authority references.
- **Dramatic state**: narrative job, start state, trigger, visible action, reaction, observable end state.
- **Timing**: target duration and edit in/out.
- **Camera**: scale, angle, lens, capture, support/move, stop point.
- **Mise-en-scene**: staging, source light, tonal masses, semantic accent, environment.
- **Performance/language**: characters, actor action, subtext/tactic, dialogue or narration.
- **Sound**: spatial bed, signature action/object, score, designed absence.
- **Continuity**: identity/location references, entering/exiting state, prohibitions.
- **Production**: safety/VFX needs, storyboard path/status, video path/status, review notes, accepted actual.

The planned row remains `ORIGINAL DESIGN`. After an image or clip is generated/filmed, inspect it and write what actually exists into `accepted_actual`; do not silently pretend the asset obeyed the prompt.

## Database gates

Reject a production batch when:

- a shot lacks an observable start or end state;
- a camera move lacks a stop point;
- continuity input contradicts the previous accepted shot;
- the dialogue field contains unverified OCR from a reference film;
- authority references include reference-film frames rather than original character/location references;
- a technical parameter is presented as fact without a source;
- one shot contains multiple future beats or incompatible camera moves;
- storyboard/video status is advanced without a review note and accepted actual.
