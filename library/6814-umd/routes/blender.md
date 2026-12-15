# Route: Blender (optional 3D renders and passes)

Use when: in-composition 3D cannot give the look the claim needs (real lighting, materials, camera, physics) and Blender is installed. It is an **optional upgrade**, not required. Probing must **never execute `blender`** (it opens the GUI); `tools/probe.mjs` only looks it up on PATH.

## Route contract
**(a) Still and segment.** Background render: `blender -b scene.blend -o //out/f_#### -f N` (a frame) or `-s A -e B -a` (a range). Run Blender only when the user's request needs it.
**(b) Low-fi preview.** Lower resolution percentage and samples first (a fast engine or few samples), then the full-quality render of the approved shots.
**(c) Determinism.** Fixed seeds, fixed frame range, scene saved in the project; no wall-clock drivers.
**(d) Assets.** Output image sequences or video to a new folder; record the `.blend`, models and textures with source and licence in `assets.md`. Imported or generated models arrive at arbitrary scale: size them and place them on the ground.
**(e) Source-level checks.** None; use the file-level evidence pack on the render.

## Use in a piece
- Bring renders in as footage or passes (beauty, alpha, depth) to the compositing route; use the depth pass for depth-of-field or fog.
- Match fps, resolution, colour space and camera move with the rest of the piece; render a still of the riskiest shot before the sequence.
- Keep render time inside the plan: estimate from one frame, then total.
- If a Blender MCP server is available, it can drive the live app; say so and ask before opening it on the user's machine.

## Rule
A render not opened as a contact sheet is `unverified`.
