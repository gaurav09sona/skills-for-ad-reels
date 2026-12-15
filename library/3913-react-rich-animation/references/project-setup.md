# プロジェクトセットアップガイド

React + Python（FastAPI/Flask）構成でリッチアニメーションコンポーネントを追加するためのセットアップ手順。

## 目次
1. [フロントエンド依存関係](#フロントエンド依存関係)
2. [インストールコマンド](#インストールコマンド)
3. [Vite設定](#vite設定)
4. [TypeScript設定](#typescript設定)
5. [Tailwind CSS設定](#tailwind-css設定)
6. [プロジェクト構造](#プロジェクト構造)
7. [Python バックエンド連携](#python-バックエンド連携)

---

## フロントエンド依存関係

### コア依存関係

| パッケージ | バージョン | 用途 |
|-----------|-----------|------|
| react | ^19.0.0 | UIライブラリ |
| react-dom | ^19.0.0 | DOM描画 |
| tailwindcss | ^4.0.0 | ユーティリティCSS |

### アニメーションライブラリ（必要なものを選択）

| パッケージ | バージョン | 用途 | サイズ |
|-----------|-----------|------|--------|
| motion | ^12.23.12 | Framer Motion (アニメーション全般) | ~35KB |
| gsap | ^3.13.0 | GreenSock (スクロール・テキストアニメ) | ~25KB |
| @gsap/react | ^2.1.2 | GSAP React統合 | ~2KB |
| three | ^0.167.1 | 3D描画エンジン | ~150KB |
| @react-three/fiber | ^9.3.0 | Three.js React統合 | ~45KB |
| @react-three/drei | ^10.0.0 | R3F ヘルパー | ~80KB |
| @react-three/rapier | ^2.0.0 | 物理演算 | ~200KB |
| @react-three/postprocessing | ^3.0.0 | ポストプロセス | ~50KB |
| ogl | ^1.0.11 | 軽量WebGL | ~30KB |
| @use-gesture/react | ^10.3.1 | ジェスチャー | ~10KB |
| @react-spring/web | ^9.7.5 | Spring物理アニメ | ~20KB |

### 開発依存関係

| パッケージ | バージョン | 用途 |
|-----------|-----------|------|
| typescript | ^5.7.0 | 型システム |
| @types/react | ^19.0.0 | React型定義 |
| @types/three | ^0.167.0 | Three.js型定義 |
| vite | ^6.0.0 | ビルドツール |
| @vitejs/plugin-react | ^4.3.0 | React Viteプラグイン |

---

## インストールコマンド

### 最小構成（CSS/Framer Motionアニメーションのみ）

```bash
npm install motion
```

### テキスト＋スクロールアニメーション追加

```bash
npm install gsap @gsap/react
```

### 3Dエフェクト追加

```bash
npm install three @react-three/fiber @react-three/drei
npm install -D @types/three
```

### WebGL背景エフェクト追加

```bash
npm install ogl
```

### インタラクションアニメーション追加

```bash
npm install @use-gesture/react @react-spring/web
```

### フル構成（全ライブラリ）

```bash
npm install motion gsap @gsap/react three @react-three/fiber @react-three/drei ogl @use-gesture/react @react-spring/web

npm install -D @types/three
```

### オプション（必要に応じて）

```bash
# 物理演算ボールプール等
npm install @react-three/rapier

# ポストプロセス（Bloom, ChromaticAberration等）
npm install @react-three/postprocessing
```

---

## Vite設定

### vite.config.ts

```ts
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      '@components': path.resolve(__dirname, './src/components'),
      '@animations': path.resolve(__dirname, './src/components/animations'),
    },
  },
  optimizeDeps: {
    // Three.jsの事前バンドル最適化
    include: ['three', 'three/examples/jsm/controls/OrbitControls'],
  },
  build: {
    // コード分割でアニメーションライブラリを分離
    rollupOptions: {
      output: {
        manualChunks: {
          'three-vendor': ['three', '@react-three/fiber', '@react-three/drei'],
          'animation-vendor': ['motion', 'gsap'],
        },
      },
    },
  },
});
```

---

## TypeScript設定

### tsconfig.json の追加設定

```json
{
  "compilerOptions": {
    "jsx": "react-jsx",
    "moduleResolution": "bundler",
    "paths": {
      "@/*": ["./src/*"],
      "@components/*": ["./src/components/*"],
      "@animations/*": ["./src/components/animations/*"]
    },
    "types": ["vite/client"]
  }
}
```

### グローバル型定義（src/types/global.d.ts）

```ts
// OGLの型定義（型定義がない場合）
declare module 'ogl' {
  export class Renderer {
    constructor(options?: { dpr?: number; alpha?: boolean });
    gl: WebGLRenderingContext;
    setSize(width: number, height: number): void;
    render(options: { scene: any; camera?: any }): void;
  }
  export class Camera {
    constructor(gl: WebGLRenderingContext, options?: { fov?: number });
    position: { z: number; x: number; y: number };
    perspective(options: { aspect: number }): void;
  }
  export class Geometry {
    constructor(gl: WebGLRenderingContext, attributes: Record<string, { size: number; data: Float32Array }>);
  }
  export class Program {
    constructor(gl: WebGLRenderingContext, options: {
      vertex: string;
      fragment: string;
      uniforms?: Record<string, { value: any }>;
      transparent?: boolean;
      depthWrite?: boolean;
    });
  }
  export class Mesh {
    constructor(gl: WebGLRenderingContext, options: {
      geometry: Geometry;
      program: Program;
      mode?: number;
    });
    rotation: { x: number; y: number; z: number };
  }
  export class Color {
    constructor(color: string | number);
  }
  export class Vec3 {
    set(x: number, y: number, z: number): void;
    lerp(target: Vec3, alpha: number): void;
  }
  export class Polyline {
    constructor(gl: WebGLRenderingContext, options: {
      points: Vec3[];
      vertex?: string;
      fragment?: string;
      uniforms?: Record<string, { value: any }>;
    });
    mesh: Mesh;
  }
}
```

---

## Tailwind CSS設定

### Tailwind v4（推奨）

```css
/* src/index.css */
@import 'tailwindcss';

/* アニメーション用カスタムユーティリティ */
@theme {
  --animate-fade-in: fade-in 0.5s ease-out;
  --animate-slide-up: slide-up 0.5s ease-out;
  --animate-scale-in: scale-in 0.3s ease-out;
}

@keyframes fade-in {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slide-up {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes scale-in {
  from { opacity: 0; transform: scale(0.9); }
  to { opacity: 1; transform: scale(1); }
}
```

### Tailwind v3（互換）

```js
// tailwind.config.js
module.exports = {
  content: ['./src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      animation: {
        'fade-in': 'fade-in 0.5s ease-out',
        'slide-up': 'slide-up 0.5s ease-out',
        'scale-in': 'scale-in 0.3s ease-out',
      },
      keyframes: {
        'fade-in': {
          from: { opacity: '0' },
          to: { opacity: '1' },
        },
        'slide-up': {
          from: { opacity: '0', transform: 'translateY(20px)' },
          to: { opacity: '1', transform: 'translateY(0)' },
        },
        'scale-in': {
          from: { opacity: '0', transform: 'scale(0.9)' },
          to: { opacity: '1', transform: 'scale(1)' },
        },
      },
    },
  },
};
```

---

## プロジェクト構造

```
frontend/
├── src/
│   ├── components/
│   │   ├── animations/          # Animationsカテゴリ
│   │   │   ├── Antigravity.tsx
│   │   │   ├── BlobCursor.tsx
│   │   │   └── ...
│   │   ├── backgrounds/         # Backgroundsカテゴリ
│   │   │   ├── Aurora.tsx
│   │   │   ├── Particles.tsx
│   │   │   └── ...
│   │   ├── text-animations/     # TextAnimationsカテゴリ
│   │   │   ├── SplitText.tsx
│   │   │   ├── TypeWriter.tsx
│   │   │   └── ...
│   │   └── ui/                  # Componentsカテゴリ
│   │       ├── TiltCard.tsx
│   │       ├── Dock.tsx
│   │       └── ...
│   ├── hooks/                   # 共通フック
│   │   ├── useMousePosition.ts
│   │   ├── useInView.ts
│   │   └── useReducedMotion.ts
│   ├── utils/                   # ユーティリティ
│   │   ├── colors.ts
│   │   └── webgl.ts
│   ├── types/
│   │   └── global.d.ts
│   ├── App.tsx
│   └── main.tsx
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js (v3) / index.css (v4)
```

### 共通フック例

```tsx
// hooks/useMousePosition.ts
import { useState, useEffect } from 'react';

export const useMousePosition = () => {
  const [position, setPosition] = useState({ x: 0, y: 0 });

  useEffect(() => {
    const handleMove = (e: MouseEvent) => {
      setPosition({ x: e.clientX, y: e.clientY });
    };
    window.addEventListener('mousemove', handleMove);
    return () => window.removeEventListener('mousemove', handleMove);
  }, []);

  return position;
};

// hooks/useReducedMotion.ts
import { useState, useEffect } from 'react';

export const useReducedMotion = () => {
  const [reduced, setReduced] = useState(false);

  useEffect(() => {
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    setReduced(mq.matches);
    const handler = (e: MediaQueryListEvent) => setReduced(e.matches);
    mq.addEventListener('change', handler);
    return () => mq.removeEventListener('change', handler);
  }, []);

  return reduced;
};

// hooks/useInView.ts
import { useState, useEffect, useRef } from 'react';

export const useInView = (options?: IntersectionObserverInit) => {
  const ref = useRef<HTMLElement>(null);
  const [isInView, setIsInView] = useState(false);

  useEffect(() => {
    if (!ref.current) return;
    const observer = new IntersectionObserver(
      ([entry]) => setIsInView(entry.isIntersecting),
      { threshold: 0.5, ...options }
    );
    observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);

  return { ref, isInView };
};
```

---

## Python バックエンド連携

### FastAPI + React SPA構成

```
project/
├── backend/
│   ├── main.py           # FastAPIアプリ
│   ├── requirements.txt
│   └── ...
├── frontend/
│   ├── src/
│   ├── package.json
│   └── ...
└── docker-compose.yml (オプション)
```

### FastAPIでSPAを配信

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()

# APIルート
@app.get("/api/health")
async def health():
    return {"status": "ok"}

# フロントエンドの静的ファイルを配信
app.mount("/assets", StaticFiles(directory="../frontend/dist/assets"), name="assets")

@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    return FileResponse("../frontend/dist/index.html")
```

### 開発時のCORS設定

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Viteのプロキシ設定（開発時）

```ts
// vite.config.ts に追加
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
```
