# Rendering adapters

## Choose from observed capabilities

Treat these as workflow types, not declarations that tools are connected. Inspect available tools, installed software, and current official documentation as needed. Record tool/version, evidence date, inputs, limits, access, and results of an actual small test. Do not invent endpoints, model IDs, seeds, duration presets, or import features.

| Route | Required capability | Useful for | Dependencies |
| --- | --- | --- | --- |
| Generative clips | Actual video-generation tool | Shot variations and stylized motion | References, short-shot planning, take review, edit |
| Scene rendering | An executable scene renderer, such as an available Blender installation | Reusable geometry/rigs, controlled cameras, repeatable changes | Scene assets, animation/simulation, render resources, edit |
| 2D compositing | Layer animation, interpolation, compositing and export | Cutout, motion graphics, camera/layer movement | Separated artwork, poses, pivots, keyframes |
| Hybrid | Multiple verified routes | Matching difficult shots to suitable techniques | Consistent style/fps, conformance, compositing |
| Planning package | Text/files and optional still generation | Executable creative and production instructions | Renderer/editor still needed for moving final media |

Choose the least complex route that delivers the requested motion and consistency. A slideshow or still-image pan is insufficient for a request for full character performance; use limited animation only when it matches the brief and describe it accurately.

## Capability record

Record actual tool name, exposed provider/version, evidence date, available access, supported inputs (text, image references, start/end frames, masks, audio, scene files), measured outputs (duration, dimensions, fps, alpha, sound, format), and supported controls. Leave unsupported controls absent.

Record duration/size limits, concurrency, job polling and cancellation, retry behavior, storage expiry, and known cost/quota. Separate existing user authorization from missing access or an additional spend decision. Record requested settings and measured outputs separately.

## Common lifecycle

1. Prepare a portable shot brief: identity references, setting, principal action, emotional beat, camera, timing, start/end state, audio plan.
2. Translate only supported controls into the actual tool interface. Keep the portable brief and submitted request separately.
3. Submit within authorization. Record request/job ID and submission time before polling.
4. On uncertain timeout, inspect job status before retrying. Do not switch identities or routes to bypass restrictions.
5. Materialize outputs using the host's supported mechanism. Keep tokens and signed download URLs out of reusable project records.
6. Inspect and measure media. Conform separately if fps, duration, dimensions, color, or sound differ. Preserve originals.
7. Select/reject with reasons; update state after checks. Change a meaningful cause on retry and respect resource limits.

## Generative clips

Use established reference artwork and start frames when supported. Specify identity anchors, an achievable action, camera, environment, and final pose. Split complex scenes, time jumps, dialogue exchanges, and multiple actions at motivated edit points.

Keep references/model settings consistent without claiming guaranteed identity. Inspect faces, limbs/props, costume, proportions, spatial layout, temporal stability, unwanted cuts, and final-pose compatibility. If control is insufficient, change coverage or technique.

Use clip extension only when supported and inspect drift. Prefer reviewed editorial joins between shots. Do not assume a model can render a feature in a single request.

## Scene and 2D workflows

Verify executable/version before writing commands. Consult official version-appropriate API docs for technical implementation. Distinguish scene building, keyframes/simulation, render configuration, actual rendering, and encoding. Use a low-resolution frame-range pilot before an expensive run.

Preserve editable scenes, rigs, textures, frame ranges, caches and dependency paths. For layered 2D work define pivots, parents, holds, interpolation, easing, depth and reusable mouth/eye poses. Verify separate artwork exists; a flat reference is not automatically a rig. Require actual frame sequences or movies as render evidence.

## Audio and finishing

Discover speech, music, effects, lip-sync, editing, and inspection tools independently. Keep voice identity, pronunciation, performance, and measured recording length consistent. Choose explicit retain/replace/mix behavior for native generated sound.

Use available encoders/editors with documented syntax. Preserve an editable timeline or reproducible assembly manifest. Probe actual exports. If a tool is absent, state the missing capability and finish useful handoff artifacts that do not require it.
