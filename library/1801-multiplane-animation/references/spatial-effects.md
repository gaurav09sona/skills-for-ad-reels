# Spatial effects and combinations

Design the set so the main gesture remains readable before adding an effect. Effects become spatial when their anchors, visibility, scale, or lighting respond to the scene and its camera.

| Technique | Purpose and implementation | Failure and verification |
|---|---|---|
| **Spatial typography** | Give a word or graphic a place in the set. Orient it as a true card, mount it to a wall or floor, or use a view-facing label. Key its timing against the phrase, focal action, or supplied lyric. Keep ordinary caption and subtitle controls in screen space. | A visible glyph can still be unreadable under foreshortening, blur, or occlusion. Check at output size after projection. Separate a reading hold from a decorative statement. |
| **Depth of field** | Choose a sharp target and an optical or depth-group blur. If the camera travels, adjust focus to maintain the intended distance or perform a deliberate rack. Recombine filtered color and alpha consistently with the depth stack. | Applying blur after flattening can smear sharp edges and put the wrong side of a silhouette in focus. Test bright and dark frames, and make sure the attention transfer is the intended one. |
| **Spatial particles** | Emit from a useful world point, layer, or volume. Store position, velocity, lifetime, sprite orientation, and the cue on a shared clock. Project scale by distance. Use depth and transparency to determine which particles pass in front of or behind the subject. | Full-screen particles with uniform scale read as a screen overlay. Near particles may obscure the face or flicker near the camera. Check depth, density, reset behavior at loops, and peak coverage. |
| **2.5D lighting** | Choose a world light or a deliberately graphic cue. Respond with coordinated scene color, a character grade or rim, and a receiving plane for the shadow or pool. Use reliable normals or masks where available. A hand-designed relight pass can support a flat cel. | A pool, shadow, and bright pose moving separately can break contact. Scrub simultaneous camera and light changes. Judge whether the stylized grades suggest one source, and check translucent edges and spill. |

## Combined scene recipes

| Combination | Assign responsibilities | Review |
|---|---|---|
| **3D cards + Panel Relay** | Pose-transition direction sets when to hand off the focal panel. Spatial layout sets the places, orientations, overlaps, and depth of the panels. Camera direction protects the active reading area. | Inspect the intermediate turn and settle. The incoming panel gains focus through front-facing orientation, depth, or contrast. |
| **Fly-through + Lighting Cue** | The shot determines the approach and arrival. The set establishes the gateways and where the final light lives. The pose timing decides when the performer rises or lands. | Scrub every gate crossing. The light travels coherently with the set, and the performer lands on the intended receiving surface. |
| **Depth map + foreground graphic** | Use a smooth depth warp for the middle set and a discrete foreground plane for the occluder. Paint behind the foreground where the two approaches create different reveals. | Test both edges for tearing and confirm that the new geometry covers real holes rather than obscuring the main gesture. |
| **Spatial typography + Beat Pop** | Use the key word and cue from transition timing. Set its depth, angle, and visibility as part of the space. | Check the reading time and protect the face. A large typography accent benefits from a clear, separate pose hold. |

## Review at delivery size

Run a flat-color layer pass, a depth or matte check where the method needs it, and the styled composite. Verify camera extremes, pivots, relative displacement, and occlusion crossings first. Then evaluate focal hierarchy, temporal drift, and the timing of the clearest action or lyric frame. Check the encoded preview for frame cadence, aspect ratio, transparent fringes, and a readable end state.
