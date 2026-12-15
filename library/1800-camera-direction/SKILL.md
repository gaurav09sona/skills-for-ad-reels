---
name: camera-direction
description: Direct and review cinematic camera work for Japanese animation, Vocaloid MVs, and other illustrated music videos. Use for shot size and angle, composition, dynamic camera movement, 2.5D multiplane parallax, lens and focus, camera timing, coverage, and shot continuity.
---

# Camera Direction

Treat every shot as a decision about what the viewer notices, when they notice it, and where they feel located in the scene. Choose framing and staging that express the action or lyric. Use motion, focus, and edits where they improve that read.

## Plan from the material

1. Identify the focal action, emotional distance, duration, and output aspect ratio. Check the actual available art for view angle, crop margin, separated parts, depth layers, and face or hand detail. For an MV, use the supplied recording or cue sheet to identify pickups, vocal onsets, accents, and holds.
2. Choose the clearest essential view. Place the dominant shape and leave room for the next gesture, gaze, caption, or travel. Block on the actual canvas. Decide whether the end of the shot reveals space, lands on a reaction, or hands attention to the next cut.
3. Choose the motion channels. Solve position and aim separately from focal length, focus, and subject motion. Use a hold when the art already expresses the beat. Plan the first readable frame after a fast move. A large view change can call for a new drawing or a projected set with hidden areas painted in.
4. Preview for continuity at the intended frame rate. Scrub cut boundaries and motion extremes. Check subject landmarks, directional movement, depth layering, face and lyric readability, and source-art coverage. Update the weakest staging or camera choice before polishing effects.

## Route by the shot's problem

| Decision | Reference |
|---|---|
| Shot size, camera height and angle, composition, axis, and coverage | [Framing and continuity](references/framing-and-continuity.md) |
| Camera movement, follow and whip moves, 2.5D parallax, lens and focus | [Movement, depth, and optics](references/movement-depth-and-optics.md) |
| Audio and action timing, layer handoff, combined effects, and delivery checks | [Timing and review](references/timing-and-review.md) |
| Film, animation, and music video production context | [Sources and applications](references/research.md) |

Record only the controls the shot needs. A useful handoff names the shot's point of attention, source drawing, framing and camera state at entry and exit, action or music cues, change of drawing, layer depths, focus target, and outgoing screen direction. Add coordinates or frame numbers when the result depends on them.

## Coordinate responsibilities

| Skill | Owns | Shared handoff |
|---|---|---|
| `limited-animation` | Drawing plan, substitutions and held exposures, silhouette consistency, alpha, and cel registration | Art IDs, exposure times, source margins, and source-space landmarks |
| `pose-transition-direction` | Gesture anticipation, pose swap, contact and recoil, localized follow-through, and front-layer motifs or masks | Pose swap and impact frames, subject path, smear direction, and visibility needs |
| `camera-direction` | Viewpoint, shot size, crop, lens and focus, camera projection, and edit continuity | Camera and focus curves, projected landmarks, and the planned cut |
| `multiplane-animation` | Set depth, artwork and proxies in world space, occlusion, clean plates, and spatial light | World anchors, floor and shadow receivers, visible seams, and tested camera travel limits |
| `animation-vfx-direction` | Effect shapes, compositing passes, and accents cued to the action or edit | Projected anchors, protected face and lyric regions, screen direction, and cut handles |
| `typography-direction` | Reading and lyric timing, type placement and motion, and stable caption tracks | Safe crop, focus and readability limits, projected anchors for spatial lettering |

Use one camera transform. For example, the pose editor defines the jump and its ground contact. The camera follows that path with its own timing, while cast shadows and layer motion share the projected scene. In a combined wipe or smear, designate which layer covers the swap and which movement supplies the visual direction.

Work in the user's available compositor, editor, or engine. When providing a preview, state the shot decisions and where the source art's viewing angle or edge coverage shaped the result.
