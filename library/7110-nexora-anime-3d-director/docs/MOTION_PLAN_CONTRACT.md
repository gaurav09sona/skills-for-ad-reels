# AI-authored motion plan contract — NEXORA 1.5.0

The AI Animation Director owns choreography. It writes `animation/motion_plan.json`; the engine executes that plan and must not replace an existing authored plan with a fixed template.

## Timebase and sampling
- Canonical timebase: absolute project seconds.
- Every shot has `startSeconds`, `durationSeconds` and ordered camera keys.
- Use 24/30 fps for dialogue/drama; 48/60 fps for fast combat if rendering resources permit.
- All motion is deterministic. The same frame number must always produce the same pose.

## Shot and actor schema
Each shot includes `shotId`, absolute start/duration, camera framing/movement/lens/keyframes, actors, VFX events, audio cues, and continuity notes.
Each actor includes a stable `characterId`, base action, blocking, gaze, action phases, facial performance, and optional `rootKeyframes`/`jointKeyframes`.

`jointKeyframes` use absolute seconds. Supported channels include `headRotation`, `neckRotation`, `spineRotation`, `chestRotation`, `hipsRotation`, `leftArmRotation`, `rightArmRotation`, `leftForearmRotation`, `rightForearmRotation`, `leftLegRotation`, `rightLegRotation`, `leftKneeRotation`, and `rightKneeRotation`. Values are `[x,y,z]` Euler radians.

## Anime performance
Every character remains alive between actions: idle breathing, eye blinks, gaze shifts, weight changes, hair/accessory follow-through, and controlled facial acting. Use anticipation, acceleration, contact, overshoot, follow-through and settle. Walk/run must show alternating leg phases and planted stance; turns sequence eye/gaze, head, neck, shoulders, then hips. Avoid accidental static holds longer than four frames.

## Fight direction
Do not use one generic `attack` for a full exchange. Break combat into small timed beats:
- `guard`, `block`, `parry`, `dodge`
- `jab`, `cross`, `hook`, `uppercut`, `kick`, `roundhouse`, `sweep`, `jump_attack`
- `sword_slash`, `sword_thrust`, `hit_react`, `knockback`, `fall`, `get_up`

Every attack has `startSeconds`, `durationSeconds`, `impactSeconds`, target character, hand/leg, direction, camera kick, and optional VFX/SFX. The target must be staged in the same shot and receive a timed block, dodge, parry, hit reaction or knockback. Use readable silhouettes and screen direction; do not put both fighters in the same screen position.

For production-level fighting, attach authored VRMA clips for core moves or rigged animation clips. Procedural combat curves are a fallback, not motion-capture quality.

## Character and asset requirements
- VRM is preferred for anime MToon materials, humanoid bones, standardized facial expressions and spring bones.
- VRMA supplies reusable authored animation clips.
- Rigged GLB/GLTF is accepted but facial controls depend on its morph targets.
- Do not claim anime-quality character art if only the built-in procedural placeholder is present.

## Lip-sync
The uploaded dialogue file is the master clock and must not be time-stretched or pitch-shifted. Speaker-labeled SRT/VTT creates timed speaker windows. For best lip shapes, import provider timestamped viseme/phoneme JSON. Rhubarb provides approximate timed mouth-shape cues; transcript-based and audio-envelope modes are lower-fidelity fallbacks. The current voice must only move the assigned speaking character's mouth.

## QA
Validate shot and keyframe timing, actor IDs, combat target/reaction pairs, output FPS, video/audio streams, dialogue non-silence, BGM presence, viseme source/confidence, model type and contact sheet. Never report a preview placeholder as final anime 3D.
