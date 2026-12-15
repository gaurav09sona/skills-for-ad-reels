# Three.js / React Three Fiber Module

## Canvas Setup

```tsx
import { Canvas } from '@react-three/fiber'
import { Suspense } from 'react'

export default function App() {
  return (
    <Canvas
      camera={{ position: [0, 0, 5], fov: 75 }}
      dpr={[1, 1.5]}               // cap pixel ratio for perf
      gl={{ antialias: true }}
    >
      <Suspense fallback={null}>
        <Scene />
      </Suspense>
    </Canvas>
  )
}
```

---

## Lighting Setups

```tsx
// Soft studio lighting
<ambientLight intensity={0.4} />
<directionalLight position={[5, 5, 5]} intensity={1} castShadow />

// Environment-based (most realistic)
import { Environment } from '@react-three/drei'
<Environment preset="city" />       // presets: sunset, dawn, night, warehouse, forest, apartment, studio, city, park, lobby

// Custom HDR
<Environment files="/hdr/studio.hdr" />
```

---

## Loading GLB Models

```tsx
import { useGLTF } from '@react-three/drei'

function Model({ url = '/model.glb' }) {
  const { scene, animations } = useGLTF(url)
  return <primitive object={scene} />
}

// Preload to avoid pop-in
useGLTF.preload('/model.glb')
```

### With animations
```tsx
import { useGLTF, useAnimations } from '@react-three/drei'
import { useEffect, useRef } from 'react'

function AnimatedModel() {
  const group = useRef()
  const { scene, animations } = useGLTF('/model.glb')
  const { actions } = useAnimations(animations, group)

  useEffect(() => {
    actions['Idle']?.play()
  }, [actions])

  return <primitive ref={group} object={scene} />
}
```

---

## Camera Controls

```tsx
import { OrbitControls, PerspectiveCamera, CameraControls } from '@react-three/drei'

// Free orbit (great for product viewers)
<OrbitControls enableZoom={false} autoRotate autoRotateSpeed={0.5} />

// Programmatic camera
const cameraRef = useRef()
<CameraControls ref={cameraRef} />
cameraRef.current?.setLookAt(0, 2, 5, 0, 0, 0, true) // animated
```

---

## Particles (instancedMesh — performant)

```tsx
import { useRef, useMemo } from 'react'
import { useFrame } from '@react-three/fiber'
import * as THREE from 'three'

function Particles({ count = 5000 }) {
  const mesh = useRef()

  const { positions, dummy } = useMemo(() => ({
    positions: Array.from({ length: count }, () => [
      (Math.random() - 0.5) * 10,
      (Math.random() - 0.5) * 10,
      (Math.random() - 0.5) * 10,
    ]),
    dummy: new THREE.Object3D(),
  }), [count])

  useEffect(() => {
    positions.forEach(([x, y, z], i) => {
      dummy.position.set(x, y, z)
      dummy.updateMatrix()
      mesh.current.setMatrixAt(i, dummy.matrix)
    })
    mesh.current.instanceMatrix.needsUpdate = true
  }, [])

  useFrame(({ clock }) => {
    mesh.current.rotation.y = clock.elapsedTime * 0.05
  })

  return (
    <instancedMesh ref={mesh} args={[null, null, count]}>
      <sphereGeometry args={[0.02, 6, 6]} />
      <meshStandardMaterial color="white" />
    </instancedMesh>
  )
}
```

---

## Post-Processing Effects

```tsx
import { EffectComposer, Bloom, DepthOfField, ChromaticAberration } from '@react-three/postprocessing'
import { BlendFunction } from 'postprocessing'

<EffectComposer>
  <Bloom
    intensity={1.2}
    luminanceThreshold={0.6}
    luminanceSmoothing={0.9}
    mipmapBlur
  />
  <DepthOfField focusDistance={0.01} focalLength={0.02} bokehScale={3} />
  <ChromaticAberration
    blendFunction={BlendFunction.NORMAL}
    offset={[0.002, 0.002]}
  />
</EffectComposer>
```

---

## Sticky Canvas (scroll scenes)

```tsx
// Canvas stays fixed, scene animates with scroll
<div style={{ height: '300vh' }}>
  <Canvas style={{ position: 'sticky', top: 0, height: '100vh' }}>
    <ScrollScene />
  </Canvas>
</div>
```

---

## Common Fixes

| Problem | Fix |
|---|---|
| Model invisible | Check scale (GLB = meters), add light or `<Environment>` |
| Canvas covers page | Set `style={{ pointerEvents: 'none' }}` on overlay divs |
| Jagged edges | Set `gl={{ antialias: true }}` and `dpr={[1, 1.5]}` |
| useGLTF outside Canvas | Move component inside `<Canvas>` tree |
| Shadows not showing | Add `castShadow` to light, `receiveShadow` to mesh, `shadows` to `<Canvas>` |
