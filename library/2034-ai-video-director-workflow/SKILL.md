---
name: ai-video-director-workflow
description: Manage an AI-generated narrative video as a director-led, gate-based production from premise through delivery. Use for starting, planning, continuing, auditing, repairing, or reviewing AI shorts, AI animation, AI comics, music videos, trailers, or cinematic scenes; for building style bibles, asset locks, storyboards, shot cards, prompts, continuity checks, rough cuts, delivery packages, or production retrospectives; and whenever character identity, sensory perspective, scene geometry, sound-image rules, version drift, or cross-shot continuity must remain stable.
---

# AI Video Director Workflow

Treat the project as a constrained directing system, not a collection of attractive prompts. Advance through gates G0–G9. Do not mark a gate passed until its required artifacts exist and its acceptance checks pass.

## Start by identifying the operating mode

- **Start**: establish G0, create the project manifest, then advance one gate at a time.
- **Continue**: inspect existing artifacts, reconstruct the manifest, report the current gate, and continue from the earliest failed dependency.
- **Audit**: score every gate as `pass`, `conditional`, `fail`, or `not_started`; do not silently repair unless asked.
- **Repair**: identify the violated invariant or missing dependency, make the smallest upstream fix, then revalidate downstream artifacts.
- **Generate**: produce only the artifact requested, but verify that its upstream gate has passed.

Read [references/v2-gates.md](references/v2-gates.md) for gate procedures and acceptance criteria. Read [references/templates.md](references/templates.md) when creating manifests, bibles, shot cards, review logs, or delivery records.

## Preserve the invariant registry

Create one project-wide invariant registry at G0 and carry it into every later artifact. It must include:

- protagonist identity, age, ability/disability or sensory condition, motivation, emotional baseline, and forbidden portrayals;
- world and scene geometry;
- visual grammar, camera axis, palette, aspect ratio, and temporal rules;
- sound-to-image mapping and dialogue constraints;
- forbidden effects, text, logos, continuity changes, and unsafe model assumptions;
- ending decision and the story promise it fulfills.

Copy the relevant invariants into each shot card. Never rely on conversational memory. If an output violates an invariant, label it failed even when visually attractive.

## Run the gates

1. **G0 Premise** — lock the human premise, non-negotiable character facts, audience promise, and ending.
2. **G1 Rule bible** — lock visual, spatial, sensory, sound, camera, text, and prohibition rules.
3. **G2 Master assets** — lock characters, costumes, props, environments, layouts, and reference images.
4. **G3 Dynamic storyboard** — prove the whole story with timeline, keyframes, micro-storyboards, and rough sound.
5. **G4 Risk prototypes** — test 5–8 shots most likely to fail before bulk production.
6. **G5 Production cards** — convert every approved shot into one bounded generation task.
7. **G6 Batch production** — generate, version, review, and select shots without losing provenance.
8. **G7 Rough cut** — lock narrative timing with picture-lock V0, contact sheet, and rough sound mix.
9. **G8 Finishing** — repair dialogue, sound image, UI, VFX, color, transitions, and continuity.
10. **G9 Delivery** — export the master and retain the evidence, rights, tools, and project records.

## Enforce dependency rules

- Do not generate production video before G0–G2 pass.
- Do not bulk-generate before the relevant G4 prototype passes.
- Do not use subtitles, voice-over, or UI text to explain a shot that failed visually.
- Split a shot when it contains more than one primary action, conflicting camera moves, or dialogue that cannot fit naturally.
- Prefer deterministic post-production for typography, UI, exact graphics, compositing, file checks, and contact sheets.
- Keep generative tools focused on characters, environments, motion, performance, texture, and cinematic variation.
- Treat final audio as part of directing, not decoration.

## Report every work session

Return:

1. current gate and status;
2. artifacts created or reviewed;
3. invariant violations and continuity risks;
4. decisions made and why;
5. the next smallest executable action;
6. whether the project is allowed to advance.

Use `scripts/validate_manifest.py PROJECT_MANIFEST.json` when a manifest exists. The validator checks required fields, gate order, upstream dependencies, unresolved blockers, and whether a later gate was marked passed prematurely.

## Repair failures upstream

Map failures to their earliest cause:

- wrong story meaning or ending → G0;
- inconsistent look, perception, sound mapping, or camera language → G1;
- face, clothing, prop, or geometry drift → G2;
- pacing, comprehension, missing setup/payoff, or dialogue duration → G3;
- model inability or transition instability → G4;
- overloaded prompt or contradictory motion → G5;
- weak variant selection or version confusion → G6;
- missing causality or emotional rhythm → G7;
- polish and continuity defects → G8;
- export, rights, metadata, or evidence defects → G9.

After any upstream change, mark every dependent downstream gate `conditional` until rechecked.
