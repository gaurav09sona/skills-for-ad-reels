---
name: web-3d-animation
description: Build 3D scenes and animations on websites — Three.js / React Three Fiber, GLTF assets, shaders, scroll-bound camera moves, and the performance/fallback discipline WebGL demands. Use for 3D hero sections, product configurators, data visualizations in 3D, and immersive scroll pieces. 2D motion belongs to web-animation.
---

# Web 3D Animation

## Purpose
3D on the web is a different contract from 2D: you own a render loop, a GPU budget, and multi-megabyte assets, on hardware you don't control. Done with discipline it's the most distinctive thing a site can do; done casually it's a fan-spinning, battery-eating hero image. The skill is scene craft *plus* ruthless budget management.

## Workflow
1. **Justify 3D before building it**: it earns its cost when the content is inherently spatial (product you rotate, data with three real axes, a world to explore) or when distinctiveness is the explicit goal. A 3D blob behind text is usually `animation/web-animation` work wearing a GPU.
2. **Stack selection**:
   - **Three.js** — the base layer everywhere.
   - **React Three Fiber (R3F) + drei** — the default in React apps: declarative scene graph, hooks into app state, drei's helpers (cameras, controls, loaders, `ScrollControls`) replace boilerplate.
   - **Raw WebGL/WebGPU shaders** — only for effects Three's materials can't express; budget real time for it.
   - **Spline / model viewers** — when a designer-authored scene beats hand-built (fastest path to "premium 3D hero").
3. **Assets are the real work**: GLTF/GLB only; compress geometry (Draco/meshopt) and textures (KTX2/basis); budget total scene ≤ a few MB; load behind an intentional loading state (drei `useProgress`), lazy-load the 3D bundle so it never blocks first paint of the actual content.
4. **Animate at three levels, correctly**:
   - **Object/camera**: in the render loop via delta time (`useFrame((_, delta) => ...)`) — never per-frame React state (a `setState` per frame re-renders the world).
   - **Authored clips**: skeletal/keyframe animation from Blender via `AnimationMixer`/`useAnimations` — animators author, code triggers.
   - **Shaders**: uniforms driven by time/scroll/pointer for materials that breathe.
5. **Scroll-bound 3D** (the signature move): map scroll progress → camera position/animation timeline (drei `ScrollControls` or GSAP ScrollTrigger driving the camera). The user's scroll is the playhead — never animate the camera *against* their scroll.
6. **Light like a photographer, not a physicist**: an HDRI environment + one key light gets 90% there; bake expensive lighting into textures; postprocessing (bloom/DoF) sparingly — each pass costs a full-screen render.
7. **Performance and fallback discipline**:
   - Pixel ratio capped (`Math.min(devicePixelRatio, 2)`); instancing for repeated meshes; frustum culling left on; dispose geometries/materials on unmount (the classic leak).
   - Pause the render loop when the canvas is offscreen or the tab is hidden (`frameloop="demand"` where interaction-driven).
   - **A no-WebGL / low-power / reduced-motion fallback is mandatory**: a static poster render of the scene, feature-detected — the site must fully work without the 3D.

## Example
A comedy-course landing hero: a GLB theater stage (Draco-compressed, 1.8MB) with a spotlight; scroll drives the camera from marquee to stage as course chapters pin alongside; pointer subtly parallaxes the camera (lerped, capped); bloom on the spotlight only; static rendered poster for mobile-low-power and reduced-motion; 60fps at DPR 2 on a mid-range laptop, render loop paused offscreen.

## Anti-patterns
- 3D as decoration on a text page — all budget, no meaning.
- Shipping a 40MB unoptimized GLTF from the 3D artist as-is.
- Per-frame `setState`/rerender driving the scene — the R3F cardinal sin.
- Camera animating against user scroll, or controls fighting scripted moves.
- No fallback: a black canvas on the CTO's locked-down laptop.
- Leaking contexts/geometries across route changes until the tab dies.

## Failure modes
- **Beautiful on the M-series dev machine, slideshow on the audience's hardware**: test on integrated graphics + a mid Android; scale quality tiers (DPR, shadows, postprocessing) by measured frame rate at startup.
- **First-load stall**: the 3D bundle + assets loaded eagerly — code-split the canvas, stream assets, poster-first.
- **Z-fighting/flicker at scale extremes**: scene scale and camera near/far planes set thoughtfully (unit = 1 meter, near as far as tolerable).

## Verification
Frame profile on throttled hardware (steady ≤16ms, no GC sawtooth from per-frame allocations); memory stable across mount/unmount cycles; fallback path rendered and screenshot; scene functional test — the page's actual job (read, click CTA) works with 3D disabled.

## Success criteria
The 3D carries meaning (spatial content or deliberate distinctiveness), holds frame rate on median hardware, and degrades to a fully usable page everywhere else.

## Exit criteria
Scene shipped with quality tiers + fallback verified. Ongoing 3D asset pipeline work (Blender workflows, rigging) is its own discipline beyond this skill.

## Related skills
- 2D/scroll motion and when *not* to go 3D → `animation/web-animation`. Distinctiveness judgment → `ui-ux/design-intent`. Evidence → `ui-ux/visual-verification`. Mobile-native 3D → `animation/react-native-3d-animation`.

## Meta
- **Why it exists**: WebGL scene-craft, asset pipelines, and GPU budgeting are a specialist domain 2D animation skills can't absorb.
- **Why separate from web-animation**: render-loop ownership, assets, and fallback obligations don't exist in 2D.
- **Activation frequency**: low-medium — signature pieces, not every page.
- **Overlaps**: scroll-narrative restraint shared with web-animation by reference.
