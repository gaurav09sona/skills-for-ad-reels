# 2D-to-3D Dashboard Translation Pattern

## When transforming a 2D web UI layout into a 3D scene:

### Layout Mapping
| 2D Element | 3D Equivalent | Z-depth |
|-----------|---------------|---------|
| Sidebar | Glass panel mesh (left, z=-1) | Behind main plane |
| Title/Header | Floating Html text + glow plane (top, z=0) | Center plane |
| Metric cards | RoundedBox with Html overlays (mid, z=0) | Center plane |
| Pipeline/Stepper | Circle meshes + Line connectors (below metrics) | Center plane |
| Content area | Platform mesh + gridHelper (bottom, z=-0.5) | Slightly behind |
| Action buttons | Interactive RoundedBox with hover scale (bottom) | Center plane |
| Background | Points/particles (z=-3) | Deep behind |

### Camera
- FOV: 60 (dashboard) vs 75 (immersive scene)
- Position: [0, 2, 16] — slightly above, far enough to see full layout
- Target: [0, 0, 0] — centered on the content
- minDistance: 7-8, maxDistance: 25

### Text Strategy
- Use `<Html>` overlays for ALL text labels
- Do NOT use `<Text>` from Drei unless font JSON files exist in `/public/fonts/`
- Html overlays render as DOM elements on top of WebGL canvas
- Set `pointerEvents: 'none'` to prevent interaction blocking
- Use Inter font via CSS: `fontFamily: 'Inter, sans-serif'`

### Material Strategy
- Glass panels: `meshPhysicalMaterial` with `transparent opacity={0.85} clearcoat={0.3}`
- Cards: `meshPhysicalMaterial` with `roughness={0.2} metalness={0.15}`
- Buttons: `meshStandardMaterial` with `emissive` for glow
- Accent borders: separate thin boxGeometry meshes with `meshBasicMaterial`

### Interaction Pattern (maath damping)
```jsx
const targetScale = useRef(1)
useFrame((_, delta) => {
  easing.damp3(meshRef.current.scale, [targetScale.current, targetScale.current, 1], 0.12, delta)
})
// Hover: targetScale.current = 1.08
// Idle:  targetScale.current = 1.0
```

### Lighting for Dashboard Scenes
```jsx
<Environment preset="city" />  // realistic metallic reflections
<ambientLight intensity={1.5} />  // high ambient for legibility
<directionalLight position={[10, 10, 5]} intensity={2.0} />
<pointLight position={[-5, 3, -5]} intensity={0.8} color="#5B6BFF" />
```

### Vision Validation
After building, screenshot and analyze:
```bash
DISPLAY=:0 chromium --headless --no-sandbox \
  --use-gl=angle --use-angle=swiftshader \
  --enable-unsafe-swiftshader \
  --virtual-time-budget=8000 \
  --screenshot=out.png http://localhost:5173
```
Compare blank (13KB) vs rendered (30KB+). Pillow pixel analysis confirms elements are visible.
