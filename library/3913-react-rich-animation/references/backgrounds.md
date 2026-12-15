# Backgrounds カテゴリ リファレンス（36種）

全画面・セクション背景のアニメーションエフェクト集。

## 目次
1. [カテゴリ概要](#カテゴリ概要)
2. [WebGL/シェーダー系](#webglシェーダー系)
3. [Canvas 2D系](#canvas-2d系)
4. [CSS/SVG系](#csssvg系)
5. [Three.js (R3F)系](#threejs-r3f系)
6. [実装テンプレート](#実装テンプレート)

---

## カテゴリ概要

| コンポーネント | 実装方式 | GPU負荷 | 説明 |
|-------------|---------|--------|------|
| **Aurora** | WebGL Shader | 中 | オーロラ風のグラデーション波 |
| **Balatro** | WebGL Shader | 中 | サイケデリックなパターン |
| **Ballpit** | R3F + Rapier | 高 | 物理演算ボールプール |
| **Beams** | CSS Animation | 低 | 光線ビーム |
| **ColorBends** | WebGL Shader | 中 | 色の歪みエフェクト |
| **DarkVeil** | CSS Gradient | 低 | ダークベール/ビネット |
| **Dither** | Canvas 2D | 低 | ディザリングパターン |
| **DotGrid** | Canvas 2D | 低 | ドットグリッド |
| **FaultyTerminal** | CSS + JS | 低 | 壊れたターミナル画面 |
| **FloatingLines** | Canvas 2D | 低 | 浮遊する線 |
| **Galaxy** | R3F + Three.js | 高 | 銀河パーティクル |
| **GradientBlinds** | CSS Animation | 低 | グラデーションブラインド |
| **Grainient** | CSS + SVG | 低 | グレイン付きグラデーション |
| **GridDistortion** | R3F + Shader | 高 | グリッド歪みエフェクト |
| **GridMotion** | Framer Motion | 中 | モーショングリッド |
| **GridScan** | CSS Animation | 低 | グリッドスキャンライン |
| **Hyperspeed** | R3F + Three.js | 高 | ハイパースペース/ワープ |
| **Iridescence** | WebGL Shader | 中 | 虹色光沢エフェクト |
| **LetterGlitch** | CSS + JS | 低 | 文字グリッチ背景 |
| **LightPillar** | CSS + Canvas | 低 | 光柱 |
| **LightRays** | CSS Gradient | 低 | 光線放射 |
| **Lightning** | Canvas 2D | 中 | 雷/稲妻エフェクト |
| **LiquidChrome** | WebGL Shader | 中 | 液体クローム |
| **LiquidEther** | WebGL Shader | 中 | 液体エーテル |
| **Orb** | CSS/Canvas | 低 | グラデーションオーブ |
| **Particles** | OGL (WebGL) | 中 | パーティクル背景 |
| **PixelBlast** | Canvas 2D | 中 | ピクセル爆発 |
| **PixelSnow** | Canvas 2D | 低 | ピクセル雪 |
| **Plasma** | WebGL Shader | 中 | プラズマエフェクト |
| **Prism** | CSS + Canvas | 低 | プリズム光分散 |
| **PrismaticBurst** | WebGL Shader | 中 | プリズム光バースト |
| **RippleGrid** | Canvas 2D | 低 | 波紋グリッド |
| **Silk** | WebGL Shader | 中 | シルク布地アニメーション |
| **Squares** | CSS Grid | 低 | アニメーションスクエア |
| **Threads** | R3F + MeshLine | 中 | 糸/線のアニメーション |
| **Waves** | Canvas 2D | 低 | 波形アニメーション |

---

## WebGLシェーダー系

Aurora, Balatro, ColorBends, Iridescence, LiquidChrome, LiquidEther, Plasma, PrismaticBurst, Silk等。

### 汎用シェーダー背景テンプレート

```tsx
import { useRef, useEffect } from 'react';

interface ShaderBackgroundProps {
  className?: string;
  color1?: string;
  color2?: string;
  speed?: number;
  intensity?: number;
}

const ShaderBackground: React.FC<ShaderBackgroundProps> = ({
  className = '',
  color1 = '#5227FF',
  color2 = '#FF9FFC',
  speed = 1.0,
  intensity = 1.0,
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current!;
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    if (!gl) return;

    // シェーダーのコンパイル
    const vertexShader = compileShader(gl, gl.VERTEX_SHADER, `
      attribute vec2 position;
      varying vec2 vUv;
      void main() {
        vUv = position * 0.5 + 0.5;
        gl_Position = vec4(position, 0.0, 1.0);
      }
    `);

    const fragmentShader = compileShader(gl, gl.FRAGMENT_SHADER, `
      precision highp float;
      uniform float uTime;
      uniform vec2 uResolution;
      uniform vec3 uColor1;
      uniform vec3 uColor2;
      uniform float uSpeed;
      uniform float uIntensity;
      varying vec2 vUv;

      // ここにエフェクト固有のシェーダーコードを書く
      void main() {
        vec2 uv = vUv;
        float t = uTime * uSpeed;

        // Aurora風の例
        float wave = sin(uv.x * 6.0 + t) * sin(uv.y * 4.0 + t * 0.7);
        wave += sin(uv.x * 3.0 - t * 0.5) * cos(uv.y * 5.0 + t * 0.3);
        wave *= uIntensity;

        vec3 color = mix(uColor1, uColor2, wave * 0.5 + 0.5);
        gl_FragColor = vec4(color, 1.0);
      }
    `);

    // プログラムのリンク、バッファ設定、アニメーションループ...
    const program = createProgram(gl, vertexShader, fragmentShader);

    // フルスクリーン四角形の頂点
    const vertices = new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]);
    const buffer = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, vertices, gl.STATIC_DRAW);

    const positionLoc = gl.getAttribLocation(program, 'position');
    gl.enableVertexAttribArray(positionLoc);
    gl.vertexAttribPointer(positionLoc, 2, gl.FLOAT, false, 0, 0);

    // Uniform locations
    const timeLoc = gl.getUniformLocation(program, 'uTime');
    const resLoc = gl.getUniformLocation(program, 'uResolution');

    let animId: number;
    const startTime = performance.now();

    const render = () => {
      const time = (performance.now() - startTime) / 1000;
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.useProgram(program);
      gl.uniform1f(timeLoc, time);
      gl.uniform2f(resLoc, canvas.width, canvas.height);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      animId = requestAnimationFrame(render);
    };
    render();

    return () => cancelAnimationFrame(animId);
  }, [color1, color2, speed, intensity]);

  return (
    <canvas
      ref={canvasRef}
      className={`absolute inset-0 w-full h-full ${className}`}
    />
  );
};
```

---

## Canvas 2D系

DotGrid, FloatingLines, Lightning, Waves, RippleGrid等。Canvas 2D APIを使った軽量なアニメーション。

### Waves パターン

```tsx
const Waves: React.FC<{
  color?: string;
  waveCount?: number;
  speed?: number;
  amplitude?: number;
}> = ({
  color = '#5227FF',
  waveCount = 5,
  speed = 0.02,
  amplitude = 50,
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current!;
    const ctx = canvas.getContext('2d')!;
    let time = 0;
    let animId: number;

    const resize = () => {
      canvas.width = canvas.offsetWidth * window.devicePixelRatio;
      canvas.height = canvas.offsetHeight * window.devicePixelRatio;
      ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
    };
    resize();

    const draw = () => {
      const w = canvas.offsetWidth;
      const h = canvas.offsetHeight;
      ctx.clearRect(0, 0, w, h);

      for (let i = 0; i < waveCount; i++) {
        const yBase = h * (0.3 + (i * 0.15));
        const opacity = 0.1 + (i / waveCount) * 0.3;

        ctx.beginPath();
        ctx.moveTo(0, h);

        for (let x = 0; x <= w; x += 2) {
          const y = yBase +
            Math.sin(x * 0.01 + time + i * 0.5) * amplitude +
            Math.sin(x * 0.005 + time * 0.5 + i) * amplitude * 0.5;
          ctx.lineTo(x, y);
        }

        ctx.lineTo(w, h);
        ctx.closePath();
        ctx.fillStyle = color + Math.round(opacity * 255).toString(16).padStart(2, '0');
        ctx.fill();
      }

      time += speed;
      animId = requestAnimationFrame(draw);
    };
    draw();

    const observer = new ResizeObserver(resize);
    observer.observe(canvas);

    return () => {
      cancelAnimationFrame(animId);
      observer.disconnect();
    };
  }, [color, waveCount, speed, amplitude]);

  return <canvas ref={canvasRef} className="absolute inset-0 w-full h-full" />;
};
```

### DotGrid パターン（マウスインタラクティブ）

```tsx
const DotGrid: React.FC<{
  spacing?: number;
  dotSize?: number;
  color?: string;
  mouseRadius?: number;
}> = ({ spacing = 30, dotSize = 2, color = '#ffffff', mouseRadius = 100 }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mouseRef = useRef({ x: -1000, y: -1000 });

  useEffect(() => {
    const canvas = canvasRef.current!;
    const ctx = canvas.getContext('2d')!;
    let animId: number;

    const draw = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const cols = Math.ceil(canvas.offsetWidth / spacing);
      const rows = Math.ceil(canvas.offsetHeight / spacing);

      for (let row = 0; row < rows; row++) {
        for (let col = 0; col < cols; col++) {
          const x = col * spacing + spacing / 2;
          const y = row * spacing + spacing / 2;

          const dx = mouseRef.current.x - x;
          const dy = mouseRef.current.y - y;
          const dist = Math.sqrt(dx * dx + dy * dy);
          const influence = Math.max(0, 1 - dist / mouseRadius);

          // マウスに近いドットは大きく明るくなる
          const size = dotSize + influence * dotSize * 3;
          const alpha = 0.2 + influence * 0.8;

          ctx.globalAlpha = alpha;
          ctx.fillStyle = color;
          ctx.beginPath();
          ctx.arc(x, y, size, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      ctx.globalAlpha = 1;
      animId = requestAnimationFrame(draw);
    };
    draw();

    return () => cancelAnimationFrame(animId);
  }, [spacing, dotSize, color, mouseRadius]);

  return <canvas ref={canvasRef} className="absolute inset-0 w-full h-full" />;
};
```

---

## CSSSVG系

Beams, DarkVeil, GradientBlinds, Grainient, GridScan, LightRays, Orb, Squares等。
CSS animationとgradientだけで実現する軽量エフェクト。

### Grainient（グレイン付きグラデーション）

```tsx
const Grainient: React.FC<{
  color1?: string;
  color2?: string;
  grainOpacity?: number;
  animationSpeed?: number;
}> = ({ color1 = '#5227FF', color2 = '#FF9FFC', grainOpacity = 0.15, animationSpeed = 8 }) => (
  <div className="absolute inset-0 overflow-hidden">
    {/* アニメーショングラデーション */}
    <div
      className="absolute inset-0"
      style={{
        background: `linear-gradient(135deg, ${color1}, ${color2})`,
        backgroundSize: '400% 400%',
        animation: `gradientShift ${animationSpeed}s ease infinite`,
      }}
    />
    {/* SVGグレインオーバーレイ */}
    <svg className="absolute inset-0 w-full h-full pointer-events-none" style={{ opacity: grainOpacity }}>
      <filter id="grain-filter">
        <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" stitchTiles="stitch" />
      </filter>
      <rect width="100%" height="100%" filter="url(#grain-filter)" />
    </svg>
    <style>{`
      @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
      }
    `}</style>
  </div>
);
```

---

## Three.js R3F系

Galaxy, GridDistortion, Hyperspeed, Threads等。
`references/three-fiber-patterns.md` と併せて参照する。

### Galaxy パーティクルの構造

```tsx
// Galaxy: 渦巻き状にパーティクルを配置
const generateGalaxy = (count: number, arms: number, spread: number) => {
  const positions = new Float32Array(count * 3);
  const colors = new Float32Array(count * 3);

  for (let i = 0; i < count; i++) {
    const armIndex = i % arms;
    const armAngle = (armIndex / arms) * Math.PI * 2;
    const radius = Math.random() * spread;
    const spinAngle = radius * 0.5; // 距離に応じたスピン

    const randomness = (Math.random() - 0.5) * radius * 0.3;

    positions[i * 3] = Math.cos(armAngle + spinAngle) * radius + randomness;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 0.5; // Y軸の薄さ
    positions[i * 3 + 2] = Math.sin(armAngle + spinAngle) * radius + randomness;

    // 中心は青白く、外側は赤っぽく
    const colorRatio = radius / spread;
    colors[i * 3] = 0.5 + colorRatio * 0.5;
    colors[i * 3 + 1] = 0.3 + (1 - colorRatio) * 0.7;
    colors[i * 3 + 2] = 1.0 - colorRatio * 0.5;
  }

  return { positions, colors };
};
```

---

## 実装テンプレート

### 背景コンポーネントの共通ラッパー

全ての背景コンポーネントはこのラッパー構造に従う：

```tsx
interface BackgroundProps {
  className?: string;
  style?: React.CSSProperties;
  children?: React.ReactNode;
}

const BackgroundWrapper: React.FC<BackgroundProps & EffectSpecificProps> = ({
  className = '',
  style,
  children,
  ...effectProps
}) => {
  return (
    <div className={`relative overflow-hidden ${className}`} style={style}>
      {/* 背景エフェクト（z-0） */}
      <EffectComponent {...effectProps} />
      {/* コンテンツ（z-10） */}
      {children && (
        <div className="relative z-10">
          {children}
        </div>
      )}
    </div>
  );
};
```

使用例：
```tsx
<AuroraBackground color1="#1a0033" color2="#003366">
  <h1 className="text-6xl font-bold text-white">Welcome</h1>
</AuroraBackground>
```
