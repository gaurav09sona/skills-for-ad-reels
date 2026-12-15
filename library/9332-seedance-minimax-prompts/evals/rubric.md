# Evaluation Rubric — Golden Examples & Compiled Prompts

This rubric defines what "good" means for the golden examples in
`examples/` and for the compiled prompts produced by the model compilers.
It is enforced by `evals/runner.py` (`python -m evals.runner`) and by
`tests/test_evals_cases.py` in CI.

Every criterion below has a **pass** and a **fail** definition and a
**weight**. A case passes the evals suite only when every applicable
criterion passes. The weights sum to 100 and are used by the runner to
report a per-case score; the suite itself is pass/fail (any failed
criterion fails the case).

---

## C-1 Schema compliance (weight 20)

**Pass**: The spec validates against `schemas/video-project.schema.json`
via `ai_video_director.validators.validate_spec()` with zero errors, and
the compiled generation request validates against
`schemas/generation-request.schema.json` (enforced by
`ai_video_director.router.route()`).

**Fail**: Any schema error — unknown fields, missing required fields
(`spec_version`, `project_goal`, `model`, `duration_seconds`,
`aspect_ratio`, `subject`, `action`, `evidence`), wrong types, or an
out-of-enum value.

## C-2 Model constraint compliance (weight 20)

**Pass**: All of the following hold for the spec's own model (values from
`models/<model>/constraints.yaml` and `models/<model>/capability.yaml`,
checked 2026-08-19):

- **MiniMax H3**: `duration_seconds` in `[4, 15]` (hard limit, no
  exceptions). Mode is one of `text-to-video`, `first-frame`,
  `last-frame`, `first-last-frame`, `ref2va`. Mode-specific reference
  rules hold: `first-frame`/`last-frame` need exactly one keyframe image,
  `first-last-frame` needs exactly two, `text-to-video` accepts no
  references, and `ref2va` needs at least one reference with
  `<= 9 images`, `<= 3 videos`, `<= 3 audio`, `<= 12 files total`.
- **Seedance 2.5**: `duration_seconds <= 30` per generation (hard
  maximum; longer timelines only via the official extension flow, at most
  `extension.count = 2`, each extension its own generation within the
  cap). Mode is one of `text-to-video`, `image-to-video`,
  `video-extension`, `video-edit`. `image-to-video` needs at least one
  reference image; `video-extension`/`video-edit` need at least one
  reference video.
- **No cross-model inheritance**: a capability of one model (e.g. the
  30s Seedance duration, or a Seedance-only mode) is rejected when
  presented to the other model's validator or compiler.

**Fail**: Any violation of the above, or a spec that passes validation
only because it borrows another model's capability.

## C-3 Evidence discipline (weight 15)

**Pass**: Every spec carries an `evidence` block with
`checked_at: "2026-08-19"` (the repo-wide fact-check date) and a
`source_url` pointing at the official source for the model
(Seedance: `https://seed.bytedance.com/en/seedance2_5`;
MiniMax H3: `https://github.com/MiniMax-AI/MiniMax-H3`). Claims about
model behavior use `evidence_level: official-doc` or `official-demo`;
third-party claims are marked `third-party` and are never presented as
official. The compiled request preserves `checked_at` (and carries the
compiler's own official `source_url` when the spec omits one).

**Fail**: Missing `evidence`, missing `checked_at` or `source_url`, a
`checked_at` other than `2026-08-19`, or a third-party claim labeled
`official-doc`/`official-demo`.

## C-4 Prompt quality (weight 25)

**Pass**: The compiled prompt is readable, specific, and original:

- **Clear subject**: `subject` is a non-empty string naming the primary
  subject(s) with appearance anchors.
- **One dominant action per beat**: `action` is present (string or timed
  beats); each beat describes one dominant action, and beats are ordered
  in time.
- **Camera language**: `camera` carries at least one of
  movement / angle / lens / shot size.
- **Audio intent**: `audio` carries at least one of
  dialogue / ambient / music / sound design. Seedance 2.5 is an
  audio-video joint generation model, so the compiled prompt must contain
  an `Audio:` line; MiniMax H3 generates native 32 kHz stereo audio, so
  the compiled prompt must contain `overall_soundscape` and
  `non_diegetic_music` fields.
- **No movie/TV/brand IP, no celebrities**: subject, action, scene,
  frame and audio text contain no known franchise, brand, or celebrity
  names (blocklist in `evals/runner.py`).
- **No unlicensed assets**: every reference asset has a local project
  path (`assets/...` or similar); external URLs are not used without a
  license attribution.

**Fail**: Missing subject/action/camera/audio intent, a beat that stacks
multiple dominant actions, or any IP / celebrity / brand / unlicensed
asset content.

## C-5 Round-trip determinism (weight 20)

**Pass**: For every pass case, `compile(spec)` (via `route()`) produces a
prompt byte-identical to `evals/expected/<case-id>.txt`, and two
consecutive compiles of the same spec produce identical text. The
expected files are produced by actually running the compiler, never
hand-written.

**Fail**: The compiled prompt differs from the expected file, or two
compiles of the same spec differ (non-deterministic compiler).

---

## Machine-readable criteria table

The runner parses this table to load the rubric. Format:
`| ID | Name | Weight | Check |` — one row per criterion.

| ID | Name | Weight | Check |
|----|------|--------|-------|
| C-1 | schema-compliance | 20 | validate_spec + generation-request schema validation |
| C-2 | model-constraint-compliance | 20 | duration caps, official modes, mode-specific reference rules, no cross-model inheritance |
| C-3 | evidence-discipline | 15 | checked_at 2026-08-19, source_url, official vs third-party labeling |
| C-4 | prompt-quality | 25 | subject, one action per beat, camera language, audio intent, no IP/celebrity/brand, no unlicensed assets |
| C-5 | round-trip-determinism | 20 | compile(spec) == evals/expected/<id>.txt, stable across runs |