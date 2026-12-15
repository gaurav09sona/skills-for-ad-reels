# Camera movement, depth, and optics

Choose the subject or information the move is following or uncovering. Specify position, orientation, lens, and focus as separate controls. A controlled destination is usually easier to read than simultaneous drift in several channels.

## Movement families

| Move | Purpose and implementation | Combination and review |
|---|---|---|
| Hold / locked view | Give the drawing or lyric the full beat. Fix the camera and permit scene or character movement. | A stable view can make the next move more legible. Check for accidental animation from stabilization, parent transforms, or auto-framing. |
| Pan / tilt | Turn the camera horizontally or vertically from a fixed position. Follow a gesture or reveal a subject outside the frame. | Use the angular path and composition at both ends. A translated crop of flat art can approximate the framing. Check art overscan and follow target lead. |
| Truck / pedestal | Translate sideways or vertically. Reveal spatial separation because features at different depths move by different amounts. | Use depths and stationary world landmarks to verify motion. Moving all layers equally reads as a flat slide. |
| Dolly / push or pull | Translate toward or away from the subject. Foreground and distant features change apparent size differently. | Use for discovery, intimacy, or a meaningful reveal. Track foreground collision, edge disclosure, and whether the subject still has room to act. |
| Zoom | Change focal length or field of view at a fixed position. The projection enlarges or shrinks around its optical center. | Useful for an optical emphasis or a deliberate snap. A digital crop changes framing and effective sampling. Check resolution at the tightest frame. |
| Orbit / arc | Move around the subject and update the aim. This changes viewpoint and occlusion. | Painted reverse sides, a 3D proxy, or new drawings may be needed. In a cel-only shot, constrain the implied turn to views supported by the art. Check whether a flat object begins to look like a rigid card. |
| Whip | Rotate or translate rapidly with a clear direction to carry the eye into a new view. | Put the cut near peak motion when useful. Align the outgoing drift, exposure blur or designed smear, and the incoming direction. Hold at the destination long enough to read it. |
| Follow / dynamic camera | Choose a target such as sternum, lead hand, or landing space. Use look-ahead, a dead zone, or a damped catch-up. Treat camera height, aim, and lateral track separately. | Give the camera a reason to lag or lead. A camera glued to each pose erases the character's weight. Compare the untracked subject motion, projected motion, and the camera's settle. |
| Handheld or controlled shake | Add a low-amplitude offset tied to operator effort, environment, or impact. Separate the intentional move from the perturbation. | Use brief, coherent excursions with readable holds. Check that the target stays framed at peak deviation and that type remains legible. |

## 2.5D multiplane parallax

Place the far background, middle set, character and contact plane, and foreground on separate depths. When using a simple 2D approximation, derive every layer offset from one camera curve. Keep layer factors meaningful, with nearer elements responding more strongly to a translation.

With a pinhole camera, projected coordinates in camera space satisfy `u = cx + f X/Z`, `v = cy - f Y/Z`. Here `Z > 0`, `f` is focal length in pixels, and `(cx, cy)` is the image center. Project depth planes or adjust camera-relative scale and translation consistently. When estimating from horizontal field of view, `f = (width / 2) / tan(hFOV / 2)`.

Check an extreme frame before building a long move. Pad or extend edges and hidden areas that will be revealed. Register the feet and ground mark in the same world location. Give cast shadows their receiving plane, keep foreground occlusion coherent, and avoid moving the figure's ground point by scaling around the canvas center. A larger angle change can call for painted side layers, a set projection, or a new cel.

Use `multiplane-animation` for the spatial build when the move needs reconstructed regions, separate oriented cards, or depth-aware compositing. Share the camera path, lens, size target, and focus intent so the set can be tested at the planned extremes.

For a **parallax + lighting** combination, choose the scene position of the light, synchronize its apparent floor pool with the floor projection, and keep the actor grade or beam response consistent with that light. Review the moving shot with an exaggerated depth pass, then restore the intended separation.

## Lens and focus

| Control | What changes and how to apply it | Review |
|---|---|---|
| Focal length and framing | At fixed camera position, changing focal length changes coverage and angular magnification. Camera position changes the perspective relationships. To keep subject size roughly constant during an axial move, hold `f / Z_subject` approximately constant. | Compare a foreground or background landmark against the subject's screen size. Label a digital push honestly. A crop or scale of one flattened image has no depth-dependent change. |
| Depth of field | Establish the plane the viewer should read and choose how much detail remains at other depths. A 2.5D composite can blur depth groups, with masks for occluding elements. A physical renderer can use aperture and focus distance. | Keep the face, main hand, or lyric on the chosen plane readable. Inspect the blurred edges on light and dark mattes. Use premultiplied filtering or an equivalent alpha-safe approach where the effect creates colored edge fringes. |
| Rack focus | Move the focus target from one subject or depth to another. Hold framing steady when isolating the demonstration. Time the arrival at sharp focus to the desired reveal. During a dolly with focus held on the performer, track the camera-relative distance to that performer. | The old target leads and the new target is identifiable when the rack settles. Scrub the mid-rack frame for obscured silhouettes or both subjects competing too long. |
| Motion blur | Blur according to intended screen direction and exposure, or use a short designed blur for stepped animation. Keep static type and chosen held drawings out of camera-relative blur when appropriate. | Check the first readable frame after the move. Excessive blur can hide either the incoming gesture or a precise hold. |
