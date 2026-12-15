# Route: Lottie (asset route)

Use when: a vector loop or icon animation already exists as a Lottie (Bodymovin) file and the piece needs it. Lottie is an **asset**, not a primary authoring route; it is a poor fit for text-driven kinetic type.

## Route contract
**(a) Still and segment.** Render the Lottie inside the host renderer (for Remotion, `@remotion/lottie`) and grab a still or segment there; judge the host's output, not the original editor's preview.
**(b) Low-fi preview.** Part of the host's low-fi render.
**(c) Determinism.** Drive playback from the host's frame, not from wall-clock time.
**(d) Assets.** Record the file in `assets.md` with source and rights. Raster images embed as base64 and inflate size.
**(e) Source-level checks.** None. Use a contact sheet of the host render.

## Known limits (verify against the player in use)
Most After Effects effects and layer styles are dropped; 3D layers, cameras, lights and adjustment layers are usually unsupported; audio does not export; expressions depend on the exporter (bake to keyframes first); shape morphing needs equal vertex counts; nested trim paths can behave unpredictably; text support varies by runtime. Players differ, so **look at the frames in the player that will render the piece**.

## Rule
A Lottie that was not frame-checked in the target renderer is `unverified` and must not be used for a hero moment.
