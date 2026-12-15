# Debugging & Troubleshooting — web-visual-effects

| Problem | Cause | Fix |
|---|---|---|
| Animation stutters / drops frames | Layout thrashing; animating `width`, `top`, `left` | Animate only `transform` and `opacity`. Use `will-change` sparingly. |
| WebGL context lost | Too many active canvases or GPU memory exhaustion | Listen for `webglcontextlost` event; reduce texture sizes; dispose unused resources. |
| `backdrop-filter` not working | Missing vendor prefix or stacking context issue | Add `-webkit-backdrop-filter`. Ensure no ancestor has `overflow: hidden` clipping the blur. |
| Scroll animation fires too early/late | Incorrect ScrollTrigger `start`/`end` values | Use `markers: true` in dev to visualize trigger points. |
| Shader won't compile | GLSL syntax error or precision mismatch | Check `gl.getShaderInfoLog(shader)` for line-level errors. Ensure `precision highp float;` is declared. |
| Particles lag on mobile | Too many particles for device GPU | Detect device with `navigator.hardwareConcurrency` or viewport width; scale particle count down. |
| Lenis scroll conflicts with modals | Smooth scroll intercepts all wheel events | Call `lenis.stop()` when opening modals; `lenis.start()` when closing. |
| GSAP animations not reversing on scroll-back | Wrong `toggleActions` configuration | Use `toggleActions: 'play none none reverse'` or `scrub: true` for bidirectional. |
| VFX.js element not displaying | VFX canvas not positioned correctly or overflow too small | Increase `overflow` parameter (e.g., `overflow: 100`). Ensure parent has `position: relative`. |
| VFX.js effects appear pixelated | Canvas resolution doesn't match device pixel ratio | VFX.js auto-detects DPR. Check if CSS is scaling the element; use native size when possible. |
| VFX.js performance drops on mobile | Too many VFX instances or complex shaders | Limit VFX to hero sections only. Disable on mobile with `if (window.innerWidth > 768)` check. |
| VFX.js displacement not visible | Displacement map is uniform (all same color) | Use high-contrast displacement maps. White = max displacement, black = no displacement. |
