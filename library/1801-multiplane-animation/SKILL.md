---
name: multiplane-animation
description: Design, build, and review 2.5D worlds for Japanese animation and Vocaloid MVs. Use for multiplane sets, depth-based parallax, projected 2D art, 3D cards and billboards, fly-throughs, spatial type and particles, occlusion, clean plates, depth maps, spatial focus, and 2.5D lighting.
---

# Multiplane Animation

Build a space that serves the performance or lyric. Place flat artwork, characters, scenery, and graphics at purposeful depths and orientations. Decide what the camera can reveal, what can pass behind what, and what shares the same floor or light. Treat parallax as one cue within the scene.

## Block a space before polishing

1. Pick the spatial idea and dominant read. Review the actual art, output aspect ratio, camera envelope, focal action, and soundtrack or cue list if supplied. Identify where a move will expose hidden pixels, reverse sides, cropped edges, or new perspective.
2. Choose the simplest useful representation per element. Use a fixed plane, upright billboard, two-sided card, floor plane, depth-conditioned surface, camera-projected proxy, or true geometry as the shot requires. Place the actor and support in common world coordinates. Build hidden areas and margin for the states the camera actually reaches.
3. Assign depth, parent, pivot, orientation, alpha, occlusion, and light response. Choose a primary foreground–background relationship, a readable action zone, and a clear receiving surface for contact and shadows. Put diegetic type and world particles on their own planes. Share the camera transform across passes.
4. Block the shot with flat layer colors, then test both extrema and every intended reveal. Compare the screen motion of near and far landmarks. Watch occlusion crossings, the near plane, floor contact, defects exposed by disocclusion, and focus clarity. Correct registration, missing art, or ordering before adding lighting and detail.

## Choose the relevant guide

| Decision | Read |
|---|---|
| Layer separation in space, parallax, perspective, occlusion, card orientation, and fly-through | [Spatial construction](references/spatial-construction.md) |
| Extracting layers, rebuilding a background, and animating from depth | [Image separation and depth](references/image-separation-and-depth.md) |
| Lighting, focus, spatial typography, particles, and combined shots | [Spatial effects and combinations](references/spatial-effects.md) |
| Research from animation, film, Vocaloid, and compositing | [Production sources](references/research.md) |

Use the project's available renderer, compositor, or editor. Let the shot determine the coordinates, spacing, and timing. For handoff, record each layer's source and world anchor, representation and depth, visibility and material, and the camera range over which it was tested. Include the planned clean plate or proxy where the move depends on it.

## Coordinate with the other skills

| Skill | Owns | Handoff to the spatial scene |
|---|---|---|
| `limited-animation` | Cel creation, pose IDs, exposure, alpha and registration | Source crop, pivot, hold and change times, and protected character details |
| `pose-transition-direction` | Acting, support changes, recoil, and graphic handoffs such as panel relay or smear | Subject path and contact time, pose cues, visible gesture and mask requirements |
| `camera-direction` | Viewpoint, camera path, focal length and target, shot timing, and cut continuity | Camera and focus curves, frame and shot bounds, and intended screen direction |
| `multiplane-animation` | Scene planes, proxies, clean surfaces, depth and orientation, inter-layer occlusion and spatial effects | World positions and light/shadow response, disocclusion coverage, projection and alpha checks |
| `animation-vfx-direction` | Effect appearance, emission and timing, screen-space effects, and optical accents | Shared receiver mattes, projected anchors, layer occlusion and effect visibility across the shot |
| `typography-direction` | Language, composition, timing, legibility, and readable type textures | Surface orientation, camera limits, face and sign occlusion, and separate caption tracks |

Preserve the authored action and camera decisions. For example, build the floor and card geometry around the approved camera path. If a requested move exposes unsupported sides or unpainted areas, adjust the depth representation, request more art where useful, or propose a smaller move. Check the same cast-shadow root and support point in the camera at the first and last usable frames.
