# Performance Module

## The Golden Rules

1. **Limit draw calls** — every `<mesh>` is a draw call. Merge or instance.
2. **Cap pixel ratio** — `dpr={[1, 1.5]}` not `window.devicePixelRatio`
3. **Compress everything** — models, textures, fonts
4. **Dispose on unmount** — GPU memory leaks are silent and catastrophic
5. **Avoid per-frame allocations** — no `new Vector3()` inside `useFrame`

---

## instancedMesh (hundreds of same objects)

```tsx
// Bad: 1000 draw calls
{positions.map((p, i) => <mesh key={i} position={p} />)}

// Good: 1 draw call
<instancedMesh args={[null, null, 1000]}>
  <sphereGeometry args={[0.1]} />
  <meshStandardMaterial color="white" />
</instancedMesh>
```

---

## Merge Geometries (static scene objects)

```tsx
import { BufferGeometryUtils } from 'three/examples/jsm/utils/BufferGeometryUtils'

const merged = BufferGeometryUtils.mergeGeometries([
  geo1, geo2, geo3,  // all same material
])
// → 1 draw call instead of 3
```

---

## Dispose on Unmount

```tsx
import { useEffect } from 'react'

function MyMesh() {
  const geo = useMemo(() => new THREE.SphereGeometry(1, 32, 32), [])
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ color: 'red' }), [])

  useEffect(() => {
    return () => {
      geo.dispose()
      mat.dispose()
    }
  }, [])

  return <mesh geometry={geo} material={mat} />
}
```

R3F `@react-three/drei` — `useGLTF` disposes automatically if you use `useGLTF.clear(url)` on unmount.

---

## Texture Optimization

```bash
# Convert to KTX2 (GPU-native, compressed)
npx @gltf-transform/cli optimize model.glb model-opt.glb --texture-compress etc1s

# Or use basisu CLI
basisu texture.png -output_file texture.ktx2 -comp_level 4
```

```tsx
// Load KTX2 in R3F
import { KTX2Loader } from 'three/examples/jsm/loaders/KTX2Loader'
import { useLoader } from '@react-three/fiber'

const texture = useLoader(KTX2Loader, '/texture.ktx2', (loader) => {
  loader.setTranscoderPath('/basis/')
  loader.detectSupport(gl)
})
```

---

## GLB Model Compression

```bash
# Draco (good compression, slower decode)
npx gltf-pipeline -i model.glb -o model-draco.glb --draco.compressionLevel 10

# MeshOpt (better decode speed, slightly larger)
npx @gltf-transform/cli optimize model.glb model-opt.glb --compress meshopt

# Generate typed R3F component from GLB
npx gltfjsx model.glb -o Model.tsx --types --transform
```

---

## Frame Loop Control

```tsx
// Only render when something changes (great for static scenes)
<Canvas frameloop="demand">
  ...
</Canvas>

// Invalidate manually when needed
import { useThree } from '@react-three/fiber'
const { invalidate } = useThree()
invalidate() // triggers one frame
```

---

## Avoid Allocations in useFrame

```tsx
// Bad — allocates new Vector3 every frame (60fps = 60 objects/sec GC pressure)
useFrame(() => {
  mesh.current.position.copy(new THREE.Vector3(x, y, z))
})

// Good — reuse a ref
const vec = useRef(new THREE.Vector3())
useFrame(() => {
  vec.current.set(x, y, z)
  mesh.current.position.copy(vec.current)
})
```

---

## Lazy Load Heavy Scenes

```tsx
import { Suspense, lazy } from 'react'

const HeavyScene = lazy(() => import('./HeavyScene'))

function App() {
  return (
    <Canvas>
      <Suspense fallback={<LoadingSpinner />}>
        <HeavyScene />
      </Suspense>
    </Canvas>
  )
}
```

---

## CSS Animation Performance

```css
/* Only animate GPU-composited properties */
.fast { transform: translateX(100px); opacity: 0.5; }    /* GPU ✓ */
.slow { left: 100px; width: 200px; background: red; }    /* CPU ✗ — triggers layout */

/* Enable GPU layer (use sparingly) */
.layer { will-change: transform; }
/* Remove after animation ends */
element.addEventListener('animationend', () => el.style.willChange = 'auto')
```

---

## Profiling Tools

| Tool | What it measures |
|---|---|
| Chrome DevTools → Performance | JS frame time, layout thrash |
| Chrome DevTools → Rendering → FPS Meter | Live FPS overlay |
| `stats.js` | Three.js FPS / MS / MB panel |
| Spector.js (browser extension) | WebGL draw call inspector |
| `drei` `<Stats />` | Drop-in R3F perf overlay |

```tsx
import { Stats } from '@react-three/drei'
<Canvas>
  <Stats />   {/* shows FPS, MS, MB in corner */}
</Canvas>
```

---

## Mobile Checklist

- [ ] `dpr={[1, 1.5]}` on Canvas
- [ ] Reduce particle count by 50% on mobile (`navigator.hardwareConcurrency < 4`)
- [ ] Use `frameloop="demand"` for non-animated scenes
- [ ] Compress all GLBs with MeshOpt
- [ ] Disable post-processing on low-end devices
- [ ] Test on real device, not just DevTools emulation
