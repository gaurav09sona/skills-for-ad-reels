# OGL + 生WebGL パターン

ReactBitsのRibbons, SplashCursor, Particles等で使われる軽量WebGLパターン集。

## 目次
1. [OGL基本構造](#ogl基本構造)
2. [Ribbonsパターン](#ribbonsパターン)
3. [SplashCursorパターン](#splashcursorパターン)
4. [Particles（OGL版）パターン](#particlesogl版パターン)
5. [生WebGLシェーダー](#生webglシェーダー)
6. [ユーティリティ](#ユーティリティ)

---

## OGL基本構造

OGL（Minimal WebGL Library）は Three.js より軽量な WebGL ライブラリ。
バンドルサイズが小さく、シェーダーの記述が直感的。

```tsx
import { useEffect, useRef } from 'react';

interface OGLComponentProps {
  className?: string;
  color?: string;
}

const OGLComponent: React.FC<OGLComponentProps> = ({ className = '', color = '#5227FF' }) => {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    // OGLを動的インポート（バンドルサイズ削減）
    import('ogl').then(({ Renderer, Camera, Geometry, Program, Mesh, Color }) => {
      const renderer = new Renderer({
        dpr: Math.min(window.devicePixelRatio, 2),
        alpha: true,
      });
      const gl = renderer.gl;
      container.appendChild(gl.canvas);
      gl.clearColor(0, 0, 0, 0);

      const camera = new Camera(gl, { fov: 35 });
      camera.position.z = 5;

      const resize = () => {
        renderer.setSize(container.offsetWidth, container.offsetHeight);
        camera.perspective({
          aspect: container.offsetWidth / container.offsetHeight,
        });
      };
      resize();
      window.addEventListener('resize', resize);

      // ジオメトリ、プログラム、メッシュの設定...
      const geometry = new Geometry(gl, {
        position: { size: 3, data: new Float32Array([/* 頂点データ */]) },
      });

      const program = new Program(gl, {
        vertex: `
          attribute vec3 position;
          uniform mat4 modelViewMatrix;
          uniform mat4 projectionMatrix;
          void main() {
            gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
          }
        `,
        fragment: `
          precision highp float;
          uniform vec3 uColor;
          void main() {
            gl_FragColor = vec4(uColor, 1.0);
          }
        `,
        uniforms: {
          uColor: { value: new Color(color) },
        },
      });

      const mesh = new Mesh(gl, { geometry, program });

      let animId: number;
      const update = (t: number) => {
        animId = requestAnimationFrame(update);
        mesh.rotation.y = t * 0.001;
        renderer.render({ scene: mesh, camera });
      };
      animId = requestAnimationFrame(update);

      return () => {
        cancelAnimationFrame(animId);
        window.removeEventListener('resize', resize);
        container.removeChild(gl.canvas);
        gl.getExtension('WEBGL_lose_context')?.loseContext();
      };
    });
  }, [color]);

  return <div ref={containerRef} className={`absolute inset-0 ${className}`} />;
};
```

---

## Ribbonsパターン

マウスに追従するリボンのWebGL描画。

```tsx
// Ribbonsの核心：ポイント配列とメッシュストリップ
const createRibbon = (gl: any, Polyline: any, Color: any) => {
  const count = 20; // リボンの節数
  const points = Array.from({ length: count }, () => new (globalThis as any).Vec3());

  const polyline = new Polyline(gl, {
    points,
    vertex: `
      precision highp float;
      attribute vec3 position;
      attribute vec3 next;
      attribute vec3 prev;
      attribute vec2 uv;
      attribute float side;

      uniform vec2 uResolution;
      uniform float uDPR;
      uniform float uThickness;
      uniform mat4 projectionMatrix;
      uniform mat4 modelViewMatrix;

      varying vec2 vUv;

      void main() {
        vUv = uv;

        vec4 currentProjected = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        vec4 prevProjected = projectionMatrix * modelViewMatrix * vec4(prev, 1.0);
        vec4 nextProjected = projectionMatrix * modelViewMatrix * vec4(next, 1.0);

        vec2 currentScreen = currentProjected.xy / currentProjected.w * uResolution * 0.5;
        vec2 prevScreen = prevProjected.xy / prevProjected.w * uResolution * 0.5;
        vec2 nextScreen = nextProjected.xy / nextProjected.w * uResolution * 0.5;

        float len = uThickness * uDPR;
        vec2 dir = vec2(0.0);
        if (currentScreen == prevScreen) dir = normalize(nextScreen - currentScreen);
        else if (currentScreen == nextScreen) dir = normalize(currentScreen - prevScreen);
        else {
          vec2 dirA = normalize(currentScreen - prevScreen);
          vec2 dirB = normalize(nextScreen - currentScreen);
          dir = normalize(dirA + dirB);
          float miter = 1.0 / max(dot(dir, normalize(nextScreen - currentScreen)), 0.5);
          len *= miter;
        }

        vec2 normal = vec2(-dir.y, dir.x);
        normal *= len * side;
        currentProjected.xy += normal / uResolution * currentProjected.w;
        gl_Position = currentProjected;
      }
    `,
    fragment: `
      precision highp float;
      uniform vec3 uColor;
      varying vec2 vUv;
      void main() {
        gl_FragColor = vec4(uColor, (1.0 - vUv.y) * 0.8);
      }
    `,
    uniforms: {
      uColor: { value: new Color('#5227FF') },
      uThickness: { value: 20 },
    },
  });

  return { polyline, points };
};
```

### マウス追従のリボン更新ロジック

```tsx
const updateRibbonPoints = (
  points: any[],
  mouse: { x: number; y: number },
  spring: number
) => {
  // 先頭のポイントはマウス位置に追従
  const tmp = new (globalThis as any).Vec3();
  tmp.set(mouse.x, mouse.y, 0);

  // 各ポイントは前のポイントにスプリングで追従
  for (let i = points.length - 1; i >= 0; i--) {
    if (i === 0) {
      points[i].lerp(tmp, spring);
    } else {
      points[i].lerp(points[i - 1], spring);
    }
  }
};
```

---

## SplashCursorパターン

マウス位置で水しぶきのようなシェーダーエフェクトを生成。

```tsx
// 流体シミュレーションの核心（Navier-Stokesベース）
// FBO（FrameBuffer Object）を使ったピンポン手法

const createFluidSimulation = (gl: WebGL2RenderingContext) => {
  // 2つのFBOを交互に使う（読み取り/書き込み）
  const createFBO = (w: number, h: number) => {
    const texture = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, texture);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);

    const fbo = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, texture, 0);

    return { texture, fbo, width: w, height: h };
  };

  // 速度場、圧力場、色場のFBOを作成
  const velocityFBO = {
    read: createFBO(256, 256),
    write: createFBO(256, 256),
    swap() { [this.read, this.write] = [this.write, this.read]; },
  };

  return { velocityFBO };
};
```

---

## Particlesogl版パターン

OGLを使ったGPUパーティクルシステム。

```tsx
const createParticleSystem = (gl: any, Geometry: any, Program: any, Mesh: any, count: number) => {
  const positions = new Float32Array(count * 3);
  const randoms = new Float32Array(count * 4);

  for (let i = 0; i < count; i++) {
    positions[i * 3] = (Math.random() - 0.5) * 20;
    positions[i * 3 + 1] = (Math.random() - 0.5) * 20;
    positions[i * 3 + 2] = (Math.random() - 0.5) * 10;

    randoms[i * 4] = Math.random();
    randoms[i * 4 + 1] = Math.random();
    randoms[i * 4 + 2] = Math.random();
    randoms[i * 4 + 3] = Math.random();
  }

  const geometry = new Geometry(gl, {
    position: { size: 3, data: positions },
    random: { size: 4, data: randoms },
  });

  const program = new Program(gl, {
    vertex: `
      attribute vec3 position;
      attribute vec4 random;
      uniform mat4 modelViewMatrix;
      uniform mat4 projectionMatrix;
      uniform float uTime;
      varying vec4 vRandom;

      void main() {
        vRandom = random;
        vec3 pos = position;
        pos.x += sin(uTime * random.x * 2.0 + random.y * 6.28) * 0.5;
        pos.y += cos(uTime * random.z * 2.0 + random.w * 6.28) * 0.5;

        vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
        gl_PointSize = (random.x * 5.0 + 2.0) * (100.0 / -mvPosition.z);
        gl_Position = projectionMatrix * mvPosition;
      }
    `,
    fragment: `
      precision highp float;
      uniform vec3 uColor;
      varying vec4 vRandom;

      void main() {
        float d = length(gl_PointCoord - 0.5);
        if (d > 0.5) discard;
        float alpha = smoothstep(0.5, 0.2, d);
        gl_FragColor = vec4(uColor, alpha * 0.8);
      }
    `,
    uniforms: {
      uTime: { value: 0 },
      uColor: { value: [0.32, 0.15, 1.0] },
    },
    transparent: true,
    depthWrite: false,
  });

  const mesh = new Mesh(gl, { mode: gl.POINTS, geometry, program });
  return mesh;
};
```

---

## 生WebGLシェーダー

OGLを使わず、生のWebGL APIでシェーダーを描画するパターン。

### シェーダーコンパイルユーティリティ

```tsx
const compileShader = (gl: WebGLRenderingContext, type: number, source: string): WebGLShader => {
  const shader = gl.createShader(type)!;
  gl.shaderSource(shader, source);
  gl.compileShader(shader);

  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    console.error('Shader compile error:', gl.getShaderInfoLog(shader));
    gl.deleteShader(shader);
    throw new Error('Shader compilation failed');
  }
  return shader;
};

const createProgram = (
  gl: WebGLRenderingContext,
  vertexShader: WebGLShader,
  fragmentShader: WebGLShader
): WebGLProgram => {
  const program = gl.createProgram()!;
  gl.attachShader(program, vertexShader);
  gl.attachShader(program, fragmentShader);
  gl.linkProgram(program);

  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    console.error('Program link error:', gl.getProgramInfoLog(program));
    throw new Error('Program linking failed');
  }
  return program;
};
```

### フルスクリーンシェーダーテンプレート

```tsx
const FullscreenShader: React.FC<{
  fragmentShader: string;
  uniforms?: Record<string, { type: string; value: any }>;
  className?: string;
}> = ({ fragmentShader, uniforms = {}, className = '' }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current!;
    const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
    if (!gl) return;

    const vertSrc = `
      attribute vec2 position;
      varying vec2 vUv;
      void main() {
        vUv = position * 0.5 + 0.5;
        gl_Position = vec4(position, 0.0, 1.0);
      }
    `;

    const vert = compileShader(gl, gl.VERTEX_SHADER, vertSrc);
    const frag = compileShader(gl, gl.FRAGMENT_SHADER, fragmentShader);
    const program = createProgram(gl, vert, frag);

    // フルスクリーン四角形
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 1,-1, -1,1, 1,1]), gl.STATIC_DRAW);

    const posLoc = gl.getAttribLocation(program, 'position');
    gl.enableVertexAttribArray(posLoc);
    gl.vertexAttribPointer(posLoc, 2, gl.FLOAT, false, 0, 0);

    const timeLoc = gl.getUniformLocation(program, 'uTime');
    const resLoc = gl.getUniformLocation(program, 'uResolution');

    const resize = () => {
      canvas.width = canvas.offsetWidth * window.devicePixelRatio;
      canvas.height = canvas.offsetHeight * window.devicePixelRatio;
    };
    resize();

    const observer = new ResizeObserver(resize);
    observer.observe(canvas);

    let animId: number;
    const startTime = performance.now();

    const render = () => {
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.useProgram(program);
      gl.uniform1f(timeLoc, (performance.now() - startTime) / 1000);
      gl.uniform2f(resLoc, canvas.width, canvas.height);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      animId = requestAnimationFrame(render);
    };
    render();

    return () => {
      cancelAnimationFrame(animId);
      observer.disconnect();
    };
  }, [fragmentShader]);

  return <canvas ref={canvasRef} className={`w-full h-full ${className}`} />;
};
```

---

## ユーティリティ

### 色変換ヘルパー

```tsx
const hexToRGB = (hex: string): [number, number, number] => {
  const r = parseInt(hex.slice(1, 3), 16) / 255;
  const g = parseInt(hex.slice(3, 5), 16) / 255;
  const b = parseInt(hex.slice(5, 7), 16) / 255;
  return [r, g, b];
};

const hexToVec3 = (hex: string): string => {
  const [r, g, b] = hexToRGB(hex);
  return `vec3(${r.toFixed(3)}, ${g.toFixed(3)}, ${b.toFixed(3)})`;
};
```

### WebGLコンテキストのクリーンアップ

```tsx
const cleanupWebGL = (gl: WebGLRenderingContext, canvas: HTMLCanvasElement) => {
  const ext = gl.getExtension('WEBGL_lose_context');
  if (ext) ext.loseContext();
  canvas.width = 0;
  canvas.height = 0;
};
```
