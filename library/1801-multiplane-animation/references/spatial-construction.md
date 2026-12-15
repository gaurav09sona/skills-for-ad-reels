# Spatial construction

Build the scene in the coordinate system used by the compositor. Record the ground, camera near plane, image-plane size, and units. An artwork's pivot, projected extent, and viewing range matter more than an arbitrary layer count.

## Layers, composition, and movement

| Technique | Purpose and implementation | Failure and verification |
|---|---|---|
| **Multiplane layering** | Separate the far set, middle stage, actor and its supporting surface, and foreground accents where the camera or occlusion needs them. Define distance and a world anchor for each layer. Preserve depth separation when adjusting framing. | Moving every layer together flattens the set. Test two depths at the planned camera extremes. Inspect handles, gutters, and gaps behind foreground props. |
| **Depth-based parallax** | Turn camera translation into depth-dependent projection. For a pinhole camera, `u=cx+f X/Z`, `v=cy-f Y/Z`. Under a lateral move with fixed aim, closer layers shift more on screen. For a flat approximation, drive all offsets from one shared curve with depth-derived amounts. | Check near/far ratios with a bench move and stationary markers. Offsets chosen per layer can break the floor contact, drift during a hold, or invert motion. |
| **3D layer compositing** | Place art cards, masks, shadows, and textures with common camera coordinates and consistent transforms. Draw opaque geometry and use a compatible depth strategy for translucent edges. Keep alpha semantics consistent. | An ordering change at overlapping plane centers can flicker. Compare at overlap boundaries, use a depth buffer or split intersecting surfaces where needed, and inspect soft edges for halos. |
| **Spatial composition** | Decide what the viewer reads at each depth. Give the subject space for its next gesture, with depth cues such as scale gradients, a ground grid, overlap, aerial perspective, or light. | Busy foreground elements can hide the beat and collapse reading order. Preview at thumbnail size and at the framing extremes. |
| **Billboard animation** | Attach an upright or screen-facing plane to a 3D anchor. Choose screen-aligned orientation when you want parallel graphics, view-facing orientation when it should turn toward the camera, or upright yaw-only orientation to retain the ground axis. Update the facing at the same sample time as the camera. | A wide orbit can expose the implied flatness of a character. An upright billboard can become unstable near a vertical camera view. Test the operational angle range, self-intersections, foot contact, and whether the intended side view needs a second drawing. |
| **Camera fly-through** | Plan a corridor of viewable layers and an arrival view. Use world-space paths, safe distances from solid cards, and clipping or a near-plane exit. Add foreground edges that pass the camera at the intended beats. | A full rectangle can unexpectedly fill the viewport, disappear at the near plane, or disclose its blank reverse. Scrub every pass-through, inspect front/back textures and geometry thickness, and leave clear framing at the destination. |
| **Layer occlusion** | Use shared depth, an explicit mask in the relevant coordinate system, or a split of crossing geometry. Decide who covers whom at the entry, overlap, and exit of the action. | A card-wide sorting key can fail on overlapping or intersecting transparent planes. Review the depth and matte independently and check what remains readable at the briefest overlap. |
| **Perspective transformation** | Project planar corners and interpolate with a projective map. Match a floor or wall's axes and vanishing directions before texturing it. Homography handles one plane. Use another plane, mesh, or new view for nonplanar features. | A stretched corner-pin on a curved prop can shear the art. Use a grid texture and readable markers at extremes. Confirm that near-edge, edge-on, and back-facing states are handled. |
| **3D card animation** | Give a card a pivot, local orientation, front texture, and optional readable back. Animate yaw, pitch, roll, depth, and timing according to the cue. Add receiving shadows or depth spacing when several cards relay attention. | A texture can mirror text on the back or vanish near edge-on. Check the selected culling rule, turn direction, and who covers whom at the handoff. Hold the selected card long enough for its visual cue. |

## Choose the scene representation

| Asset | Starting representation | Expand when |
|---|---|---|
| Existing front-facing character | Upright billboard anchored at the support point | A pronounced view change or self-occlusion calls for angle-specific art, separated parts, or a proxy. |
| Painted wall, floor, or sign | Fixed textured plane with measured corners | The camera exposes visible thickness, a reverse, or curvature. |
| Curved scenic element | Low-poly projection proxy or layered strips | A visible orbit needs a continuous surface and newly visible textures. |
| Far landscape | A wide plate or several atmospheric layers | Camera translation reveals intermediate depth or a hidden horizon. |

If several effects share space, choose one camera transform and one depth convention. Evaluate both the foreground reveal and the protected subject gesture. Keep enough painted continuation behind the frame edge and behind the occluder for the whole intended shot.
