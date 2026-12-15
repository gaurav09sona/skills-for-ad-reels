# Animations カテゴリ リファレンス（29種）

インタラクティブなアニメーション・カーソルエフェクト・動的UI要素のパターン集。

## 目次
1. [カテゴリ概要と選定ガイド](#カテゴリ概要)
2. [パーティクル・磁力系](#パーティクル磁力系)
3. [カーソル追従系](#カーソル追従系)
4. [テキストエフェクト系](#テキストエフェクト系)
5. [オーバーレイ・環境系](#オーバーレイ環境系)
6. [実装テンプレート](#実装テンプレート)

---

## カテゴリ概要

| コンポーネント | ライブラリ | 難易度 | 説明 |
|-------------|----------|-------|------|
| **Antigravity** | R3F + Three.js | ★★★ | マウスに引き寄せられるパーティクルリング |
| **BlobCursor** | CSS/Canvas | ★★ | マウスに追従する流体状カーソル |
| **CircularText** | CSS Transform | ★ | 円形に配置されたテキスト |
| **ClickSpark** | Canvas 2D | ★★ | クリック時のスパークエフェクト |
| **Crosshair** | CSS | ★ | カスタムクロスヘアカーソル |
| **DNAHelix** | R3F + Three.js | ★★★ | DNA二重螺旋の3Dアニメーション |
| **Dock** | Framer Motion | ★★ | macOS風ドックUI |
| **FairyDust** | Canvas 2D | ★★ | カーソルに付いてくるキラキラエフェクト |
| **FollowCursor** | CSS Transform | ★ | カーソル追従要素 |
| **FuzzyOverlay** | CSS/SVG Filter | ★ | ノイズ/グレインオーバーレイ |
| **GradientCursor** | CSS | ★ | グラデーションカーソル |
| **GridBeam** | CSS/Canvas | ★★ | グリッド上を走るビーム |
| **LiquidTrail** | WebGL/Canvas | ★★★ | 液体状のカーソルトレイル |
| **MagnetLines** | Canvas 2D | ★★ | マウスに引き寄せられる線 |
| **Noise** | GLSL Shader | ★★ | パーリンノイズアニメーション |
| **OrbitingCircles** | CSS Animation | ★ | 軌道を描く円 |
| **PixelTrail** | Canvas 2D | ★★ | ピクセル状のカーソルトレイル |
| **Ribbons** | WebGL (OGL) | ★★★ | マウスに追従するリボン |
| **RollingGallery** | Framer Motion | ★★ | スクロールで回転するギャラリー |
| **ShinyText** | CSS Animation | ★ | 光沢テキスト |
| **SparklesText** | Canvas/CSS | ★★ | テキスト周りのスパークル |
| **SplashCursor** | WebGL Shader | ★★★ | 水しぶきカーソルエフェクト |
| **SpringText** | Framer Motion | ★★ | バネ物理テキスト |
| **SquishyMouse** | Framer Motion | ★★ | マウスで押し潰される要素 |
| **TextCurve** | SVG Path | ★★ | カーブに沿ったテキスト |
| **TextPressure** | Variable Fonts | ★★ | マウス圧力でフォント変化 |
| **TiltCard** | CSS Transform | ★★ | マウス位置で傾くカード |
| **Trail** | Framer Motion | ★ | 要素のトレイルエフェクト |
| **Wobble** | CSS Animation | ★ | ゆらゆら揺れるアニメーション |

---

## パーティクル磁力系

### Antigravity パターン

マウスに引き寄せられ、リング状に整列するパーティクル。ReactBitsの代表的なコンポーネント。

**実装の核心：**
- `instancedMesh` で数百のパーティクルを1ドローコールで描画
- マウス位置と各パーティクルの距離で「磁力圏内」かを判定
- 磁力圏内のパーティクルはリング状の目標位置に `lerp` で移動
- リングに波動（`sin(t * waveSpeed + angle)`）を加えて有機的な動きを表現

**Props設計の典型：**
```tsx
interface AntigravityProps {
  count?: number;           // パーティクル数
  magnetRadius?: number;    // 磁力の有効半径
  ringRadius?: number;      // リングの半径
  waveSpeed?: number;       // 波動の速度
  waveAmplitude?: number;   // 波動の振幅
  particleSize?: number;    // パーティクルサイズ
  lerpSpeed?: number;       // 移動の滑らかさ（0〜1）
  color?: string;           // カラー
  autoAnimate?: boolean;    // マウス非操作時の自動アニメ
  particleShape?: 'capsule' | 'sphere' | 'box' | 'tetrahedron';
}
```

### MagnetLines パターン

Canvas 2Dでマウスに反応する線を描画。

```tsx
const MagnetLines: React.FC = () => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const mouseRef = useRef({ x: 0, y: 0 });

  useEffect(() => {
    const canvas = canvasRef.current!;
    const ctx = canvas.getContext('2d')!;
    const lines: Line[] = initializeLines(canvas.width, canvas.height);

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      lines.forEach(line => {
        const dx = mouseRef.current.x - line.x;
        const dy = mouseRef.current.y - line.y;
        const dist = Math.sqrt(dx * dx + dy * dy);
        const angle = Math.atan2(dy, dx);

        // 距離に応じて線の角度をマウス方向に傾ける
        const influence = Math.max(0, 1 - dist / magnetRadius);
        line.currentAngle += (angle - line.currentAngle) * influence * 0.1;

        drawLine(ctx, line);
      });
      requestAnimationFrame(animate);
    };
    animate();
  }, []);

  return <canvas ref={canvasRef} />;
};
```

---

## カーソル追従系

### BlobCursor パターン

SVGフィルタまたはCanvasで流体状のカーソルを作成。

```tsx
// SVGフィルタアプローチ（軽量）
const BlobCursor: React.FC = () => {
  return (
    <>
      <svg style={{ position: 'absolute', width: 0, height: 0 }}>
        <filter id="goo">
          <feGaussianBlur in="SourceGraphic" stdDeviation="10" result="blur" />
          <feColorMatrix in="blur" mode="matrix"
            values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 18 -7" result="goo" />
        </filter>
      </svg>
      <div style={{ filter: 'url(#goo)' }}>
        {/* ブロブ要素群 - マウス追従 */}
      </div>
    </>
  );
};
```

### Ribbons パターン（OGL / WebGL）

WebGLでマウスに追従するリボンを描画。`references/ogl-webgl-patterns.md` を参照。

---

## テキストエフェクト系

### TextPressure パターン

Variable Fontsのaxes（`wght`, `wdth`等）をマウス位置で動的に変更。

```tsx
const TextPressure: React.FC<{ text: string }> = ({ text }) => {
  const containerRef = useRef<HTMLDivElement>(null);

  const handleMouseMove = (e: React.MouseEvent) => {
    const chars = containerRef.current?.querySelectorAll('.char');
    chars?.forEach((char) => {
      const rect = char.getBoundingClientRect();
      const dist = Math.sqrt(
        (e.clientX - rect.left - rect.width / 2) ** 2 +
        (e.clientY - rect.top - rect.height / 2) ** 2
      );
      const weight = Math.max(100, Math.min(900, 900 - dist * 2));
      (char as HTMLElement).style.fontVariationSettings = `'wght' ${weight}`;
    });
  };

  return (
    <div ref={containerRef} onMouseMove={handleMouseMove}>
      {text.split('').map((char, i) => (
        <span key={i} className="char inline-block transition-all duration-100">
          {char}
        </span>
      ))}
    </div>
  );
};
```

---

## オーバーレイ環境系

### FuzzyOverlay パターン

SVGフィルタでノイズグレインを全画面に重ねる。

```tsx
const FuzzyOverlay: React.FC<{ opacity?: number }> = ({ opacity = 0.15 }) => (
  <div
    className="pointer-events-none fixed inset-0 z-50"
    style={{ opacity }}
  >
    <svg width="100%" height="100%">
      <filter id="noise">
        <feTurbulence
          type="fractalNoise"
          baseFrequency="0.8"
          numOctaves="4"
          stitchTiles="stitch"
        />
      </filter>
      <rect width="100%" height="100%" filter="url(#noise)" />
    </svg>
  </div>
);
```

---

## 実装テンプレート

### Canvas 2D カーソルエフェクトの汎用テンプレート

ClickSpark, FairyDust, PixelTrail 等に共通する構造。

```tsx
interface CursorEffectProps {
  color?: string;
  size?: number;
  duration?: number;
  children: React.ReactNode;
}

const CursorEffect: React.FC<CursorEffectProps> = ({
  color = '#FFD700',
  size = 20,
  duration = 500,
  children,
}) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const particlesRef = useRef<Particle[]>([]);
  const animationRef = useRef<number>();

  useEffect(() => {
    const canvas = canvasRef.current!;
    const ctx = canvas.getContext('2d')!;

    const resizeCanvas = () => {
      canvas.width = canvas.offsetWidth;
      canvas.height = canvas.offsetHeight;
    };
    resizeCanvas();

    const observer = new ResizeObserver(resizeCanvas);
    observer.observe(canvas);

    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);

      particlesRef.current = particlesRef.current.filter(p => {
        p.life -= 1 / (duration / 16.67);
        if (p.life <= 0) return false;

        p.x += p.vx;
        p.y += p.vy;
        p.vy += 0.1; // 重力

        ctx.globalAlpha = p.life;
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, size * p.life, 0, Math.PI * 2);
        ctx.fill();
        return true;
      });

      animationRef.current = requestAnimationFrame(animate);
    };
    animate();

    return () => {
      cancelAnimationFrame(animationRef.current!);
      observer.disconnect();
    };
  }, [color, size, duration]);

  const handleClick = (e: React.MouseEvent) => {
    const rect = canvasRef.current!.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;

    for (let i = 0; i < 12; i++) {
      const angle = (Math.PI * 2 * i) / 12;
      particlesRef.current.push({
        x, y,
        vx: Math.cos(angle) * (2 + Math.random() * 3),
        vy: Math.sin(angle) * (2 + Math.random() * 3),
        life: 1,
      });
    }
  };

  return (
    <div className="relative" onClick={handleClick}>
      {children}
      <canvas
        ref={canvasRef}
        className="pointer-events-none absolute inset-0 z-10"
      />
    </div>
  );
};
```
