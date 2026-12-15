---
name: animated-explainer
description: >
  Produce an original, vector-style 2D animated explainer or promotional film from a topic:
  research, script, timestamped shot plan, character and environment art direction, layered asset
  generation with chroma-key cutouts, voiceover-first timing, a deterministic seek(t) animation
  timeline, pace and overlap audits, sound design, and a 1080p60 MP4 render with contact-sheet QC.
  Use when the user asks for a Kurzgesagt-style educational animation, an animated explainer, a
  character-led science video, a scripted storyboard, a seekable HTML film, or the full
  prompt-to-MP4 pipeline. Enforces approval gates: no asset generation or spend before the script
  and storyboard are approved.
license: MIT
---

# Animated explainer

Build one film per project. Everything is a parameter: topic, mode, duration, style preset, palette,
characters, camera energy, transition set, typography, voice, music, render engine, creative dials.
Parameters live in `film.config.json`; changing one re-runs only the phases listed in the matrix in
[references/parameters.md](references/parameters.md).

The method merges field practice from open-source explainer skills — voiceover-first timing, style
anchoring, retention passes, overlap auditing, deterministic capture. Sources and what was adopted
are listed in [docs/research.md](docs/research.md).

## Phase gates

Run phases in order. A gate is a hard stop: present the artifact, ask, wait.

| #  | Phase           | Artifact                                                              | Gate                           |
| -- | --------------- | --------------------------------------------------------------------- | ------------------------------ |
| 0  | Intake          | `film.config.json` with the five answers and creative dials            | Confirm before research        |
| 1  | Reference       | Visual analysis, palette, contact sheet, scene/motion breakdown        | Only if a reference exists     |
| 2  | Research        | Claim ledger with 2 sources per fact, chosen angle                     | Presented with the script      |
| 3  | Script + plan   | Full narration, beat timings, timestamped shot plan, character spec    | **HARD STOP: approval**        |
| 4  | Narration lock  | One complete VO take, word timings, locked master clock                | Review the take                |
| 5  | Art + assets    | Background plates, characters, props, rigs, sprite QC                  | **HARD STOP: spend approval**  |
| 6  | Animation       | Deterministic timeline, seekable HTML preview, half-res animatic       | Review the animatic            |
| 7  | Pacing audits   | Beat coverage, dead zones, text/character overlap, VO sync             | Zero unfixed violations        |
| 8  | Mix             | Music, SFX, ducked mix, stems                                          | Review the mix                 |
| 9  | Render + QC     | Smoke test, contact sheets, preview clips, fixed defects, final MP4    | Deliver                        |
| 10 | Delivery        | MP4 + HTML + project + manifest + verified-vs-claimed report           | Sign-off                       |

Never claim a render, asset, or verification that did not happen. If the environment cannot render,
deliver the runnable project and the exact remaining commands instead.

## Non-negotiables

1. No generic AI slideshow, no single flattened image zoomed per scene, no static image pans.
2. Layered artwork: every scene has background, midground, foreground, with independent motion.
3. Characters keep one locked design; regenerate only from the approved reference sheet.
4. Original art only. Never copy a studio's characters, logos, or exact compositions.
5. Facts come before drama. Every narration claim is in the claim ledger with sources.
6. Do not generate final assets, spend money, or call paid APIs before gate 5 approval.
7. Text is added in code, never baked into generated artwork.
8. Motion uses anticipation, squash/stretch, overshoot, follow-through, stagger, secondary motion.
9. Every frame is a pure function of time. No wall-clock, no unseeded randomness.
10. Narration is the master clock: timing comes from the recorded read, not from scene guesses.
11. QC before delivery; fix defects and re-check rather than explaining them away.

## How to start

1. Read [references/parameters.md](references/parameters.md). Ask the intake questions in **one**
   message, each with a recommended default. Recommend three fact-checked topic angles if the user
   has no topic.
2. Write `film.config.json`. Echo every value back before research.
3. If a reference video is supplied, run
   [references/reference-analysis.md](references/reference-analysis.md). If none, derive the visual
   language from the style preset.
4. Research and draft with [references/script-storyboard.md](references/script-storyboard.md).
   Present the approval package. Stop at gate 3.
5. After script approval, record narration and align it per
   [references/audio.md](references/audio.md). Lock the timeline at gate 4.
6. Art-direct and generate assets with
   [references/art-direction.md](references/art-direction.md) and
   [references/assets-rigging.md](references/assets-rigging.md). Stop at gate 5.
7. Build the timeline using the `seek(t)` contract in
   [references/motion-engine.md](references/motion-engine.md), drawing moves from
   [references/motion-library.md](references/motion-library.md). Start from
   [assets/timeline-starter/index.html](assets/timeline-starter/index.html).
8. Audit pacing and collisions with [references/pacing-retention.md](references/pacing-retention.md)
   and the bundled tools. Fix before mixing.
9. Mix with [references/audio.md](references/audio.md).
10. Smoke-test, render, and QC with [references/render-qc.md](references/render-qc.md).
11. Track state, prompts, and spend with [references/production-ops.md](references/production-ops.md)
    so any stage can be resumed or re-quoted without redoing paid work.

## Engine choice

`engine: canvas` uses the bundled starter, renderer, and player. `engine: hyperframes` keeps this
skill's script, shot plan, and assets but follows the installed HyperFrames skill for composition
and rendering. Never run both pipelines on the same film.

## Project layout

```
<slug>/
  film.config.json
  state.json                 phase status, approvals, locks
  research/claims.md
  script/script.md  shotplan.json  timings.json
  art/style/analysis.md  palette.json  contact-sheet.jpg  characters/<name>-sheet.png
  art/plates/bg-<scene>.png
  art/sprites/<char>/<part>.png
  art/props/<prop>.png
  timeline/index.html  render.mjs  audio/  build/frames/  out/
  prompts.log  costs.md
```

## Deliverable contract

Every delivered film states: mode and duration, resolution and fps, engine used, which gates were
approved and when, verified facts count, asset count, frame count, CRF/codec, loudness target,
contact-sheet paths, preview-clip paths, audit results, and every known defect or unverified item.

Deliver both the MP4 and the seekable HTML when the engine supports it: the HTML is the editable
master, the MP4 is the distribution copy.
