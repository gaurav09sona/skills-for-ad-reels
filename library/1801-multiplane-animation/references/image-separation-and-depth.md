# Image separation and depth

Inspect the input before choosing a process. Layered art and a clean set are better sources than a flattened image when both are available. A single image provides cues about relative depth, with uncertainty around thin edges, reflections, and surfaces hidden from view.

## Workflow choices

| Technique | Purpose, implementation, and combination | Failure and verification |
|---|---|---|
| **Layer decomposition** | Identify the moving and occluding regions, including character, hair, held props, foreground, and background. Extract or paint mattes, preserve transparency through hair and soft edges, and retain original placement with offsets or transforms. Label cast shadows and attached details separately when they need different depth or motion. | Foreground color baked into partly transparent edges becomes a fringe over a new background. Test on bright and dark backgrounds. Recompose the reference framing with the separated layers and compare the silhouette, edge colors, landmarks, and overlap. |
| **Background reconstruction** | Define the reveal envelope before removing the foreground. Paint or inpaint behind it, extending known lines, patterns, and gradients across the mask. Use a clean reference plate when available. Expand the removal area over mixed edge pixels or baked shadows. Keep the reconstruction on the receiving layer. | A second outline, broken line, or reversed texture can stay hidden in the starting frame and jump into view later. Scrub the farthest reveal and both directions of travel. Compare foreground-on and foreground-off composites. |
| **Depth map animation** | Use authored or estimated depth with known near/far convention. Anchor a few reference distances, align the map to the color plate, and use it to reproject pixels, warp a mesh, or split a small displacement into overlapping depth bands. Combine it with deeper background layers or reconstructed pixels where the viewpoint changes. | Stretching near depth edges creates bands, tearing, or holes. Look for clipped values, outlines with the wrong depth, unstable hair, and false layers on shiny or transparent surfaces. Inspect a depth visualization and a reversed camera move, and prefer layered disocclusion repair over filling new areas with warped foreground. |

## Choose between layers, depth warp, and geometry

- For a small lateral move, manually separated layers with painted overlap often provide clean controls and stable edges.
- For continuous motion within a surface, a depth-conditioned warp, depth mesh, or soft layering can add gradation. Keep the original art frame as a reconstruction reference. Test depth reversal on a near foreground and a far background.
- For a viewpoint that crosses a solid plane, reveals a new side, or traverses a room, build a proxy or paint the missing view. A depth map retains the viewpoint information it was made from.
- When a foreground object hides part of the character in the source, reconstruct the revealed region on the character cel at the same angle, keep that region covered through the move, or shorten the move to fit the available drawing.

## Validate the reveal

1. Reassemble the input view and toggle individual layers. Verify that no intended pixels disappear and that floor anchors and props align.
2. Inspect a colorized depth map or layer-ID pass. Confirm near and far order, boundaries, moving regions, and the depth of partially transparent pixels.
3. Move the camera to both extremes and to the moment of closest foreground overlap. For a complex move, accumulate the visible unpainted pixels from sampled views into a mask for each layer. Include the sampling margin around antialiased edges. Use those masks to scope the paint and check texture or line continuity at delivery size.
4. Choose where creative repair is acceptable. Record whether the background was painted, inpainted, copied from a clean source, or synthesized, and how the pose or cut conceals any remaining limitation.

An authored depth demonstration can start with a clean scenic plate and known depth. For a flattened source, validate the estimates, extracted alpha, and reconstructed surfaces separately. [Research background](research.md)
