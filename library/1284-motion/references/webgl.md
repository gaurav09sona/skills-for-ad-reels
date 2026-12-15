# WebGL Reference — /motion

Read this before writing any WebGL, shader, or Three.js code in a motion context.

---

## Table of Contents
1. Decision framework — when to use WebGL
2. Three.js patterns for product contexts
3. Raw WebGL / shader patterns
4. Performance rules
5. Integration with page DOM
6. Fallback strategy

---

## 1. Decision Framework

Before reaching for WebGL, confirm:

- [ ] The effect requires 3D geometry, custom shaders, or GPU-computed particles
- [ ] CSS, SVG, and Canvas 2D cannot achieve the same result at acceptable quality
- [ ] The performance budget has room (WebGL contexts are expensive)
- [ ] The target audience is on devices that support WebGL reliably
- [ ] You have a static or CSS-only fallback for failure cases

If any box is unchecked, reconsider. The best WebGL effect is one the user never notices is WebGL.

---

## 2. Three.js Patterns for Product Contexts

### Setup — minimal footprint

```javascript
// Lazy-load Three.js only when the element is near viewport
const observer = new IntersectionObserver((entries) => {
  if (entries[0].isIntersecting) {
    initScene();
    observer.disconnect();
  }
}, { rootMargin: '200px' });

observer.observe(container);
```

### Scene management

- One renderer per page maximum. Multiple canvases are expensive.
- Use `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))` — retina is enough, 3x is waste.
- Dispose geometries, materials, and textures when the component unmounts. Memory leaks in WebGL are silent killers.

### Animation loop discipline

```javascript
function animate() {
  // Only render when visible
  if (!isVisible) return;
  
  requestAnimationFrame(animate);
  
  // Throttle to 30fps if the effect is ambient (not interactive)
  const now = performance.now();
  if (now - lastFrame < 33) return;
  lastFrame = now;
  
  renderer.render(scene, camera);
}
```

### Responsive canvas

```javascript
function onResize() {
  const { width, height } = container.getBoundingClientRect();
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
  renderer.setSize(width, height);
}

// Use ResizeObserver, not window resize
new ResizeObserver(onResize).observe(container);
```

---

## 3. Shader Patterns

### Fragment shader for background effects

When using shaders for atmospheric backgrounds (gradient meshes, noise fields, organic movement):

```glsl
// Keep uniforms minimal
uniform float uTime;
uniform vec2 uResolution;
uniform vec2 uMouse; // only if interactive

// Prefer simplex noise over Perlin — fewer artifacts at boundaries
// Include a noise function or import from a library

void main() {
  vec2 uv = gl_FragCoord.xy / uResolution;
  
  // Your effect here — keep it simple
  // Most beautiful shader effects use < 20 lines of math
  
  gl_FragColor = vec4(color, 1.0);
}
```

### Shader performance rules

- Avoid branching (`if` statements) in fragment shaders — use `step()`, `smoothstep()`, `mix()`
- Minimize texture lookups — each one is expensive
- Use `lowp` or `mediump` precision where full precision isn't needed
- Test on mobile GPUs — desktop performance is not representative

---

## 4. Performance Rules

**Frame budget**: 16.6ms per frame at 60fps. Your WebGL effect gets a fraction of that — the rest goes to DOM, layout, paint.

**Measure, don't guess**: Use Chrome DevTools GPU profiling. Watch for:
- Draw calls (keep under 50 for ambient effects)
- Texture memory (keep under 64MB total)
- Shader compilation time (can cause jank on first render — compile during idle time)

**Mobile reality**:
- Mobile GPUs thermal-throttle. An effect that runs at 60fps for 10 seconds may drop to 30fps after 30 seconds.
- Test on mid-range Android devices, not just iPhones.
- Provide a performance escape hatch — detect low frame rates and simplify or disable.

```javascript
let frameCount = 0;
let lastCheck = performance.now();

function checkPerformance() {
  frameCount++;
  const now = performance.now();
  if (now - lastCheck > 2000) {
    const fps = frameCount / ((now - lastCheck) / 1000);
    if (fps < 30) {
      // Reduce quality or disable effect
      reduceQuality();
    }
    frameCount = 0;
    lastCheck = now;
  }
}
```

---

## 5. Integration with Page DOM

WebGL canvases sit outside the DOM flow. Integration requires care:

- **Positioning**: Use `position: absolute` or `position: fixed` with `pointer-events: none` for background effects. Let DOM content sit on top naturally.
- **Z-indexing**: The canvas is a background layer. Never put interactive WebGL above page content unless the interaction IS the content.
- **Color matching**: Extract CSS custom properties and pass them as shader uniforms so the WebGL effect respects the page's color system.

```javascript
const style = getComputedStyle(document.documentElement);
const primary = style.getPropertyValue('--color-primary').trim();
// Convert to vec3 for shader use
```

- **Scroll sync**: If the WebGL effect responds to scroll, use `scroll-timeline` or a throttled scroll listener. Never update the shader on every scroll pixel — batch updates per frame.

---

## 6. Fallback Strategy

Every WebGL effect must have a fallback. The fallback is not an afterthought — it's the baseline experience.

**Detection:**
```javascript
function webglSupported() {
  try {
    const canvas = document.createElement('canvas');
    return !!(canvas.getContext('webgl2') || canvas.getContext('webgl'));
  } catch (e) {
    return false;
  }
}
```

**Fallback tiers:**
1. WebGL 2 available → full effect
2. WebGL 1 only → simplified shaders (no compute, simpler noise)
3. No WebGL → CSS gradient animation or static image
4. `prefers-reduced-motion` → static image regardless of WebGL support

The page must look good at every tier. If the fallback feels like a broken version, redesign the fallback.
