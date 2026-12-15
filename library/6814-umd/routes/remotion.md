# Route: Remotion (default for generated motion graphics)

Use when: the piece is built as code (type, shapes, UI, data, 2D and in-composition 3D). Verify every API below against the **installed** Remotion version before relying on it; examples from different releases do not mix. Check the current licence terms (tutorials say free for individuals, non-profits and very small companies; larger companies need a company licence; unverified here).

## Route contract
**(a) Still and segment.** A still: `npx remotion still <entry> <CompositionId> out/f.png --frame=N`. A segment: `npx remotion render <entry> <CompositionId> out/seg.mp4 --frames=A-B`. Contact sheets run on the rendered segment with `tools/contact-sheet.mjs`.
**(b) Low-fi full preview.** Render the whole composition small and fast first, for example `--scale=0.5` with a higher CRF, to a **new path**; keep it as the safe deliverable, then polish copies.
**(c) Determinism.** Everything is a function of `useCurrentFrame()`. No CSS animation or transition, no Tailwind `animate-` or `transition` classes, no timers, no unseeded randomness (use `random('seed')`). Run `tools/lint-determinism.mjs` before any render; it is Tier 0.
**(d) Assets.** Put files in `public/` and reference with `staticFile()`; use `<Img>` and `<OffthreadVideo>`. Load fonts with `@remotion/google-fonts` or a local `loadFont`, hold the render until they are ready (`delayRender`/`continueRender` with a bounded timeout), then **open a still to confirm it is not a fallback font**.
**(e) Source-level checks supported.** Determinism lint (yes), curve audit from `style.json` and `score.json` (yes, if tokens live in code), text boxes per frame (see below), spring settle via `measureSpring`.

## Motion in frames
- Animate with `interpolate()` and `spring()`; convert seconds with `round(seconds * fps)` at the one composition fps.
- The default spring (damping 10) bounces. Choose tokens from [motion tokens](../references/motion-tokens.md), record `measureSpring({fps, config})` settle frames in `style.json`, and use `overshootClamping` when no bounce is wanted.
- Easing: `Easing.bezier(...)` or tokens; avoid linear except constant-rate motion.
- Layer with `<AbsoluteFill>`, `<Sequence>` (local frames; remember nested offsets) and `@remotion/transitions` `TransitionSeries` for scene changes (transitions overlap and shorten the timeline; overlays do not).
- Motion blur: the `motion-blur.tsx` recipe (only on fast frames, keeps flat colours exact) or `@remotion/motion-blur`; budget the render time.
- Register every composition in `Root.tsx`; a built component missing its `<Composition>` entry is a common bug.

## Transitions in Remotion
**Start from a tested recipe** when one fits: [recipes](../library/recipes/README.md) (push through type, numeral carry, caret, object wipe, masked lines, hinged 3D panels, camera into card, iris, surface to ground, real motion blur, and a lit 3D **studio**). Copy the file and `kit.tsx`, then give it your own scenes.
Plan joins from [transitions](../references/transitions.md). `TransitionSeries` with `fade`, `slide` or `wipe` gives only stock joins; build real handoffs yourself from frame-driven values: a 3D camera that passes through type or an object, a shape or numeral that scales until it is the next ground, an object wipe with a matte, a zoom punch with `@remotion/motion-blur`, a mask path animated with `interpolate`. Keep the incoming scene mounted under the outgoing one for the overlap, and verify the join with a contact sheet at the frames around it. Community catalogues (for example Remocn, MIT) show what is possible; their shader and canvas effects can need experimental browser flags, so check before depending on them.

## In-composition 3D (default 3D route)
- Use `@remotion/three` (React Three Fiber): put the scene inside `<ThreeCanvas>` with explicit `width` and `height` from `useVideoConfig()`. Drive **every** animated value (object motion, camera, light) from `useCurrentFrame()`; never use R3F's `useFrame` clock, which is wall-clock.
- Load models and textures through `staticFile()` and wait for readiness with `delayRender` (bounded). Keep scenes light: render time grows quickly with geometry, shadows and post effects.
- Blend with 2D by layering `<AbsoluteFill>` DOM text over or under the canvas, or by placing text planes inside the scene (see [composition](../references/composition.md)). The 3D scene's camera move can be the transition.
- Fallback when 3D is not worth it: layered planes with CSS-less, frame-driven parallax (2.5D).
- 3D look limits: web rendering gives limited materials and lighting. For a richer look, import pre-rendered footage or textures (Blender route).

## Text boxes per frame (confirmed in the dogfood run)
Copy `box-probe.tsx` from the [recipes](../library/recipes/README.md), put one `<BoxProbe />` last in the composition, and mark text with `data-umd-text="<id>"` (`hero:<id>` for the hero). It measures the letters, not the line box, and skips text that is masked or inside motion blur. Render with `--log=verbose`, then `node tools/collect-boxes.mjs render.log --out boxes.json --safe reels --min-height 2` and put `boxes.json` in the project; `tools/report.mjs` runs `analyze-boxes` on it. Measure after a paint, not in a layout effect: the first layout is parked off-screen. A 3D object is not DOM; give it a `hero:` marker rectangle.

## Checks that always work
`tools/lint-determinism.mjs`, `tools/curve-audit.mjs`, then on the rendered file `tools/contact-sheet.mjs`, `tools/motion-energy.mjs`, `tools/deliver-check.mjs`.

## Final encode
Render the delivery file to a new path (H.264 `yuv420p`, CRF about 18 as a start), then `tools/deliver-check.mjs` it. Never overwrite the last good file.
