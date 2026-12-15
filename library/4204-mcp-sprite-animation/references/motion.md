# Motion and frame-selection guidance

## Looping walk or run

Describe the complete gait, not just “make it move”: alternating feet, contact/pass/lift phases, opposite arms, controlled body bob, and plausible tail or accessory follow-through. Keep the same view, scale, palette, and full-body canvas. For a game-controlled character, prefer walking in place and let gameplay code move the root.

A usable **cycle** returns to the same limb phase after both feet have stepped. The first and last selected images need not be duplicates; the transition from the last displayed pose back to the first must be plausible at the chosen cadence. Do not include both copies of the same endpoint and accidentally add a pause.

Look for a coherent interior interval after any initial settling and before the model stops. Compare candidate starts and ends by the near/far leg order, arms, head height, and tail shape. A visually similar torso can conceal the wrong limb phase. Select new source indices for every video.

Useful prompt shape:

> Animate the exact reference character in a repeating walking-in-place cycle facing right. Show both alternating steps: each foot lifts, swings forward, plants, and pushes back; the opposite arm swings naturally. Subtle body bob and gentle tail follow-through. Preserve the face, proportions, palette, and pixel-art appearance. Fixed camera and scale; full body remains visible. No running, jumping, turning, scenery, text, or camera movement. Use a plain uniform background suitable for removal.

Only include a tail when the character has one. Do not promise transparent video; inspect the encoded output. A black-background MP4 can still be a useful source for transparent PNG sprites.

## One-shot actions

For jumping, attacking, climbing, or landing, map the action to anticipation, contact/release, travel, impact, and recovery. Select the necessary readable poses rather than forcing a cyclic gait. Keep a planted hand or foot fixed until its release. Do not add a loop unless requested. Package with `--no-loop` and preserve deliberate holds in the timing data.

## Registration and gameplay

The source camera may drift or the character may change size. A shared canvas preserves alignment that exists; it does not fix bad source registration. If correction is needed, measure a shared root and describe the adjustment before applying it. Never independently crop to each silhouette and call the results aligned.

Image-space limb contacts are not collision logic. Animation events, hitboxes, root motion, floor placement, and transition timing need engine-specific integration. Mark the shared pivot as an estimate until tested in the game.

## Pixel-art limitations

Generated video often has interpolated shading, inconsistent pixel clusters, and small shape changes. Nearest-neighbor downscaling keeps resizing crisp but does not turn it into hand-authored pixel art. Provide native frames for cleanup. If strict pixel consistency is required, fix a small selected frame set rather than regenerating a long video and assuming it will be exact.
