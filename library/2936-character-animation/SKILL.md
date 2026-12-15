---
name: character-animation
description: Production 3D character animation in Blender 4.5+: Pure-FK relaxed arm pendulums, 2D direction-aware grounded locomotion, zero-overstretch Pythagorean IK legs, millimeter bone-parented hand-to-prop sockets, causal acting beats, and automated physics QA.
---

# Character Animation & Body Mechanics

## 1. Kill Robotic A-Pose (Pure-FK Relaxed Arms)
- Keep humanoid arms in **Pure-FK relaxed pendulums** everywhere outside explicit prop-contact IK windows (`upper_arm` natural hang, `forearm` in `'YXZ'` hinge plane with slight organic bend, gentle opposing swing during walks).
- Never leave stiff outward A-pose arms or awkward supinated wrist twists in silhouettes.

## 2. 2D Direction-Aware Grounded Locomotion
- Derive stride phase and foot placement dynamically from the 2D velocity vector (forward, reverse, sidestep) so feet plant cleanly on deck elevation (`0` foot skating, `0` crabbing).
- Enforce **Pythagorean zero-overstretch IK leg clamps** (never snap/pop knees past full extension, never invert knees backward).
- Keep realistic calm walking speeds (`~0.9–1.35 m/s`, jog `<= 1.45 m/s`), smooth monotonic turns (`< 280 deg/s`, zero yaw spin oscillation), 3-frame delayed chest/spine follow-through, and **`CONSTANT` interpolation on hard camera-cut boundaries** so Bezier overshoot never causes pre-cut velocity spikes.

## 3. Millimeter Hand-to-Prop Contacts & Stow Hygiene
- Attach every carried or manipulated prop via a **bone-parented Empty socket** (`COPY_TRANSFORMS`, `CONSTANT` influence `0 -> 1 -> 0`) calibrated to `<= 1 mm` flush contact with zero handoff snap/teleport.
- **Critical Ghost-Prop Safeguard:** Outside the active hold frame range, key **BOTH** `COPY_TRANSFORMS.influence = 0.0` **AND** `hide_render = True` / `hide_viewport = True` (`CONSTANT`) on the prop and all child meshes — `COPY_TRANSFORMS` overrides `scale = 0.001` if left active!

## 4. Readable Stylised Acting & Snappy Beat-Synced Timing
- Use physical character timing: short anticipation, fast caused action (4–12 frames), small overshoot, and crisp settle aligned to the 118–126 BPM Style v2 beat grid. Keep world physics consistent and reject floaty evenly-eased AI-morph drift.
- **Lead with Eyes & Torso:** Over-the-shoulder reactions must rotate head + chest/spine enough to read clearly in the actual shot camera (not timid invisible head micro-turns).
- **Causal 4-Beat Reactions:** Focus on task → hear/turn over shoulder → clear recognition pause & nod → deliberate prop grab / action → single clean exit turn.
- **Stagger & Asymmetry:** Offset multi-character gaze reactions by `8–16 frames` and compose group shots as asymmetric depth triangles with distinct resting stances (contrapposto, hand on hip/belt, deliberate half-step forward) — never flat mannequin rows.

## 5. Mandatory Closed-Loop QA
- Run an automated full-episode kinematics audit confirming **`fast_runs = []`, `spins = 0`, `leg_over = 0`, `back_knee = 0`, `armR_over = 0`** across every frame.
- Visually inspect actual shot-camera EEVEE strips + tight pickup close-ups via `read_file` before delivering idempotent landing scripts.
