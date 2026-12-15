---
name: fcc-wf-previs
description: "Procedure: prove a prepared scene against the real set: geometry and realism, proxies at canon scale, blocking over time, camera checks, animatic. Use when a plan must be checked spatially. Not for writing the plan (see fcc-wf-scene-prep)."
metadata:
  version: "0.1.0"
  fcc-layer: "L5"
  fcc-foundation: "fcc-authority,fcc-correction-loop,fcc-capabilities"
  fcc-foundation-version: "0.1.0"
  fcc-requires: "fcc-previs-spatial,fcc-production-design,fcc-cinematography,fcc-directing,fcc-script-supervision,fcc-editing"
  fcc-requires-mode: "all"
---

# Spatial previsualization

**Authority.** Canon set geometry and character heights bind; the approved environment is never overwritten (work on a
working copy). Geometry fixes inside canon are delegated; changing canon dimensions is a change request.

## When to use
`/fcc-wf-previs <scene>` after scene preparation, or when a plan must be proven against the real set before frames.

## Required skills
fcc-previs-spatial, fcc-production-design, fcc-cinematography, fcc-directing, fcc-script-supervision, fcc-editing
(animatic review).

## Inputs
Scene package (blocking, camera specs, ledger, coverage plan); environment spec and 3D environment; identity specs
(heights, proportions). Capabilities: scene.inspect, scene.render_views, character.inspect_geometry, character.place,
blocking.validate, camera.solve/verify, continuity.check_cuts, render.reference, render.animatic. Missing ones are
reported and substituted per fcc-capabilities.
Depends on: a scene package from fcc-wf-scene-prep, an environment spec, identity specs with canon heights.

## Outputs
Environment approval request (realism and geometry separately), feasibility report per shot (PASS/FAIL/UNKNOWN with
measurements), corrected blocking and camera specs, previs frames and animatic, state updates.

## Decision authority
Agent: proxy placement, blocking refinement, camera position/height/lens within the approved look, environment detail
inside canon. Owner: environment approval when the delegation reserves it, canon dimension changes, artistic direction.

## Steps
1. **Inspect the real geometry** (`scene.inspect`): dimensions, openings and swings, furniture, units, axes. Compare with
   the environment spec; any mismatch is a finding before anything else.
2. **Environment approval views** (`scene.render_views`) from the planned camera positions plus establishing views.
   Judge realism (materials, wear, light motivation) and geometry (scale, openings, layout) **separately**; one can pass
   while the other fails.
3. **Proxies** (`character.inspect_geometry`, `character.place`): heights and eye heights by pose from canon; check
   seated contact, reach, relative scale.
4. **Blocking rehearsal over time** (`blocking.validate`): collisions, door sweeps, reach, path clearance, entrances and
   exits; correct marks/paths; re-run until clean.
5. **Cameras** (`camera.solve` for requirements, `camera.verify` for specs): required content visible, eye level for
   pose, occlusion, separation of principals, FOV with the dimension stated.
6. **Cuts** (`continuity.check_cuts`): axis, screen direction, eyelines across every cut; declared exceptions honoured.
7. **Previs frames and animatic** (`render.reference`, `render.animatic`); sequence review with fcc-editing: geography,
   reactions, rhythm.
8. Independent review (`/fcc-wf-review`, dimensions spatial, temporal, cinematography, editing).
9. Record feasibility per unit; units → `reviewed` or `needs-correction`.

## Checks and gates
All geometry checks are deterministic (bound tools or skill validators); feasibility is PASS only with measurements.
Realism approval is judgement (owner or delegated per delegation).

## Failure routes
| Finding | Correct |
|---|---|
| Set differs from spec (duplicated door, drifting layout) | environment (fcc-production-design), then re-inspect |
| Proxy scale wrong | identity spec / proxy (fcc-casting-identity, previs) |
| Collision / reach | blocking |
| Crop, occlusion, eye level | camera parameter on the axis of the defect |
| Looks right but measures wrong (or vice versa) | treat realism and geometry as separate findings |

## Completion criteria
Every shot has a feasibility PASS with numbers or a recorded F4/F5-only result; animatic reviewed; environment approval
recorded (owner record or delegated decision); state updated.

## Carry-forward
Inspect the geometry, never trust prose. Mannequins are measuring instruments at canon scale. Realism ≠ geometric
correctness. Correct the parameter that causes the defect. Never write into the approved environment file.
