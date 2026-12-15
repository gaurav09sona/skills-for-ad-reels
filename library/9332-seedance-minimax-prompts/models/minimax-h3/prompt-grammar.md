# MiniMax H3 Prompt Grammar

How a `VideoProjectSpec` (see `schemas/video-project.schema.json`) maps to a
MiniMax H3 generation prompt. This grammar is written in this repository's own
words; it is **not** a copy of MiniMax's prompt-skill files. Every official
rule below is grounded in the official MiniMax H3 repository and carries a
`source_url` and `checked_at: 2026-08-19`. Anything that is not stated by the
official repository is explicitly marked **community practice, not official**.

## 0. Sources

| Fact area | Source | checked_at |
| --- | --- | --- |
| System overview, output specs, model variants, module split | https://github.com/MiniMax-AI/MiniMax-H3 (README) | 2026-08-19 |
| Base-mode prompt structure (T2VA / I2VA / FL2VA / L2VA) | https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/base-en.txt | 2026-08-19 |
| Ref2VA six-section rewrite format | https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/references/ref-en.txt | 2026-08-19 |
| Official prompt-writing skill workflow | https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/SKILL.md | 2026-08-19 |
| Reproducible request shapes (conditions / target) | https://github.com/MiniMax-AI/MiniMax-H3/tree/main/scripts/readme | 2026-08-19 |

## 1. Model facts that constrain every prompt

These are hard, official limits. A compiler must reject a spec that violates
them; a prompt must never ask for something outside them.

- **Duration: 4–15 seconds.** The official output specification is
  "Output duration: 4–15 seconds". There is no shorter or longer official
  mode; a 3-second or 16-second request is invalid, not "close enough".
  (source_url: https://github.com/MiniMax-AI/MiniMax-H3, checked_at: 2026-08-19)
- **Native 32 kHz stereo audio.** Video and audio are generated together;
  the official output audio spec is "32 kHz stereo". Prompts therefore always
  describe sound: dialogue, ambience, and audience-only music.
  (source_url: https://github.com/MiniMax-AI/MiniMax-H3, checked_at: 2026-08-19)
- **Multimodal context.** H3 "supports unified understanding of multimodal
  contexts composed of text, images, video, and audio". A prompt may reference
  images, videos, and audio, and the model understands how they relate to the
  requested output. (source_url: https://github.com/MiniMax-AI/MiniMax-H3,
  checked_at: 2026-08-19)
- **24 FPS output; aspect ratios include 21:9, 16:9, 4:3, 1:1, 3:4, 9:16.**
  (source_url: https://github.com/MiniMax-AI/MiniMax-H3, checked_at: 2026-08-19)
- **768p locally vs 2K via the official API.** The open-source `H3-Base`
  generates at 768p (shorter side 768 px by default). 2K output is produced by
  `H3-Regenerate-2K`, which is **not open-sourced**; the full 2K pipeline
  combines the official `H3-Context-IR` and `H3-Regenerate-2K` APIs with a
  locally deployed H3-Base. Never imply that the complete 2K pipeline is
  locally open-sourced. (source_url: https://github.com/MiniMax-AI/MiniMax-H3,
  checked_at: 2026-08-19)
- **H3-Context-IR is hosted, not open-sourced.** It is "not included in this
  open-source release"; an API reproduces the official workflow. The prompt
  grammar below is the community path to approximate its behavior.
  (source_url: https://github.com/MiniMax-AI/MiniMax-H3, checked_at: 2026-08-19)

## 2. The five official generation modes

H3 ships two task checkpoints. The FL2VA checkpoint covers four modes that
differ only in how many keyframe images are supplied; the Ref2VA checkpoint
covers omni-reference generation.

| Mode (this repo) | Official name | Input images | Other references |
| --- | --- | --- | --- |
| `text-to-video` | T2VA | 0 | none |
| `first-frame` | I2VA (first-frame-to-video) | 1 (first frame) | none |
| `last-frame` | L2VA (last-frame-to-video) | 1 (last frame) | none |
| `first-last-frame` | FL2VA (first-and-last-frame-to-video) | 2 (first + last) | none |
| `ref2va` | Ref2VA (reference-to-video) | ≤ 9 | ≤ 3 videos, ≤ 3 audio, total ≤ 12 files |

Official wording for the FL2VA checkpoint: "Supports zero, one, or two input
images. No image input: Text-to-video mode. One image input:
First-frame-to-video or last-frame-to-video generation. Two image inputs:
First-and-last-frame-to-video generation."
(source_url: https://github.com/MiniMax-AI/MiniMax-H3, checked_at: 2026-08-19)

Official wording for Ref2VA limits: "Images: ≤ 9 images. Videos: ≤ 3 clips;
each clip must be 2–15 seconds long; total duration ≤ 15 seconds. Audio:
≤ 3 clips; each clip must be 2–15 seconds long; total duration ≤ 15 seconds.
Mixed inputs: Maximum number of files across all input types is 12."
(source_url: https://github.com/MiniMax-AI/MiniMax-H3, checked_at: 2026-08-19)

### 2.1 Reference asset roles

`VideoProjectSpec.references[]` entries carry `type` (`image` / `video` /
`audio`) and `role`. The role tells the compiler how the asset may be used:

| Role | Meaning | Typical mode |
| --- | --- | --- |
| `first-frame` | The image is the exact first frame at 0.00 s | `first-frame`, `first-last-frame` |
| `last-frame` | The image is the exact final frame at the end of the video | `last-frame`, `first-last-frame` |
| `style` | Image defines look, palette, texture | `ref2va` |
| `subject` | Image defines a character / object / environment | `ref2va` |
| `motion-reference` | Video defines movement, camera, rhythm | `ref2va` |
| `soundtrack` | Audio is copied or referenced as music / ambience | `ref2va` |
| `reference` | Generic reference (fallback) | `ref2va` |

Mode selection is derived from the reference set:

- No references → `text-to-video`.
- Exactly one image with role `first-frame` → `first-frame`.
- Exactly one image with role `last-frame` → `last-frame`.
- Two images, one `first-frame` and one `last-frame` → `first-last-frame`.
- Any video or audio reference, more than two images, or any image whose role
  is not a keyframe role → `ref2va`.

## 3. Prompt structure per mode

The official prompt-writing skill defines two prompt shapes: the base shape
for the four FL2VA modes and the six-section shape for Ref2VA.
(source_url: https://github.com/MiniMax-AI/MiniMax-H3/blob/main/skills/h3-prompt-writing/SKILL.md, checked_at: 2026-08-19)

### 3.1 Base shape (text-to-video / first-frame / last-frame / first-last-frame)

A base-mode prompt is one or two parts:

1. **Optional alignment instruction** (only for keyframe modes), as the first
   line, followed by one blank line.
2. **Three core fields**, in this exact order:
   `integrated_multimodal_description`, `overall_soundscape`,
   `non_diegetic_music`.

The alignment instruction lines are fixed by the official guide
(source_url: .../references/base-en.txt, checked_at: 2026-08-19):

- `first-frame`:
  `For the target video, at 0.00 seconds into the target video, <Picture 1> (from [Shot 1]) is fully referenced.`
- `last-frame`:
  `How the reference pictures align with the target video — <Picture 1> (from [Shot N]) aligns with the S.SS-second mark of the target video.`
  where `N` is the index of the final shot and `S.SS` is the duration to two
  decimal places.
- `first-last-frame`:
  `How the reference pictures align with the target video — Picture 1 (from Shot 1) aligns with the 0.00-second mark of the target video; Picture 2 (from Shot N) aligns with the S.SS-second mark of the target video.`
- `text-to-video` has **no** alignment instruction and starts directly with
  the three core fields.

#### 3.1.1 `integrated_multimodal_description`

The main body. It describes visuals, actions, shots, speakers, dialogue,
singing, and diegetic audio along the timeline. Rules from the official guide:

- `[Shot 1]` opens the description and carries **no timestamp**. Later shots
  use `[Shot N] At MM:SS.mmm, ...` with strictly increasing cut times inside
  the video duration.
- State the overall style and initial composition at the start of `[Shot 1]`
  (e.g. `Live-action, cinematic, a medium-wide shot frames ...`).
- Camera motion is written as natural English with three optional dimensions:
  motion type (`Zoom In/Out`, `Push In/Pull Out`, `Pan Left/Right`,
  `Truck Left/Right`, `Tilt Up/Down`, `Pedestal Up/Down`, `Arc Shot`,
  `Tracking Shot`, `Static Shot`, `Shake Slightly/Strongly`, `POV`,
  `Roll Clockwise/Counterclockwise`), amplitude (`with small/large amplitude`),
  and speed (`at slow/fast speed`).
- Speakers get stable IDs `(S1)`, `(S2)`, ...; dialogue and lyrics are written
  as `<d>[Language] exact words</d>` and are never translated. Voiceover uses
  `says in an off-screen voiceover` and states that the on-screen lips remain
  closed. `<scenetrans>` marks dialogue crossing a cut; `<cutoff>` marks speech
  truncated by the video end.
- On-screen text (signs, labels, subtitles) is placed in English double
  quotation marks and preserved verbatim.

Keyframe-specific guidance from the official guide:

- `first-frame`: begin from the image and develop forward. Establish the
  style, subjects, composition, and scene anchors in the image first, then
  describe the next action. Structure: **first-frame anchor → action onset →
  continuous development → result or reaction**.
- `last-frame`: infer a plausible earlier state, then describe how characters,
  objects, camera, and scene gradually approach the reference image.
  Structure: **plausible preceding state → explicit action and transition
  path → gradual convergence in the final shot → last-frame landing**.
- `first-last-frame`: describe the path between the two frames — how the
  subject moves, how poses change, how composition evolves, how scene or
  lighting transitions. FL2VA generally favors a single shot so the model can
  interpolate continuously. Structure: **first-frame state → observable
  intermediate changes → progressively narrowing differences → last-frame
  state**.

#### 3.1.2 `overall_soundscape`

1–4 English sentences in one paragraph summarizing ambient sound, physical
action sounds, and non-verbal human sounds across the whole video (wind, rain,
traffic, footsteps, fabric, impacts, breathing, laughter). Dialogue, singing,
and diegetic music stay in the multimodal description. Use `N/A` only for
complete silence.

#### 3.1.3 `non_diegetic_music`

1–3 English sentences describing background music only the audience can hear:
instrumentation, tempo, rhythm, dynamic changes. No abstract mood words. Use
`N/A` when there is no non-diegetic music.

### 3.2 Ref2VA shape (six sections)

A Ref2VA prompt has exactly six sections in this order
(source_url: .../references/ref-en.txt, checked_at: 2026-08-19):

1. `subject_definitions` — defines referenced content and its reference labels.
2. `summary` — one short paragraph with a square-bracketed task-type prefix.
3. `retention_analysis` — how each referenced item is preserved/transferred.
4. `detailed_description` — the main body, shot by shot in playback order.
5. `overall_soundscape` — ambience and physical sounds.
6. `non_diegetic_music` — audience-only score.

#### 3.2.1 Reference labels

Four label types, numbered independently per category:

| Label | Meaning |
| --- | --- |
| `<Subject N>` | Reusable visible content (person, object, scene, style, action) |
| `<Picture N>` | A reference image used as a concrete frame or composition anchor |
| `<Video N>` | A reference video providing editing source, continuation, or temporal structure |
| `<Audio N>` | An audio signal that is copied or referenced |

Once assigned, a label keeps the same meaning across all six sections. A
speaker bound to a subject reuses the target video's global `(Sx)` ID.

#### 3.2.2 `summary` task types

The summary begins with a square-bracketed prefix combining task types with
` + `: `keyframe completion`, `reference generation`, `video editing`,
`video continuation`, `audio reuse`, `audio reference`. Example:
`[reference generation + audio reference]`.

#### 3.2.3 `retention_analysis` markers

Visible content: `fully_preserved`, `partially_preserved`,
`attribute_transfer`, `weak_reference`. Audio: `fully_copy`,
`partially_copy`, `reference`, `weak_reference`. One line per label.

#### 3.2.4 `detailed_description`

The style is established in one or two English sentences **before** `[Shot 1]`
(unlike base mode, where style opens `[Shot 1]`). Shot, camera, speaker, and
dialogue formats are shared with the base guide. Reference labels are inserted
at their first appearance and where their roles apply. For generation tasks
the official guide recommends 350–500 English words; dialogue-dense content
prioritizes the complete spoken timeline over word count.

## 4. Continuity

Continuity is expressed inside the prompt text, not as a separate section:

- Keep subject identity, wardrobe, colors, key objects, and spatial
  relationships consistent across shots; state this explicitly when it must
  survive a cut.
- `VideoProjectSpec.frames.continuity_requirements[]` and
  `constraints.preserve[]` items are folded into the description as explicit
  sentences (e.g. "The subject wears the same jacket in every shot.").
- `constraints.forbidden[]` items are folded in as explicit prohibitions
  (e.g. "No text overlays appear.").
- Dialogue that crosses a cut uses `<scenetrans>` and an explicit continuity
  phrase (`continues seamlessly across the cut`); speech truncated by the end
  of the video uses `<cutoff>`.
- Cut times must be strictly increasing and the final shot must land exactly
  at the requested duration.

## 5. Compiling a VideoProjectSpec

The compiler (`src/ai_video_director/compilers/minimax_h3.py`) performs this
mapping:

1. **Validate duration** — `4 ≤ duration_seconds ≤ 15`, hard, no exceptions.
2. **Collect references** — merge `manifest.assets` and `spec.references`,
   then apply `frames.first_frame_asset_id` / `last_frame_asset_id` role
   overrides.
3. **Resolve mode** — explicit `spec["mode"]` if present (used by direct
   callers and tests), otherwise infer from the reference set (section 2.1).
4. **Validate mode-specific reference rules** — FL2VA modes accept only the
   exact keyframe image counts; Ref2VA enforces ≤ 9 images, ≤ 3 videos,
   ≤ 3 audio, total ≤ 12 files, and requires at least one reference.
5. **Build the prompt** — base shape (section 3.1) or Ref2VA shape
   (section 3.2), in English by default, with dialogue preserved in its
   original language inside `<d>`.
6. **Emit the generation request** — `model: "minimax-h3"`, `mode`, `prompt`,
   `reference_manifest` (reference-manifest.schema.json shape),
   `duration_seconds`, `resolution_hints` (aspect ratio from the spec),
   `provider`, and `evidence` (carried from the spec, defaulting to the
   official repo URL and `checked_at: 2026-08-19`).

## 6. Community practice (not official)

The following are useful habits observed in community usage of H3; they are
**not** stated by the official repository and must not be presented as
official capabilities:

- Writing the prompt in English even when the final dialogue is in another
  language (the official guide preserves dialogue language inside `<d>` but
  writes the surrounding description in English). **Community practice, not
  official.**
- Using a single continuous shot for `first-last-frame` transitions to help
  interpolation. The official guide *recommends* this for FL2VA, so it is
  grounded in the official guide rather than pure community practice.
- Treating the prompt grammar here as a local approximation of the hosted
  `H3-Context-IR` preprocessing. The official repository explicitly says
  developers can "follow the Prompting Guidance to build their own
  context-processing system", but the hosted module itself is not open-sourced.
- Any claim about a specific prompt wording reliably producing a specific
  visual result. Generation quality varies; the official repository makes no
  such guarantees.