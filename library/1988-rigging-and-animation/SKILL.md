---
name: rigging-and-animation
description: Rig, skin, retarget, and animate characters, first-person viewmodels, vehicles, and articulated props in neutral clay at Gate 2. Use for skeletons, open bind poses, geodesic weights, WebGPU TSL dual-quaternion skinning, IK/swing-twist, foot-locking, prop handoffs, and deformation stress tests.
---

# Rigging and animation (Gate 2)

Build clean skeletons, volume-preserving deformations, and physically grounded motion cycles in pure neutral matte clay before any textures or mood lighting enter the pipeline. Works identically for hyperreal and stylized characters, creatures, vehicles, and props: if joints collapse, limbs twist, or contacts float in neutral clay, shaders will only make the defect louder.

## 1. Start from a relaxed, open anatomical bind

- **Open bind pose only:** Author organic characters and limbs in a relaxed A-pose or open anatomical bind with natural digit spacing, radial edge loops around high-range joints (shoulders, elbows, hips, knees, thumb-index web), and anatomically placed pivots. Never mirror a closed/curled pose or sculpt single-frame vertex-offset hacks.
- **Validate hierarchy on import:** Verify bone naming, handedness, rest axes, uniform `1.0` scale, and inverse bind matrices (`IBMs`) on load (`rigBonesFromModel`, `extendCharacterGltfLoader`). Keep IK targets and prop markers in a separate IK/socket branch so deform bones stay pure.

## 2. Agent-native tool & runtime ladder (use before headless Blender)

Check [Atlas](https://kiwami-studio.pages.dev/atlas) and prefer zero-GUI CLI/runtime tools before dropping into headless `bpy`:

1. **Rest-pose modular part fitting:** Use [RigFit](https://github.com/weilueluo/rigfit#readme) (`rigfit assemble <scene> --out <dir>`) to fit unplaced armor, gear, or attachments onto a rigged or static base mesh from 4 orthographic turnaround views (`front`, `left`, `back`, `right`) while preserving the original skeleton and IBMs. Note: fitted part outputs are **unskinned** — transfer or bind skin weights before animating.
2. **Motion timing & landmark measurement:** Pair [reference-forensics](../reference-forensics/SKILL.md) (60 fps frame sheets, Lucas–Kanade optical flow) with [MediaPipe Hands / Pose](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) (`HandLandmarker`: 21 landmarks/hand; `PoseLandmarker`: 33 body landmarks) to measure cadence, contact beats, and phase without tracing 3D joint tracks from a single camera.
3. **Kiwami runtime character & viewmodel APIs:** Use `kiwami-studio/character` (`createCharacter`, `createCharacterAnimation`, `probeFoot`, `ContactIK`, `CharacterAnimState`, `ViewmodelEquipment`, `createViewmodelPresentation`, `rigBonesFromModel`, `extendCharacterGltfLoader`) for unified `third-person` / `true-first-person` / `fps-viewmodel` mode switching, ground-probed foot locking, and dual-projection framing.
4. **Skin- and animation-safe GLB optimization:** Run [`@gltf-transform/cli`](https://gltf-transform.dev/cli) conservatively on rigged assets:
   ```sh
   gltf-transform optimize in.glb out.glb --flatten false --join false --simplify false --prune false --compress meshopt
   ```
   `meshopt` compresses geometry and resampled animation tracks (`--resample`); `--flatten`/`--join`/`--prune` can strip named joints, sockets, or morph targets. Always diff bone names, IBMs, and sampled world transforms after decode.
5. **Keyframed choreography & Blender fallback:** Author multi-track camera/reload curves in **`Theatre.js` Studio** and play exported JSON via `@theatre/core` synced to the game clock (see [WebGPU stack notes](../make-game/references/threejs-webgpu-and-streaming-traps.md)); drop to headless `bpy` only when custom weight painting, control-rig baking, or complex mocap/BVH retargeting exceeds the tools above.

## 3. Core deformation & solver invariants

- **Geodesic skin weights:** Weld coincident UV-seam positions before seeding weights by geodesic distance through connected surface topology, blocking shortcuts across touching digits or limbs. Cap at `≤ 4` nonnegative normalized influences per vertex and keep crisp peak ownership per segment (over-blurred weights turn digits into soft tubes even under DQS).
- **WebGPU TSL dual-quaternion skinning (DQS):** For rigid and twist-heavy joints (forearms, shoulders, hips), compute skin transforms relative to bind (`world * boneInverse`), align each quaternion pair to the dominant real hemisphere (`dot >= 0`), blend both halves, normalize by the real norm, orthogonalize the dual part along the real part, and transform `positionLocal`, `normalLocal`, and `tangentLocal`. Reject unbaked shear or non-uniform scale.
- **Analytic two-bone IK & swing-twist:** Solve limb IK in sphere-intersection form (`x = (a² − b² + d²) / (2d)`), clamp unreachable spans, retain a continuous pole vector near extension, and log residuals. Decompose swing and axial twist (`2 * atan2(q_axis, q.w)`), distribute twist progressively along the twist chain without double-applying at the distal joint, and sweep across the quaternion sign boundary.
- **Contact-locked handoffs:** Mark `approach → first contact → load transfer → release → settle`. Constrain full palm frames (position + normal) in prop space during holds and carry measured hand velocity across release.

## 4. On-demand references (1 hop deep)

Load only the reference matching the active rig class:

| Trigger | Read |
|---|---|
| First-person arms, grip biomechanics, thumb webbing, wrist continuity, or dual-projection viewmodels | [FPS viewmodel rigs](references/fps-viewmodel.md) |
| Full-body skeletons, mocap/BVH retargeting, root motion, foot-locking, or locomotion loop hitches | [Biped locomotion and retargeting](references/biped-locomotion-and-retargeting.md) |
| Articulated vehicles, weapons, doors, mechanical pivots, constraint handoffs, or travel sweeps | [Mechanical and prop rigs](references/mechanical-and-prop-rigs.md) |

## 5. Gate 2 rigging exit proof & frozen handoff contract

Deliver all four checks in neutral matte clay before advancing to Gate 3:

1. **Neutral-clay deformation stress sheet:** Capture extreme poses (bind, fist, spread, thumb sweep, max forearm twist, deep crouch/sprint/jump, or full mechanical travel) at gameplay and close-up angles, plus per-digit/limb weight heat maps.
2. **Skinned-surface geometry receipts:** Evaluate actual deformed triangles (not near-surface vertex heuristics) across sampled frames: `0` non-adjacent self-intersections, `0` inter-limb/prop crossings, bounded triangle area stretch (`≤ 2.2×`), and `0` wrist/joint discontinuities across quaternion sign wraps.
3. **Contact & loop receipts:** Verify backlit side crops at held contacts (`0` daylight gap), foot-plant slip/penetration bounds on locomotion clips, and periodic loop closure (`≤ 0.5 mm` endpoint drift on closed cycles).
4. **Frozen handoff to Gate 3:** Verified rigged GLB with clean `gltf-transform inspect`/`validate` receipt, intact bone/socket names and IBMs, and passing clay animation playback in WebGPU.
