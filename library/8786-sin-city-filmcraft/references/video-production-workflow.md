# Storyboard-to-video production workflow

## Operating principle

For a full film, produce and approve one scene or continuity cluster at a time:

`locked scene card → canonical shot rows → storyboard keyframes → approved visual continuity → shot clips/takes → observed actuals → scene assembly → continuity and post turnover`

Do not generate a complete feature from one prompt. Maintain the film/sequence/scene canon while working in bounded batches.

When the user asks for actual media rather than planning, use the available image/video/previs or camera-production capability and follow its specific instructions. Rendering is part of the task: a prompt package alone is not completion. If no renderer or footage workflow is available, mark every asset `unrendered` and identify the missing execution step.

## 1. Lock the scene

Before storyboarding, require:

- scene function, value turn, viewpoint, entry and consequence images;
- character objectives, entering physical/emotional states, wardrobe, wounds, props, handedness, and screen direction;
- location geometry, time, weather, motivated light direction, environmental movement, and sound bed;
- scene duration target and coverage priorities;
- original identity/location authority images when image or video generation needs them;
- stunt, intimacy, weapons, traffic, rain, fire, animals, minors, VFX, and data-safety constraints.

## 2. Author canonical shot rows

Create or update an original production CSV using `assets/production-shot-template.csv`. Each shot must contain:

- one narrative job;
- one visible primary action;
- one dominant graphic idea;
- no more than one primary camera move;
- an explicit move stop;
- an observable end state inherited by the next shot;
- sound that preserves space and identifies the decisive object/action;
- continuity and prohibition fields.

Technical camera values are production choices. Specify the real camera/lens/format when known. If unknown, write a tested starting package and label it `ORIGINAL DESIGN`, not source-film metadata.

## 3. Build a production batch

Run:

```powershell
python scripts/storyboard_pipeline.py build-batch <production-shots.csv> --output-dir <batch-dir> --scene <scene-id>
```

Use repeated `--shot <shot-id>` to limit a pickup or test. The command writes:

- `batch.md`: director-ready shot cards, storyboard prompt, video/live-action brief, sound, and acceptance tests;
- `batch.json`: structured handoff for other tools;
- `continuity-ledger.csv`: entering/planned/accepted states and asset status.

## 4. Produce storyboard keyframes

For every shot, create at least one representative keyframe at the decisive composition or end state. Use two or three frames only when the move or transformation cannot be judged from one image.

Judge the frame before video:

1. story beat reads without dialogue;
2. geography and screen direction are clear;
3. actor identity, wardrobe, prop hand, wounds, and eyeline match canon;
4. two/three tonal masses read at thumbnail size;
5. selective color is confined to its semantic object;
6. source light and shadow direction are physically coherent;
7. hands, contact, reflections, rain/atmosphere, text, and edges survive close inspection;
8. the frame is an original design, not a recreation of a reference-film panel.

Write the approved image path and review note into the production database. Mark rejected variants non-canon.

## 5. Produce video or live-action takes

### Generated video

- Start from approved original identity/location/keyframe references.
- Generate one shot or one tightly coupled action unit at a time.
- State exact start, trigger, action, camera move, stop point, and end state.
- Exclude future beats, extra characters, extra camera moves, uncontrolled color, text artifacts, and anatomy/contact failures.
- Request handles when editorial needs them, but do not pad dramatic timing with idle motion.

### Live action

- Treat the same row as the director/camera/lighting/sound brief.
- Slate shot/take/version; record actual lens, distance, height, support, fps, shutter, filtration, and exposure.
- Capture clean plates, mattes, lighting references, room tone, wild lines, prop sounds, and VFX interaction elements where required.
- Preserve a safer editorial coverage option for essential exposition, geography, and performance turns.

## 6. Review actual assets

Review the beginning, decisive action, and final frame—not only a thumbnail. Record:

- actual first and final state;
- actual duration and usable handles;
- identity/performance/geography/continuity deviations;
- camera drift, unintended reframing, motion cadence, or focus defects;
- lighting/color/composite/anatomy/contact defects;
- dialogue sync, ambience continuity, sound perspective, and transient timing;
- `accept`, `conditional`, `revise`, or `reject`, with one primary revision variable.

An accepted actual overrides the planned assumption for downstream continuity. Update the next shot before generating or shooting it.

## 7. Assemble and turn over the scene

- Cut for dramatic causality first, then graphic rhythm.
- Verify `establish → isolate power → reveal object/look → rupture → consequence` where appropriate; do not force it on every scene.
- Preserve readable geography before fragmenting action.
- Use sound bridges to join graphic discontinuities.
- Hold the consequence long enough to register.
- Update scene runtime, omitted coverage, pickups, VFX/ADR/FOLEY/score/grade needs, and the canonical final frame.

The next scene inherits only accepted actuals and explicit editorial decisions.

## Batch acceptance gate

A batch is ready for downstream production only when:

- every shot has a storyboard or an approved explicit waiver;
- essential identity/location references are original and versioned;
- start/end states form an unbroken continuity chain;
- camera and performance instructions are observable and non-contradictory;
- dialogue/narration is original and timed;
- sound perspective and transition are specified;
- safety/VFX/data requirements are assigned;
- filenames, versions, status, and accepted actuals are traceable;
- the scene still functions without the graphic-noir treatment.
