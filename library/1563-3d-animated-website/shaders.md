# GLSL Shaders Module

## How Shaders Work in Three.js

```
CPU (JavaScript)          GPU (GLSL)
─────────────────         ──────────────────────────
geometry positions   →    Vertex Shader   → clip space position
uniforms/textures    →    Fragment Shader → pixel color
```

- **Vertex shader** — runs once per vertex, transforms position
- **Fragment shader** — runs once per pixel, outputs color
- **Uniforms** — values passed from JS to GPU (time, mouse, resolution)
- **Varyings** — values passed from vertex to fragment shader

---

## Custom Shader Material (React Three Fiber)

```tsx
import { shaderMaterial } from '@react-three/drei'
import { extend, useFrame } from '@react-three/fiber'
import { useRef } from 'react'
import * as THREE from 'three'

const WaveMaterial = shaderMaterial(
  // uniforms (name: defaultValue)
  {
    uTime: 0,
    uColor: new THREE.Color(0.2, 0.5, 1.0),
    uAmplitude: 0.15,
  },
  // vertex shader
  /*glsl*/`
    uniform float uTime;
    uniform float uAmplitude;
    varying vec2 vUv;
    varying float vElevation;

    void main() {
      vUv = uv;
      vec3 pos = position;

      float elevation = sin(pos.x * 3.0 + uTime) * cos(pos.y * 2.0 + uTime) * uAmplitude;
      pos.z += elevation;
      vElevation = elevation;

      gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
    }
  `,
  // fragment shader
  /*glsl*/`
    uniform vec3 uColor;
    varying vec2 vUv;
    varying float vElevation;

    void main() {
      float brightness = vElevation * 4.0 + 0.6;
      gl_FragColor = vec4(uColor * brightness, 1.0);
    }
  `
)

extend({ WaveMaterial })

// TypeScript: add declaration
declare global {
  namespace JSX {
    interface IntrinsicElements {
      waveMaterial: any
    }
  }
}

export function WavePlane() {
  const mat = useRef<any>()

  useFrame(({ clock }) => {
    if (mat.current) mat.current.uTime = clock.elapsedTime
  })

  return (
    <mesh rotation-x={-Math.PI / 4}>
      <planeGeometry args={[4, 4, 64, 64]} />
      <waveMaterial ref={mat} side={THREE.DoubleSide} />
    </mesh>
  )
}
```

---

## Raw ShaderMaterial (vanilla Three.js)

```js
const material = new THREE.ShaderMaterial({
  uniforms: {
    uTime: { value: 0 },
    uResolution: { value: new THREE.Vector2(window.innerWidth, window.innerHeight) },
  },
  vertexShader: `
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform float uTime;
    varying vec2 vUv;

    void main() {
      vec3 color = 0.5 + 0.5 * cos(uTime + vUv.xyx + vec3(0.0, 2.0, 4.0));
      gl_FragColor = vec4(color, 1.0);
    }
  `,
})

// Animate in render loop
material.uniforms.uTime.value = clock.getElapsedTime()
```

---

## Common GLSL Patterns

### Noise (Simplex)
```glsl
// Include at top of shader (paste or use glslify)
vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
// ... (use a noise library like glsl-noise via glslify)

float n = snoise(vec3(position.xy * 2.0, uTime * 0.3));
pos.z += n * 0.3;
```

### UV distortion
```glsl
vec2 distortedUv = vUv;
distortedUv.x += sin(vUv.y * 10.0 + uTime) * 0.03;
distortedUv.y += cos(vUv.x * 10.0 + uTime) * 0.03;
vec4 tex = texture2D(uTexture, distortedUv);
```

### Gradient by Y position
```glsl
vec3 colorA = vec3(0.0, 0.0, 1.0);  // blue
vec3 colorB = vec3(1.0, 0.0, 0.5);  // pink
vec3 color = mix(colorA, colorB, vUv.y);
gl_FragColor = vec4(color, 1.0);
```

### Fresnel (glow on edges)
```glsl
// In vertex shader
varying vec3 vNormal;
varying vec3 vViewDir;
void main() {
  vNormal = normalize(normalMatrix * normal);
  vViewDir = normalize(cameraPosition - (modelMatrix * vec4(position, 1.0)).xyz);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
}

// In fragment shader
varying vec3 vNormal;
varying vec3 vViewDir;
void main() {
  float fresnel = pow(1.0 - dot(vNormal, vViewDir), 3.0);
  gl_FragColor = vec4(vec3(fresnel), 1.0);
}
```

---

## Loading External .glsl Files (Vite)

```ts
// vite.config.ts
import glsl from 'vite-plugin-glsl'
export default { plugins: [glsl()] }

// usage
import vertexShader from './shaders/wave.vert'
import fragmentShader from './shaders/wave.frag'
```

---

## Common Fixes

| Problem | Fix |
|---|---|
| Black screen | Check for GLSL compile errors in browser console |
| Uniform not updating | Use `.value`: `mat.uniforms.uTime.value = t` |
| Attribute `position` undefined | Use built-in `position`, `uv`, `normal` — they're auto-provided |
| `extend` not working in R3F | Call `extend()` outside component, at module level |
| Sharp edges on plane wave | Increase `planeGeometry` segments: `args={[4, 4, 128, 128]}` |
