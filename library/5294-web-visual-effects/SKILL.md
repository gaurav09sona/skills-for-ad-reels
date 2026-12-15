---
name: web-visual-effects
description: Create stunning web visual effects and creative coding experiences using WebGL, WebGPU, shaders, and animation libraries. Use this skill when building GPU-accelerated graphics, scroll-driven animations, particle systems, post-processing effects, glassmorphism, parallax scrolling, or any hardware-accelerated visual experience for the web. Also triggers on "visual effect", "shader", "WebGL", "GLSL", "fragment shader", "particle system", "scroll animation", "parallax", "glassmorphism", "GSAP animation", "post-processing", "bloom effect", "chromatic aberration", "film grain", "liquid distortion", "raymarching", "VFX.js", "PixiJS", "Lottie animation", "smooth scroll", "Lenis", "creative coding", "canvas animation", or any request to build a visually impressive GPU-accelerated web experience.
---

# Web Visual Effects & Creative Coding

Build high-performance, visually stunning web experiences using GPU-accelerated graphics, advanced animation techniques, and creative coding patterns. This skill covers everything from shader-based effects and particle systems to scroll-driven animations and modern UI visual styles.

## Example Prompts

- "Add a liquid distortion hover effect to my hero image."
- "Create a WebGL particle system that reacts to mouse movement."
- "Build a parallax scrolling landing page with smooth scroll."
- "Add chromatic aberration to my Three.js scene."

---

## 🔧 Project Setup

### CDN Quick Start (no build tools)
```html
<!-- GSAP -->
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/ScrollTrigger.min.js"></script>

<!-- Three.js -->
<script type="importmap">
  { "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170/examples/jsm/"
  }}
</script>

<!-- PixiJS -->
<script src="https://cdn.jsdelivr.net/npm/pixi.js@8/dist/pixi.min.js"></script>

<!-- Lottie -->
<script src="https://cdn.jsdelivr.net/npm/lottie-web@5/build/player/lottie.min.js"></script>

<!-- Lenis Smooth Scroll -->
<script src="https://cdn.jsdelivr.net/npm/lenis@1/dist/lenis.min.js"></script>

<!-- VFX.js -->
<script src="https://cdn.jsdelivr.net/npm/vfx-js@1/dist/vfx.min.js"></script>
```

### NPM Installation (framework projects)

Install only what the effect needs: `gsap`, `lenis`, `three` (+ `@react-three/fiber` `@react-three/drei` for React), `pixi.js`, `framer-motion`, `lottie-web`, `vfx-js`.

---

## 🛠 Core Tech Stack

| Technology | Description |
|---|---|
| **WebGL / WebGPU** | Core APIs for hardware-accelerated graphics in the browser. |
| **Three.js** | Industry standard for 3D on the web (Scenes, Cameras, Meshes, Renderers). |
| **React-Three-Fiber (R3F)** | Declarative bridge for using Three.js within React environments. |
| **GSAP (GreenSock)** | Gold standard for high-performance sequencing and timeline-based animations. |
| **Framer Motion** | Declarative animations for React components, layout transitions, and gestures. |
| **VFX-JS** | WebGL-powered effects (displacement, distortion, RGB shift, blur, transitions) applied to standard HTML elements via a unified WebGL canvas overlay. Handles canvas management; ideal for interactive hover states and scroll-driven effects. |
| **Drei** | Helper library for R3F — prebuilt shaders, text, environment maps, gizmos. |
| **Lenis** | High-performance smooth scrolling with momentum and easing. |
| **Theatre.js** | Visual timeline editor for keyframe-based motion design. |
| **Lottie** | Rendering After Effects animations exported as JSON. |
| **Spline** | 3D design tool that exports interactive scenes to web code. |

---

## 🎨 Visual Techniques & Styles

### Shaders (GLSL)
Custom Vertex and Fragment shaders for liquid distortions, grain, noise, and procedural textures. Write directly in GLSL or use Three.js node materials (TSL) for WebGPU.

### Glassmorphism
Frosted-glass UI effect using `backdrop-filter: blur()` combined with semi-transparent backgrounds and subtle borders.

```css
.glass-card {
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 16px;
}
```

### Neumorphism
Soft, extruded UI using dual `box-shadow` (light + dark) on a mid-tone background to create a raised or pressed appearance.

### Post-Processing
Layered screen-space effects applied after the main render pass:
- **Bloom** — Soft glow on bright areas
- **Chromatic Aberration** — RGB channel offset for a lens-like distortion
- **Vignette** — Darkened edges that focus attention toward the center
- **Film Grain** — Subtle noise overlay for a cinematic texture

### Parallax & Scroll Effects
Multi-layered depth scrolling with elements moving at different rates. Includes horizontal "fake" scroll, sticky-based sequences, and scroll-linked animations using the Scroll Timeline API or Intersection Observer.

### Raymarching
GPU-based technique for rendering complex fractal geometries, volumetric light shafts, and signed distance field (SDF) shapes entirely within a fragment shader.

---

## 📐 Math & Logic for VFX

### Interpolation
Use `lerp` — `start + (end - start) * t` — for smooth value transitions between states. Essential for camera movement, color blending, and eased following behaviors.

### Noise Functions
Implement Perlin or Simplex noise for organic, natural-looking movement. Layer multiple octaves (fractal Brownian motion) for terrain, clouds, and fluid effects.

### Trigonometry
Use `Math.sin()` and `Math.cos()` for wave motions, circular paths, oscillation, and pulsing effects. Combine with time-based offsets for phased animation.

### Easing Functions
Custom `cubic-bezier` curves or easing equations to add physical "weight" and personality to animations. Avoid linear motion — ease-in-out, elastic, and bounce add life.

---

## 🔀 Implementation Workflow

When building a visual effect, follow this sequence:

1. **Identify the technique** — Is this a shader effect, a DOM animation, a scroll-driven sequence, or a particle system? This determines the tech stack.
2. **Choose the minimal toolset** — Don't load Three.js for a CSS-only parallax. Match library weight to effect complexity.
3. **Scaffold the structure** — Set up the canvas/container, animation loop, and resize handler *before* writing the effect logic.
4. **Build the core effect** — Implement the visual with hardcoded values first. Get it working, then parameterize.
5. **Add interactivity** — Mouse tracking, scroll position, device orientation, or audio input.
6. **Optimize** — Profile frame times, reduce draw calls, add GPU detection, and implement `prefers-reduced-motion` fallbacks.
7. **Polish** — Easing, timing, color harmony, and edge-case handling (resize, tab visibility, mobile).

---

## 📝 Common Recipes

Full working code lives in `references/recipes.md` — open it when the task calls for one of these:

- **GSAP Scroll-Triggered Animation** — reveals, pin + scrub cinematic sequences
- **Lenis Smooth Scroll** — including GSAP ScrollTrigger integration
- **Basic Fragment Shader** — fullscreen WebGL2 boilerplate
- **Canvas Particle System Skeleton** — spawn/update/decay loop
- **Three.js Post-Processing Pipeline** — EffectComposer, bloom, film grain
- **VFX.js** — liquid distortion on hover, displacement maps, custom shader registration, image-sequence transitions, mouse-reactive distortion, multi-effect layering, glitch bursts

---

## 🐛 Debugging & Troubleshooting

Fixes for common failures — animation stutter, WebGL context lost, `backdrop-filter` issues, ScrollTrigger timing, shader compile errors, mobile particle lag, Lenis/modal conflicts, VFX.js overflow/pixelation — are in `references/troubleshooting.md`. Open it when an effect misbehaves.

---

## 📋 Best Practices

- **Performance**: Always use `requestAnimationFrame` for render and animation loops. Never use `setInterval` or `setTimeout` for frame-driven updates.
- **Accessibility**: Respect `prefers-reduced-motion` media queries. Provide reduced or static alternatives for users who disable motion.
  ```css
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      transition-duration: 0.01ms !important;
    }
  }
  ```
- **Responsive VFX**: Scale particle counts, resolution, and effect complexity based on device DPI, viewport size, and GPU capabilities. Use `navigator.gpu` or `WEBGL_debug_renderer_info` for GPU detection.
- **Memory Cleanup**: Properly dispose of geometries, materials, textures, and render targets in Three.js to prevent memory leaks. Call `.dispose()` on resources when removing objects from scenes.
- **Progressive Enhancement**: Layer effects on top of functional baselines. The page should work without WebGL; effects enhance, not gatekeep.
- **Frame Budget**: Target 16ms per frame (60fps). Profile with browser DevTools Performance panel. Offload heavy computation to Web Workers or GPU compute shaders.
- **VFX.js Optimization**: Only apply VFX to elements that need it (hero images, CTAs). Remove VFX instances with `.remove()` when elements leave the DOM. Use the `overflow` parameter conservatively — larger values = more GPU memory.
- **Displacement Maps**: Use grayscale images for displacement maps. Resolution should match or exceed the target element. Pre-compress displacement maps — they don't need to be high quality, just high contrast.

---

## ⚠️ Safety & Guardrails

- **Refuse seizure-inducing effects**: Never create rapidly flashing content (>3 flashes/second). This violates WCAG 2.3.1 and can cause photosensitive seizures.
- **Always provide motion fallbacks**: Every animation must have a `prefers-reduced-motion` alternative. No exceptions.
- **Warn about mobile performance**: If an effect requires heavy GPU usage (raymarching, >1000 particles, complex shaders), explicitly note that it may not perform well on mobile and provide a simpler fallback strategy.
- **Don't hide content behind effects**: Visual effects should enhance, never gatekeep. Core content must be accessible if WebGL fails, JS is disabled, or the effect is reduced.
- **Respect battery life**: Avoid infinite high-FPS animation loops on content that's not in view. Use Intersection Observer to pause off-screen effects.
- **Warn about bundle size**: Flag when adding large libraries (Three.js ~150KB gzipped, GSAP ~25KB) and suggest tree-shaking or lighter alternatives when possible.

---

## 📚 Resources & Documentation

Full library/doc URL list: `references/resources.md` — open when the user needs documentation links or you're unsure of an API's canonical reference.

### Version & Compatibility Notes

- **Evolving specs**: The Web Animations API, Scroll Timeline API, and View Transitions API are actively evolving — check browser support before recommending for production.
- **Three.js versioning**: Three.js has breaking changes between minor versions. Pin CDN imports to specific versions (e.g., `@0.170`).
- **GSAP licensing**: GSAP is now a Webflow product and all plugins (ScrollTrigger, ScrollSmoother, SplitText, MorphSVG, DrawSVG, Flip, Observer, InertiaPlugin) are free. Register plugins before use: `gsap.registerPlugin(ScrollTrigger)`.
- **WebGPU maturity**: WebGPU is stable in Chrome/Edge but still emerging in Firefox/Safari. Always include a WebGL fallback when using WebGPU features.

---

## Related Skills

| Skill | Use instead / alongside when |
|---|---|
| **threejs-3d-webgpu** | The project is a full 3D scene (cameras, lighting, models), not a screen-space effect layered on a page. |
| **gsap** | Alongside — sequenced timelines, text reveals, layout transitions. |
| **gsap-scrolltrigger** | Alongside — the effect is tied to scroll position, pinning, or scrubbed storytelling. |
| **animation-specialist** | Instead — the choice between CSS/GSAP/SVG/p5 isn't settled and the answer isn't clearly GPU-based. |
| **css-design** | Instead — achievable with `backdrop-filter`, CSS transforms, or `scroll()`/`view()` animation-timeline; no JS needed. |
| **physics** | Alongside — particles need force-based simulation (gravity, drag, collisions), not procedural noise. |
| **trigonometry** | Alongside — wave, radial, or periodic motion driven by `sin(time)`. |
| **p5js-creative-coding** | Instead — quick generative 2D canvas prototype without a WebGL pipeline. |
| **svg-graphics** | Instead — icon/illustration-scale animation that must scale infinitely without canvas. |
| **frontend-design** | Before — effects need to sit inside a polished page whose design direction (palette, typography, layout) isn't established yet. |