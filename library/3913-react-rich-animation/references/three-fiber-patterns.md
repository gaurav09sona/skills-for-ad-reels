# Three.js + @react-three/fiber 実装パターン

ReactBitsのAntigravity, Ballpit, Galaxy, Particles 等の3Dコンポーネントで使われるパターン集。

## 目次
1. [基本構造](#基本構造)
2. [instancedMesh パーティクルシステム](#instancedmesh-パーティクルシステム)
3. [useFrame アニメーションループ](#useframe-アニメーションループ)
4. [マウスインタラクション](#マウスインタラクション)
5. [カスタムシェーダー](#カスタムシェーダー)
6. [物理エンジン統合](#物理エンジン統合)
7. [ポストプロセス](#ポストプロセス)
8. [パフォーマンス最適化](#パフォーマンス最適化)

---

## 基本構造

R3Fコンポーネントは必ず `<Canvas>` でラップする。内部コンポーネントで `useFrame`、`useThree` 等のフックを使う。

```tsx
import { Canvas, useFrame, useThree } from '@react-three/fiber';
import { useMemo, useRef } from 'react';
import * as THREE from 'three';

// 内部コンポーネント（Canvas内でしか動かない）
const SceneInner: React.FC<SceneProps> = ({ color = '#5227FF', count = 200 }) => {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const { viewport, pointer } = useThree();

  useFrame((state) => {
    // 毎フレーム呼ばれるアニメーションロジック
  });

  return (
    <instancedMesh ref={meshRef} args={[undefined, undefined, count]}>
      <sphereGeometry args={[0.1, 16, 16]} />
      <meshBasicMaterial color={color} />
    </instancedMesh>
  );
};

// 外部ラッパー（ユーザーが使うコンポーネント）
const Scene: React.FC<SceneProps> = (props) => {
  return (
    <Canvas camera={{ position: [0, 0, 50], fov: 35 }}>
      <SceneInner {...props} />
    </Canvas>
  );
};

export default Scene;
```

このパターンの理由：R3Fのフック（`useFrame`等）は `<Canvas>` のコンテキスト内でしか動作しないため、ロジックを内部コンポーネントに分離し、外部ラッパーで `<Canvas>` を提供する。

---

## instancedMesh パーティクルシステム

大量のパーティクルを効率的に描画するコアパターン。ReactBitsのAntigravity、Particles等で使用。

```tsx
const ParticleSystem: React.FC<{ count: number }> = ({ count = 300 }) => {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const dummy = useMemo(() => new THREE.Object3D(), []);

  // パーティクルの初期状態をメモ化
  const particles = useMemo(() => {
    return Array.from({ length: count }, () => ({
      position: new THREE.Vector3(
        (Math.random() - 0.5) * 50,
        (Math.random() - 0.5) * 50,
        (Math.random() - 0.5) * 20
      ),
      velocity: new THREE.Vector3(0, 0, 0),
      t: Math.random() * 100,
      speed: 0.01 + Math.random() / 200,
      scale: 0.5 + Math.random() * 0.5,
    }));
  }, [count]);

  useFrame((state) => {
    if (!meshRef.current) return;

    particles.forEach((particle, i) => {
      particle.t += particle.speed;

      // 位置の更新
      dummy.position.copy(particle.position);
      dummy.position.y += Math.sin(particle.t) * 0.1;

      // スケールの更新
      const s = particle.scale;
      dummy.scale.set(s, s, s);

      dummy.updateMatrix();
      meshRef.current!.setMatrixAt(i, dummy.matrix);
    });

    meshRef.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={meshRef} args={[undefined, undefined, count]}>
      <sphereGeometry args={[0.2, 16, 16]} />
      <meshBasicMaterial color="#5227FF" />
    </instancedMesh>
  );
};
```

instancedMeshを使う理由：通常のMeshを300個配置すると300回のドローコールが発生するが、instancedMeshなら1回のドローコールで全パーティクルを描画できる。GPUの負荷を大幅に削減できるため、パーティクル数が50を超える場合は必ずこのパターンを使う。

---

## useFrame アニメーションループ

フレームごとの更新処理パターン。

```tsx
useFrame((state, delta) => {
  const { clock, pointer, viewport } = state;
  const time = clock.getElapsedTime();

  // 時間ベースのアニメーション（60fps非依存）
  meshRef.current.rotation.y += delta * rotationSpeed;

  // サイン/コサインによる周期的な動き
  meshRef.current.position.x = Math.sin(time * 0.5) * amplitude;
  meshRef.current.position.y = Math.cos(time * 0.3) * amplitude;

  // マウスポインタの追従（-1〜1の正規化座標）
  const targetX = (pointer.x * viewport.width) / 2;
  const targetY = (pointer.y * viewport.height) / 2;

  // lerp（線形補間）でスムーズに追従
  meshRef.current.position.x += (targetX - meshRef.current.position.x) * 0.05;
  meshRef.current.position.y += (targetY - meshRef.current.position.y) * 0.05;
});
```

---

## マウスインタラクション

マウス位置に反応するパーティクルのパターン（Antigravityコンポーネントで使用）。

```tsx
const InteractiveParticles: React.FC = () => {
  const lastMousePos = useRef({ x: 0, y: 0 });
  const lastMouseMoveTime = useRef(0);
  const virtualMouse = useRef({ x: 0, y: 0 });

  useFrame((state) => {
    const { viewport: v, pointer: m } = state;

    // マウスが動いたかの検出
    const mouseDist = Math.sqrt(
      (m.x - lastMousePos.current.x) ** 2 +
      (m.y - lastMousePos.current.y) ** 2
    );

    if (mouseDist > 0.001) {
      lastMouseMoveTime.current = Date.now();
      lastMousePos.current = { x: m.x, y: m.y };
    }

    let destX = (m.x * v.width) / 2;
    let destY = (m.y * v.height) / 2;

    // autoAnimate: マウスが2秒以上動かなければ自動でアニメーション
    if (Date.now() - lastMouseMoveTime.current > 2000) {
      const time = state.clock.getElapsedTime();
      destX = Math.sin(time * 0.5) * (v.width / 4);
      destY = Math.cos(time) * (v.height / 4);
    }

    // スムーズ補間
    virtualMouse.current.x += (destX - virtualMouse.current.x) * 0.05;
    virtualMouse.current.y += (destY - virtualMouse.current.y) * 0.05;

    // 各パーティクルの磁力計算...
  });
};
```

---

## カスタムシェーダー

ShaderMaterialを使ったカスタムレンダリング。

```tsx
const CustomShaderMesh: React.FC = () => {
  const materialRef = useRef<THREE.ShaderMaterial>(null);

  const uniforms = useMemo(() => ({
    uTime: { value: 0 },
    uColor: { value: new THREE.Color('#5227FF') },
    uMouse: { value: new THREE.Vector2(0, 0) },
    uResolution: { value: new THREE.Vector2(window.innerWidth, window.innerHeight) },
  }), []);

  useFrame((state) => {
    if (materialRef.current) {
      materialRef.current.uniforms.uTime.value = state.clock.getElapsedTime();
    }
  });

  return (
    <mesh>
      <planeGeometry args={[10, 10, 128, 128]} />
      <shaderMaterial
        ref={materialRef}
        uniforms={uniforms}
        vertexShader={`
          uniform float uTime;
          varying vec2 vUv;
          void main() {
            vUv = uv;
            vec3 pos = position;
            pos.z = sin(pos.x * 3.0 + uTime) * 0.3 + cos(pos.y * 3.0 + uTime) * 0.3;
            gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
          }
        `}
        fragmentShader={`
          uniform float uTime;
          uniform vec3 uColor;
          varying vec2 vUv;
          void main() {
            float intensity = sin(vUv.x * 10.0 + uTime) * 0.5 + 0.5;
            gl_FragColor = vec4(uColor * intensity, 1.0);
          }
        `}
        side={THREE.DoubleSide}
      />
    </mesh>
  );
};
```

---

## 物理エンジン統合

@react-three/rapier を使った物理シミュレーション（Ballpitコンポーネント等）。

```tsx
import { Physics, RigidBody } from '@react-three/rapier';

const PhysicsScene: React.FC = () => {
  return (
    <Canvas>
      <Physics gravity={[0, -9.81, 0]}>
        {/* 地面 */}
        <RigidBody type="fixed">
          <mesh position={[0, -5, 0]}>
            <boxGeometry args={[50, 0.5, 50]} />
            <meshStandardMaterial color="#333" />
          </mesh>
        </RigidBody>

        {/* 落下するボール群 */}
        {Array.from({ length: 50 }).map((_, i) => (
          <RigidBody key={i} position={[(Math.random() - 0.5) * 10, 10 + i * 0.5, 0]}>
            <mesh>
              <sphereGeometry args={[0.5, 16, 16]} />
              <meshStandardMaterial color={`hsl(${i * 7}, 70%, 60%)`} />
            </mesh>
          </RigidBody>
        ))}
      </Physics>
    </Canvas>
  );
};
```

---

## ポストプロセス

@react-three/postprocessing を使ったエフェクト。

```tsx
import { EffectComposer, Bloom, ChromaticAberration, Noise } from '@react-three/postprocessing';

const PostProcessScene: React.FC = () => {
  return (
    <Canvas>
      {/* シーンのコンテンツ */}
      <EffectComposer>
        <Bloom luminanceThreshold={0.5} luminanceSmoothing={0.9} intensity={1.5} />
        <ChromaticAberration offset={[0.002, 0.002]} />
        <Noise opacity={0.05} />
      </EffectComposer>
    </Canvas>
  );
};
```

---

## パフォーマンス最適化

### パーティクル数の動的調整
```tsx
const getOptimalCount = (baseCount: number): number => {
  if (typeof window === 'undefined') return baseCount;
  const isMobile = window.innerWidth < 768;
  const isLowEnd = navigator.hardwareConcurrency <= 4;
  if (isMobile && isLowEnd) return Math.floor(baseCount * 0.3);
  if (isMobile) return Math.floor(baseCount * 0.5);
  return baseCount;
};
```

### Canvas設定
```tsx
<Canvas
  dpr={[1, 2]}                    // デバイスピクセル比を1〜2に制限
  performance={{ min: 0.5 }}       // パフォーマンス低下時にdprを下げる
  gl={{ antialias: false }}        // モバイルではアンチエイリアスをOFF
  camera={{ position: [0, 0, 50], fov: 35 }}
>
```

### フレームレート制御
```tsx
useFrame((state, delta) => {
  // deltaが大きすぎる場合（タブ非アクティブ後等）はスキップ
  if (delta > 0.1) return;
  // ... アニメーション処理
});
```
