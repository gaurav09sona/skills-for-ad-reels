# 3D clay scenes: three.js vs Blender headless (lessons, 2026-11-03)

Read this before you plan any 3D character or set shot.

## Pick the route
| Need | Route | Why |
|---|---|---|
| Flat or stylised 3D, fast iteration, inside an HTML scene | three.js `render(t)` | Seconds per frame, same capture pipeline. Soft shadows and AO look cheap next to path tracing. |
| Soft area light, contact shadow, DOF, "product photo" clay | Blender 5.x Cycles headless: `blender -b -P scene.py -- <args>` | Frame-exact. Metal GPU on M5: 12–20 s per 1080p frame at 64 samples + OIDN denoise. |
| Organic detail that code cannot reach (cloth folds, real faces, hand poses) | Not code. Likely image/video generation mixed in (owner hypothesis, not verified). | Five code rounds still did not match the ref's richness. |

## What worked in Blender (pure bpy, no downloads)
- Build every part from bevelled boxes and capsules. Bevel every edge: sharp edges read as cheap.
- Hands need fingers: 4 short capsules + thumb per hand, placed with a 2-bone IK for the arm.
- Colour: AgX view transform. Clay ~#DDD8D0 at albedo ~0.6, skin ~#E8C49A. Never let clay clip to white.
- Screen: capture the real UI canvas to PNG with Playwright, use it as an emission texture.
- Floor: one honest diffuse. A far-floor fade to white must use `Is Camera Ray` so it never lights or reflects into the set. Stacked AO nodes and added diffuse layers wash the shadow out.
- Camera: write the projected size checks into the script (head px, screen share) and solve, do not guess.

## Mistakes to avoid
- Measure tones from pixels on the ref and ours at the same patch. Eyeballing called a dark-grey desk "black" and overshot.
- Fixing one framing number (head size) by distance alone can break composition (head no longer overlaps the screen). Check every framing goal at once.
- A worker may view few images. Make its last view the final compare image so the end state is checked.
- Build the set from a side view first and re-render the side view every round (no mesh through mesh).

## Craft limits found
Code clay gets close on light, shadow and proportion. It stays plainer than a ref that has many small hand-made details. Plan the shot around what code does well: clean shapes, exact camera moves, real UI on screens, typography in the space.
