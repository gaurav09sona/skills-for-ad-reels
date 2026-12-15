# Biped locomotion and retargeting

## Trigger
A full-body character floats, ice-skates across slopes, pops on animation loop seams, folds inward after mocap/BVH retargeting, or loses bone alignment after GLB export.

## Trap
Retargeting raw joint Euler angles between skeletons with different rest axes or bind poses silently flips limbs and collapses shoulders. Trusting a clip named `*_Loop` without checking start-to-end closure or separating root motion from in-place locomotion ships visible hitches and foot-sliding.

## Proven Mechanism
1. **Canonical skeleton & import validation:** Use a consistent game-engine hierarchy (`root → pelvis → spine_01..N → neck → head`, symmetric `clavicle → upperarm → lowerarm → hand` + twist bones, `thigh → calf → foot → ball`, plus separate `ik_*` roots). Register `extendCharacterGltfLoader` before parsing and extract `rigBonesFromModel(model)` to assert bone names, parent indices, uniform scale, rest axes, and valid IBMs.
2. **Rest-pose part fitting & clean retargeting:**
   - When adding modular armor or clothing in rest pose, fit with `rigfit assemble` first, then transfer skin weights from the base body mesh and test extreme limb poses (deep squat, overhead reach, trunk twist) before animating.
   - For mocap, BVH, or cross-skeleton retargeting, express source motion as world-space rotation deltas relative to each bone's rest orientation (`q_delta = q_pose * inverse(q_rest)`), remap into target rest space, and bake onto the clean game deform skeleton (strip control-rig helper bones before export).
   - When extracting cadence from 60 fps reference video, run `MediaPipe PoseLandmarker` (33 body landmarks) to measure stride frequency, foot-strike phase, and torso bob rather than copying noisy monocular 3D depth directly.
3. **Root motion vs. in-place & foot-locking:**
   - Decide explicitly per clip whether locomotion is **in-place** (capsule-driven via `createCharacter` / `createCharacterAnimation` with matched stride speed) or **root-motion** (delta extracted from `root`, never `pelvis`).
   - Eliminate slope floating and stairs clipping with `probeFoot(world, { origin, distance, radius })` wired into `ContactIK` (`setContactIK`), adjusting pelvis drop and two-bone leg IK smoothly across grounded/airborne transitions.
4. **Loop closure & transition hygiene:** Classify every clip as `static`, `periodic`, or `transient`. Enforce shortest-path quaternion slerp and seamless first/last frame continuity (position + velocity) on every periodic cycle.

## Hard Proof Gate
- Automated clip audit on the exported GLB: `0` missing/renamed deform bones, `0` non-uniform scale IBMs, periodic loop endpoint closure `≤ 0.5 mm` on root-relative limb centroids, and `0` single-frame velocity spikes at wrap boundaries.
- Neutral-clay locomotion strip (`idle → walk → run → sprint → jump → crouch → turn-in-place`) over flat ground and a `25°` slope verifying foot contact via `probeFoot` / `ContactIK` with zero knee-pop, zero shoulder collapse, and zero foot-skate beyond step tolerance.

## Evidence
Production clip audits routinely uncover nominal `*_Loop` mocap tracks whose endpoints drift by `> 40 mm` across the wrap boundary; enforcing automated closure thresholds (`≤ 0.5 mm`) and rest-relative quaternion retargeting eliminates loop hitches and inverted limb twists before gameplay integration.
