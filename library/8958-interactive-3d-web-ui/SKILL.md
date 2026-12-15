---
name: interactive-3d-web-ui
description: "Build real interactive 3D web UIs using React Three Fiber, Three.js, Drei, maath, Rapier physics, GSAP, and postprocessing. Full pipeline: scaffold, code, render, vision-validate, iterate. NOT CSS 3D transforms — actual GPU-rendered WebGL/WebGPU scenes."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [3D, web, UI, three.js, react-three-fiber, R3F, WebGL, GPU, interactive]
    related_skills: [halo3d]
---

# Interactive 3D Web UI

Build real, GPU-rendered interactive 3D web UIs. This is the production stack: Three.js → React Three Fiber (R3F) + Drei → maath (damping) → GSAP (timeline animation) → Rapier (physics) → postprocessing (effects).

**Not CSS 3D transforms** (use `halo3d` for that). This is actual WebGL with cameras, lights, materials, shaders, and raycasting — running at 60fps in a browser.

## When to Use

The user asks for:
- "3D dashboard" / "3D scene" / "3D UI" with WebGL/Three.js
- Interactive 3D components (cards, grids, configurators)
- 3D product viewers, data visualizations in 3D space
- Physics-based 3D interactions
- Scroll-driven 3D animations
- Any reference to "React Three Fiber" or "R3F"

## The Stack

| Package | Version | Role |
|---------|---------|------|
| `three` | 0.184+ | Core 3D engine — scenes, cameras, lights, materials, geometries |
| `@react-three/fiber` | 9.6+ | React renderer for Three.js — declarative components |
| `@react-three/drei` | 10.7+ | Helper library — OrbitControls, RoundedBox, Environment, Text, HTML overlays |
| `maath` | 0.10+ | Math utilities — `easing.damp3()`, `easing.dampE()`, `easing.dampC()` |
| `gsap` | 3.15+ | Timeline animation + ScrollTrigger for mapping scroll to 3D |
| `@react-three/rapier` | 2.2+ | Physics engine (Rust → WASM) — collisions, gravity, constraints |
| `@react-three/postprocessing` | 3.0+ | Screen-space effects — bloom, SSAO, depth of field, noise |

### What NOT to use
- **framer-motion-3d** — deprecated, peer-conflicts with R3F 9.x. Use GSAP + ScrollTrigger.
- **@react-three/fiber 8.x** — outdated. Always use 9.x.

## Project Scaffold

```bash
npm create vite@latest <project-name> -- --template react-ts
cd <project-name>
npm install
npm install three @react-three/fiber @react-three/drei maath @types/three
npm install @react-three/rapier gsap @react-three/postprocessing
```

Dev server:
```bash
npm run dev -- --host 0.0.0.0 --port 5173
```

## Reference Files

Full spatial math reference at `docs/wiki/reference/3d-math.md` in the user's home directory. Load it when working on 3D scenes. Key takeaways:

- **Default camera:** FOV 75, position [0, 5, 10], lookAt [0, 0, 0]
- **Coordinate system:** right-handed Y-up. X+ right, Y+ up, Z- into screen
- **Canvas wrapper:** Always `<div style={{ position: 'relative', width: '100%', height: '100vh' }}>` around `<Canvas>`
- **Never** use `useState` + `useEffect` for frame-level animation — micro-stutters
- **Always** use `maath.easing.damp3()` inside `useFrame()` — no React re-renders

## Component Pattern: InteractiveCard

Production template at `docs/wiki/patterns/3d-components/InteractiveCard.jsx`. Key patterns:

```jsx
// Stable refs, mutated in useFrame — never trigger re-renders
const targetScale = useRef(1.0)
const targetRotX = useRef(0)

// Smooth damping inside the render loop
useFrame((state, delta) => {
  easing.damp3(mesh.scale, [target, target, target], 0.12, delta)
  easing.dampE(mesh.rotation, [rx, ry, 0], 0.08, delta)
})

// Pointer events for interactivity
<mesh onPointerOver={...} onPointerOut={...} onPointerMove={...} onClick={...}>
```

## Lighting Presets

### Studio (product showcase)
```jsx
<ambientLight intensity={0.4} />
<directionalLight position={[5, 5, 5]} intensity={1.2} castShadow />
<pointLight position={[-5, 3, -5]} intensity={0.6} color="#3b82f6" />
```

### Dramatic (hero sections)
```jsx
<ambientLight intensity={0.15} />
<spotLight position={[10, 15, 5]} intensity={2.5} angle={0.4} penumbra={0.5} />
```

### Flat (dashboards / data viz)
```jsx
<ambientLight intensity={0.8} />
<directionalLight position={[0, 10, 0]} intensity={0.5} />
```

## The Vision Feedback Loop

The most powerful quality mechanism for 3D UI. Four steps:

1. **Write** the R3F component
2. **Render** — start Vite dev server
3. **Screenshot** — headless Chromium captures the canvas
4. **Critique** — vision model analyzes lighting, artifacts, clipping, color
5. **Fix** — correct issues, restart loop

### Screenshot command (WSLg required — DISPLAY=:0 must be set)
```bash
DISPLAY=:0 chromium --headless --no-sandbox \
  --enable-webgl --ignore-gpu-blocklist \
  --use-gl=angle --use-angle=swiftshader \
  --enable-unsafe-swiftshader \
  --window-size=1920,1080 \
  --virtual-time-budget=8000 \
  --screenshot=output.png \
  http://localhost:5173
```

If DISPLAY is unset, WSLg isn't running. Check with `echo $DISPLAY` — should be `:0`.
If SwiftShader WebGL is blocked, add `--enable-unsafe-swiftshader`. Without it, chromium returns blank (13KB) screenshots with WebGL disabled.

### WSL Headless WebGL
On WSL without WSLg, headless Chromium cannot initialize WebGL (ANGLE needs a display). With WSLg running (`DISPLAY=:0`), use the command above. Mesa llvmpipe works but snap chromium's sandbox blocks it — ANGLE+SwiftShader is the reliable path.

### Programmatic Analysis (when vision model isn't available)
```python
from PIL import Image
img = Image.open("screenshot.png")
# Check if WebGL rendered anything
bg = (10, 11, 15)  # Halo dark background
non_bg = sum(1 for x in range(0,w,10) for y in range(0,h,10) if img.getpixel((x,y)) != bg)
print(f"Content pixels: {non_bg}")  # >0 means WebGL rendered
```

## Physics (Rapier)

```jsx
import { Physics, RigidBody, CuboidCollider } from '@react-three/rapier'

<Physics gravity={[0, -9.81, 0]}>
  <RigidBody type="dynamic" colliders="cuboid">
    <mesh><boxGeometry /><meshStandardMaterial /></mesh>
  </RigidBody>
  <RigidBody type="fixed">
    <mesh position={[0, -5, 0]}><boxGeometry args={[20, 1, 20]} /></mesh>
  </RigidBody>
</Physics>
```

## GSAP + ScrollTrigger

```jsx
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
gsap.registerPlugin(ScrollTrigger)

useEffect(() => {
  const tl = gsap.timeline({
    scrollTrigger: {
      trigger: '#section',
      start: 'top top',
      end: 'bottom bottom',
      scrub: 1,     // smooth scrub, follows scroll
      markers: false,
    }
  })
  tl.to(camera.position, { x: 5, y: 2, z: 8, duration: 1 })
  tl.to(meshRef.current.rotation, { y: Math.PI * 2, duration: 1 }, 0)
}, [])
```

## Performance Rules

1. **InstancedMesh** for 10+ identical objects — single draw call
2. **useMemo** geometry and materials — don't recreate per render
3. **dpr={[1, 2]}** on Canvas — caps retina pixel ratio
4. **No inline vectors** — `position={[0,1,0]}` not `position={new THREE.Vector3(0,1,0)}`
5. **frustumCulled={true}** (default) — don't disable unless needed
6. **Suspense** wrap 3D content — prevents blocking on asset load

## Common Pitfalls

- **Drei Text crashes without font files** — `@react-three/drei`'s `<Text>` component requires a font JSON file (e.g., `/fonts/Inter_700Bold.json` in `/public/`). Without it, the entire scene silently fails (13KB blank screenshots). Use `<Html>` overlays instead for text labels — same visual result, zero dependencies. Pattern:
  ```jsx
  <Html position={[0, 0, 0]} center style={{ pointerEvents: 'none' }}>
    <div style={{ color: '#fff', fontSize: '14px', fontFamily: 'Inter, sans-serif' }}>Label</div>
  </Html>
  ```
- `position: 'relative'` on Canvas wrapper or canvas renders at 0×0
- Using `useState` for animation targets → React re-render on every frame → stutter
- Inline `new THREE.Vector3()` in JSX → garbage collection spikes
- Forgetting `castShadow` on lights AND `receiveShadow` on meshes
- `OrbitControls` without `maxPolarAngle` → camera flips at poles
- framer-motion-3d is deprecated and conflicts with R3F 9.x — use GSAP
- **Snap Chromium WebGL** — requires `--enable-unsafe-swiftshader` flag. Without it, chromium returns blank 13KB PNGs (WebGL disabled by default for SwiftShader in Chromium 148+)

**WSL caveat:** Snap chromium cannot do headless WebGL even with Mesa installed. See `references/wsl-vision-loop.md` for the full diagnostic and workarounds (Google Chrome .deb, WSLg, or Windows-side browser).

## Sandbox Project

A working sandbox exists at `~/hermes-3d-sandbox/` with:
- Vite + React + TypeScript scaffold
- Full dependency stack installed
- `src/components/InteractiveCard.tsx` — hover-responsive 3D cards with maath damping
- `src/components/Aegis3D.tsx` — full 3D dashboard layout (sidebar, metrics, pipeline, platform, buttons)
- `src/App.tsx` — Aegis 3D dashboard scene with OrbitControls, Environment, particles
- Halo dark theme (`#0A0B0F` background)
- Run: `cd ~/hermes-3d-sandbox && npm run dev`

For translating 2D UIs to 3D dashboards, see `references/dashboard-layout.md` — camera configs, material strategy, Html overlay pattern, lighting, and vision validation.

## Shader Layer (Advanced)

Move beyond `meshStandardMaterial` with custom GLSL fragment shaders:

```jsx
import { shaderMaterial } from '@react-three/drei'
import { extend } from '@react-three/fiber'

const MyMaterial = shaderMaterial(
  { uTime: 0, uColor: new THREE.Color('#5B6BFF') },
  // vertex shader
  `varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  // fragment shader
  `varying vec2 vUv; uniform float uTime; uniform vec3 uColor;
   void main() { gl_FragColor = vec4(uColor + sin(vUv.x*10.0+uTime)*0.1, 1.0); }`
)
extend({ MyMaterial })
```

Best learning resource: Bruno Simon's [threejs-journey.com](https://threejs-journey.com) — production-quality Three.js and shader courses.
