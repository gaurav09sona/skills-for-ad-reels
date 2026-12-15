---
name: rigged-3d-character
license: MIT
description: Create rigged, animated 3D characters from a description or reference, with a packed Blender project, animated GLB, and interactive Three.js viewer. Use for new mechas, creatures, humanoids, or other articulated characters, and when turning an existing character model into these deliverables. Not for static props or isolated viewer styling.
---

# Rigged 3D Character

Use the user's character description or supplied reference as the brief. These instructions are model-agnostic; map capabilities to the tools actually available in the host assistant. Reading this skill does not grant tool access, authorize spending, or authorize publication. If a required capability is unavailable, explain the missing capability and complete the feasible work without claiming unavailable operations were performed. This is the reusable concept-to-rigged-character workflow used for the mecha projects. Complete the process autonomously, making sensible creative and technical decisions rather than asking the user to choose routine options. Follow explicit scope, tool, budget, and delivery changes in the current request.

For an existing model, preserve its design and start at inspection and rigging; do not regenerate it unnecessarily. For an existing project, integrate into that project and preserve unrelated characters and features.

## Creative direction

- Expand the description into a coherent design, choosing a suitable style, palette, materials, proportions, and details.
- Generate an original reference using an available image-generation tool unless a supplied reference already fulfills that role. The original workflow used OpenAI image generation; another accessible provider can fulfill the same role. Include any separately billed image generation in the user's budget.
- Make the character readable in 3D, with separation between limbs, equipment, and accessories. Choose a reference pose that exposes joints and avoids fused or occluded anatomy.

## 3D asset and budget

- Prefer Tripo to generate the textured model from the reference, or an alternative selected by the user. Use an available API, CLI, connector, or provider skill and its current documented workflow; do not hard-code obsolete model versions or API parameters.
- The suggested spending cap inherited from the original prompt is **US$1 total per character**, including paid image generation, model generation, retopology, retries, and premium options. A cap is not authorization: establish the user's paid-operation authorization before submitting a paid job, and honor a different current user budget. This cap is a constraint, not a claim that current providers can complete the workflow for US$1. Check current costs and available credit balance before paid operations, track cumulative spending, and never exceed the cap. A failed job is not permission for an unbounded retry. If the remaining budget cannot cover the next necessary operation, continue useful local work and report the specific blocker.
- Perform suitable retopology, inspect UVs, and preserve textures. Keep the original generated assets and provider receipts; make preparation reproducible with saved scripts, parameters, and seeds where available.
- Prepare a portable Blender file with packed textures, organized objects, sensible scale, and clearly named bones. Avoid baking machine-specific absolute paths into required dependencies.

## Rigging

- Inspect the source from front, side, and back before designing the rig. Place pivots at the actual joints and visible mechanical couplings; fit the rig to the anatomy rather than forcing a humanoid template onto every character.
- Assign geometry according to actual body parts. Do not rely solely on broad spatial cutoffs that can attach leg geometry to an arm or split a continuous armor plate across unrelated bones.
- Use rigid bindings for hard armor and suitable deformation weights for flexible surfaces. Preserve complete shields, claws, weapons, and other rigid components unless their design calls for articulation.
- Check every limb and appendage independently: raising an arm must not move thighs, torso panels, or unrelated accessories. Inspect the visible head as well as the limbs.
- Keep connected joints attached throughout motion. Use rotations at articulated hinges; do not translate a child away from its parent to fake reach or recoil. Model genuinely telescoping mechanisms explicitly when the design requires them.

## Animation

- Create idle, activation, running, one-knee firing, and backflip motions, adapting or replacing them when the anatomy or character concept makes them inappropriate. Include relevant attacks for the character's weapons or appendages.
- Make an attack visibly read as an attack: anticipation, fast extension or swing, a clear impact/follow-through, and a slower recovery. Moving into a mildly different pose is insufficient.
- Coordinate the torso with the limbs: coil or counter-rotate in anticipation, turn/lean into the hit, and recover with the arms or tail. Maintain planted feet where the motion calls for a grounded strike.
- Measure meaningful weapon-tip or claw travel relative to the character's scale. Do not use one mecha's fixed metre thresholds for every character.
- Check foot contact, joint separation, armor/body intersections, loop transitions, and takeoff/landing. Inspect rotations through fast reversals and inversion; solver branch changes and rotation interpolation can cause snapping even with matching endpoints.
- Compare loop endpoints and nearby frames, and assert continuity rather than merely printing errors. Sample between keyframes for floor penetration or interpolation problems. Ground corrections must not leave a supposedly planted boot floating.
- Bake animation into ordinary skeletal tracks in the exported GLB so the result works outside Blender. Keep any intentional root motion explicit and documented.

## Interactive viewer

- Build or extend a polished Three.js viewer with appropriate lighting, shadows, materials, and responsive framing.
- Include animation selection, pause/play, camera reset, orbit/zoom, wireframe, skeleton inspection, and model download.
- Add synchronized firing effects where appropriate. Locate the actual muzzle and verify the exported forward axis; align recoil, flash, and projectiles with the weapon.
- Keep the character visible throughout every motion on desktop and mobile. Use swept motion bounds for long appendages or acrobatics rather than fitting only the rest pose.

## Verification and delivery

- Inspect the actual animated result in a browser. Review wind-up, impact, recovery, and transitions from useful angles; static screenshots and numerical checks alone do not establish animation quality.
- Fix visible binding, deformation, contact, framing, and rendering problems before delivery. Validate the GLB, run the production build, and check the browser console and controls.
- Deliver the Blender file, animated GLB, textures, viewer source, reproducible scripts, and a project README. Document costs, provenance, validation results, and remaining limitations honestly, including any articulation represented only by a rigid part.
- Publish or create a repository only when the user requests or has authorized it. Use the requested account, repository, and visibility. If repository creation is authorized without a visibility choice, default to private. For an existing project, use its repository and authorized delivery workflow. Verify visibility and uploaded commit after publishing; repository privacy and hosting privacy are separate settings.
- Open the finished viewer using the available preview/browser capability and provide repository and artifact links. If deployment is authorized, verify the deployed asset version, not only the local build.

Continue until the requested deliverables are complete. Ask for input only when missing credentials, an unavoidable permission requirement, an essential ambiguity, or the spending cap prevents further progress; complete independent authorized work first.
