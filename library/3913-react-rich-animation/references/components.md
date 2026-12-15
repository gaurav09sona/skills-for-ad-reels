# Components カテゴリ リファレンス（35種）

インタラクティブなUIコンポーネント・カード・ナビゲーション・ギャラリーのパターン集。

## 目次
1. [カテゴリ概要](#カテゴリ概要)
2. [カード系](#カード系)
3. [ナビゲーション系](#ナビゲーション系)
4. [ギャラリー・カルーセル系](#ギャラリーカルーセル系)
5. [リスト・グリッド系](#リストグリッド系)
6. [実装テンプレート](#実装テンプレート)

---

## カテゴリ概要

| コンポーネント | ライブラリ | 説明 |
|-------------|----------|------|
| **AnimatedList** | Framer Motion | アイテムが順次アニメーションで出現するリスト |
| **BounceCards** | Framer Motion | バウンドしながら展開するカード群 |
| **BubbleMenu** | CSS + JS | バブル状に展開するメニュー |
| **CardNav** | Framer Motion | カードベースのナビゲーション |
| **CardSwap** | Framer Motion | スワイプでカードを入れ替える |
| **Carousel** | Framer Motion | 3Dカルーセル |
| **ChromaGrid** | CSS Grid + JS | 色彩豊かなグリッドレイアウト |
| **CircularGallery** | R3F + Three.js | 円形に配置された3Dギャラリー |
| **Counter** | JS Animation | アニメーション付きカウンター |
| **DecayCard** | CSS + JS | 崩壊エフェクト付きカード |
| **Dock** | Framer Motion | macOS風ドック |
| **DomeGallery** | R3F + Three.js | ドーム型3Dギャラリー |
| **ElasticSlider** | Framer Motion | ゴム風のスライダー |
| **FlowingMenu** | GSAP + CSS | フローイングメニュー |
| **FluidGlass** | CSS Backdrop | フロストガラスUI |
| **FlyingPosters** | R3F + Three.js | 空間を飛ぶポスター |
| **Folder** | CSS 3D Transform | フォルダー開閉アニメ |
| **GlassIcons** | CSS Backdrop | ガラス風アイコン |
| **GlassSurface** | CSS Backdrop | ガラスサーフェス |
| **GooeyNav** | SVG Filter | Gooey(ネバネバ)ナビゲーション |
| **InfiniteMenu** | Framer Motion | 無限スクロールメニュー |
| **Lanyard** | R3F + Three.js | 3Dランヤード/名札 |
| **MagicBento** | Framer Motion | マジックベントグリッド |
| **Masonry** | CSS/JS | メイソンリーレイアウト |
| **ModelViewer** | R3F + Three.js | 3Dモデルビューワー |
| **PillNav** | Framer Motion | ピル型ナビゲーション |
| **PixelCard** | Canvas 2D | ピクセル化エフェクト付きカード |
| **ProfileCard** | CSS 3D | プロフィールカード |
| **ReflectiveCard** | CSS | 反射エフェクト付きカード |
| **ScrollStack** | GSAP ScrollTrigger | スクロールでスタックするカード |
| **SpotlightCard** | CSS + JS | スポットライト追従カード |
| **Stack** | Framer Motion | スタック型カードUI |
| **StaggeredMenu** | Framer Motion | スタガード展開メニュー |
| **Stepper** | Framer Motion | ステップ進行UI |
| **TiltedCard** | CSS Transform | 傾斜付きカード |

---

## カード系

### TiltCard パターン（マウス追従3D傾斜）

```tsx
import { useRef, useState } from 'react';

interface TiltCardProps {
  children: React.ReactNode;
  maxTilt?: number;
  glare?: boolean;
  perspective?: number;
  className?: string;
}

const TiltCard: React.FC<TiltCardProps> = ({
  children,
  maxTilt = 15,
  glare = true,
  perspective = 1000,
  className = '',
}) => {
  const cardRef = useRef<HTMLDivElement>(null);
  const [transform, setTransform] = useState('');
  const [glareStyle, setGlareStyle] = useState({});

  const handleMouseMove = (e: React.MouseEvent) => {
    const card = cardRef.current;
    if (!card) return;

    const rect = card.getBoundingClientRect();
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    const mouseX = e.clientX - centerX;
    const mouseY = e.clientY - centerY;

    const rotateX = (-mouseY / (rect.height / 2)) * maxTilt;
    const rotateY = (mouseX / (rect.width / 2)) * maxTilt;

    setTransform(`perspective(${perspective}px) rotateX(${rotateX}deg) rotateY(${rotateY}deg)`);

    if (glare) {
      const glareX = ((e.clientX - rect.left) / rect.width) * 100;
      const glareY = ((e.clientY - rect.top) / rect.height) * 100;
      setGlareStyle({
        background: `radial-gradient(circle at ${glareX}% ${glareY}%, rgba(255,255,255,0.25), transparent 60%)`,
      });
    }
  };

  const handleMouseLeave = () => {
    setTransform('');
    setGlareStyle({});
  };

  return (
    <div
      ref={cardRef}
      className={`relative transition-transform duration-200 ${className}`}
      style={{ transform }}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
    >
      {children}
      {glare && (
        <div
          className="pointer-events-none absolute inset-0 rounded-inherit"
          style={glareStyle}
        />
      )}
    </div>
  );
};
```

### SpotlightCard パターン

```tsx
const SpotlightCard: React.FC<{
  children: React.ReactNode;
  spotlightColor?: string;
  spotlightSize?: number;
  className?: string;
}> = ({ children, spotlightColor = 'rgba(255,255,255,0.1)', spotlightSize = 200, className = '' }) => {
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });
  const [isHovered, setIsHovered] = useState(false);

  const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    setMousePos({ x: e.clientX - rect.left, y: e.clientY - rect.top });
  };

  return (
    <div
      className={`relative overflow-hidden ${className}`}
      onMouseMove={handleMouseMove}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      {/* スポットライト */}
      <div
        className="pointer-events-none absolute transition-opacity duration-300"
        style={{
          left: mousePos.x - spotlightSize / 2,
          top: mousePos.y - spotlightSize / 2,
          width: spotlightSize,
          height: spotlightSize,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${spotlightColor}, transparent 70%)`,
          opacity: isHovered ? 1 : 0,
        }}
      />
      {children}
    </div>
  );
};
```

### PixelCard パターン

```tsx
const PixelCard: React.FC<{
  children: React.ReactNode;
  pixelSize?: number;
  className?: string;
}> = ({ children, pixelSize = 8, className = '' }) => {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const [isHovered, setIsHovered] = useState(false);

  useEffect(() => {
    if (!isHovered || !canvasRef.current || !containerRef.current) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d')!;
    const rect = containerRef.current.getBoundingClientRect();
    canvas.width = rect.width;
    canvas.height = rect.height;

    let progress = 0;
    const animate = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const cols = Math.ceil(canvas.width / pixelSize);
      const rows = Math.ceil(canvas.height / pixelSize);

      for (let r = 0; r < rows; r++) {
        for (let c = 0; c < cols; c++) {
          if (Math.random() < progress) {
            ctx.fillStyle = `hsl(${(c + r) * 10}, 70%, 60%)`;
            ctx.fillRect(c * pixelSize, r * pixelSize, pixelSize - 1, pixelSize - 1);
          }
        }
      }

      progress += 0.02;
      if (progress < 1) requestAnimationFrame(animate);
    };
    animate();

    return () => { progress = 1; };
  }, [isHovered, pixelSize]);

  return (
    <div
      ref={containerRef}
      className={`relative ${className}`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      {children}
      <canvas
        ref={canvasRef}
        className="pointer-events-none absolute inset-0 z-10 transition-opacity"
        style={{ opacity: isHovered ? 1 : 0 }}
      />
    </div>
  );
};
```

---

## ナビゲーション系

### GooeyNav パターン（SVG Filter）

```tsx
const GooeyNav: React.FC<{
  items: { label: string; href: string }[];
  activeIndex?: number;
  className?: string;
}> = ({ items, activeIndex = 0, className = '' }) => {
  const [active, setActive] = useState(activeIndex);

  return (
    <>
      <svg style={{ position: 'absolute', width: 0, height: 0 }}>
        <filter id="gooey-nav">
          <feGaussianBlur in="SourceGraphic" stdDeviation="8" result="blur" />
          <feColorMatrix in="blur" mode="matrix"
            values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 20 -10"
            result="gooey"
          />
          <feComposite in="SourceGraphic" in2="gooey" operator="atop" />
        </filter>
      </svg>
      <nav className={`relative ${className}`} style={{ filter: 'url(#gooey-nav)' }}>
        <ul className="flex gap-2 relative">
          {items.map((item, i) => (
            <li key={i}>
              <button
                className={`px-6 py-3 rounded-full transition-colors duration-300 ${
                  active === i ? 'bg-indigo-600 text-white' : 'bg-gray-200 text-gray-700'
                }`}
                onClick={() => setActive(i)}
              >
                {item.label}
              </button>
            </li>
          ))}
        </ul>
      </nav>
    </>
  );
};
```

### Dock パターン（macOS風）

```tsx
import { motion, useMotionValue, useTransform, useSpring } from 'framer-motion';

const Dock: React.FC<{
  items: { icon: React.ReactNode; label: string }[];
  baseSize?: number;
  maxSize?: number;
  distance?: number;
}> = ({ items, baseSize = 48, maxSize = 80, distance = 140 }) => {
  const mouseX = useMotionValue(-Infinity);

  return (
    <motion.div
      className="flex items-end gap-2 rounded-2xl bg-white/10 backdrop-blur-lg px-4 pb-3 pt-2"
      onMouseMove={(e) => mouseX.set(e.pageX)}
      onMouseLeave={() => mouseX.set(-Infinity)}
    >
      {items.map((item, i) => (
        <DockIcon key={i} mouseX={mouseX} baseSize={baseSize} maxSize={maxSize} distance={distance}>
          {item.icon}
        </DockIcon>
      ))}
    </motion.div>
  );
};

const DockIcon: React.FC<{
  mouseX: any;
  children: React.ReactNode;
  baseSize: number;
  maxSize: number;
  distance: number;
}> = ({ mouseX, children, baseSize, maxSize, distance }) => {
  const ref = useRef<HTMLDivElement>(null);

  const distFromMouse = useTransform(mouseX, (val: number) => {
    const rect = ref.current?.getBoundingClientRect() ?? { x: 0, width: 0 };
    return val - rect.x - rect.width / 2;
  });

  const size = useTransform(distFromMouse, [-distance, 0, distance], [baseSize, maxSize, baseSize]);
  const springSize = useSpring(size, { mass: 0.1, stiffness: 150, damping: 12 });

  return (
    <motion.div
      ref={ref}
      className="flex items-center justify-center rounded-xl bg-white/20"
      style={{ width: springSize, height: springSize }}
    >
      {children}
    </motion.div>
  );
};
```

---

## ギャラリーカルーセル系

### ScrollStack パターン

```tsx
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

const ScrollStack: React.FC<{
  cards: { title: string; content: React.ReactNode; color: string }[];
}> = ({ cards }) => {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container) return;

    const cardEls = container.querySelectorAll('.stack-card');

    cardEls.forEach((card, i) => {
      if (i === 0) return; // 最初のカードは固定

      gsap.fromTo(card, {
        y: window.innerHeight,
        scale: 0.9,
      }, {
        y: 0,
        scale: 1,
        scrollTrigger: {
          trigger: container,
          start: `${i * 80}% top`,
          end: `${(i + 1) * 80}% top`,
          scrub: true,
          pin: false,
        },
      });
    });

    ScrollTrigger.create({
      trigger: container,
      start: 'top top',
      end: `+=${cards.length * 80}%`,
      pin: true,
    });

    return () => ScrollTrigger.getAll().forEach(t => t.kill());
  }, [cards.length]);

  return (
    <div ref={containerRef} className="relative h-screen">
      {cards.map((card, i) => (
        <div
          key={i}
          className="stack-card absolute inset-0 flex items-center justify-center rounded-3xl p-8"
          style={{ backgroundColor: card.color, zIndex: i }}
        >
          <div>
            <h2 className="text-4xl font-bold">{card.title}</h2>
            {card.content}
          </div>
        </div>
      ))}
    </div>
  );
};
```

### AnimatedList パターン

```tsx
import { AnimatePresence, motion } from 'framer-motion';

const AnimatedList: React.FC<{
  items: React.ReactNode[];
  stagger?: number;
  direction?: 'up' | 'down' | 'left' | 'right';
}> = ({ items, stagger = 0.1, direction = 'up' }) => {
  const variants = {
    up: { initial: { y: 20, opacity: 0 }, animate: { y: 0, opacity: 1 } },
    down: { initial: { y: -20, opacity: 0 }, animate: { y: 0, opacity: 1 } },
    left: { initial: { x: 20, opacity: 0 }, animate: { x: 0, opacity: 1 } },
    right: { initial: { x: -20, opacity: 0 }, animate: { x: 0, opacity: 1 } },
  }[direction];

  return (
    <AnimatePresence>
      {items.map((item, i) => (
        <motion.div
          key={i}
          initial={variants.initial}
          animate={variants.animate}
          exit={{ opacity: 0, scale: 0.95 }}
          transition={{ delay: i * stagger, duration: 0.4, ease: [0.25, 0.1, 0.25, 1] }}
        >
          {item}
        </motion.div>
      ))}
    </AnimatePresence>
  );
};
```

---

## リストグリッド系

### Masonry パターン

```tsx
const Masonry: React.FC<{
  items: React.ReactNode[];
  columns?: number;
  gap?: number;
  className?: string;
}> = ({ items, columns = 3, gap = 16, className = '' }) => {
  const [columnItems, setColumnItems] = useState<React.ReactNode[][]>([]);

  useEffect(() => {
    const cols: React.ReactNode[][] = Array.from({ length: columns }, () => []);
    items.forEach((item, i) => {
      cols[i % columns].push(item);
    });
    setColumnItems(cols);
  }, [items, columns]);

  return (
    <div className={`flex ${className}`} style={{ gap }}>
      {columnItems.map((col, i) => (
        <div key={i} className="flex-1 flex flex-col" style={{ gap }}>
          {col.map((item, j) => (
            <div key={j}>{item}</div>
          ))}
        </div>
      ))}
    </div>
  );
};
```

### MagicBento パターン

```tsx
import { motion } from 'framer-motion';

const MagicBento: React.FC<{
  items: { span: string; content: React.ReactNode }[];
  className?: string;
}> = ({ items, className = '' }) => {
  return (
    <div className={`grid grid-cols-4 auto-rows-[200px] gap-4 ${className}`}>
      {items.map((item, i) => (
        <motion.div
          key={i}
          className={`rounded-2xl bg-white/5 backdrop-blur-sm border border-white/10 p-6 overflow-hidden ${item.span}`}
          initial={{ opacity: 0, scale: 0.95 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true, margin: '-50px' }}
          transition={{ delay: i * 0.1, duration: 0.5 }}
          whileHover={{ scale: 1.02, transition: { duration: 0.2 } }}
        >
          {item.content}
        </motion.div>
      ))}
    </div>
  );
};

// 使用例：
// <MagicBento items={[
//   { span: 'col-span-2 row-span-2', content: <HeroContent /> },
//   { span: 'col-span-1', content: <StatsCard /> },
//   { span: 'col-span-1', content: <ChartCard /> },
// ]} />
```

---

## 実装テンプレート

### FluidGlass（フロストガラス）共通パターン

```tsx
interface GlassProps {
  blur?: number;
  opacity?: number;
  borderOpacity?: number;
  children: React.ReactNode;
  className?: string;
}

const FluidGlass: React.FC<GlassProps> = ({
  blur = 12,
  opacity = 0.1,
  borderOpacity = 0.2,
  children,
  className = '',
}) => (
  <div
    className={`rounded-2xl ${className}`}
    style={{
      background: `rgba(255, 255, 255, ${opacity})`,
      backdropFilter: `blur(${blur}px)`,
      WebkitBackdropFilter: `blur(${blur}px)`,
      border: `1px solid rgba(255, 255, 255, ${borderOpacity})`,
      boxShadow: '0 8px 32px rgba(0, 0, 0, 0.1)',
    }}
  >
    {children}
  </div>
);
```

### Stepper（ステップ進行）パターン

```tsx
import { motion, AnimatePresence } from 'framer-motion';

interface StepperProps {
  steps: { label: string; content: React.ReactNode }[];
  currentStep?: number;
  onStepChange?: (step: number) => void;
}

const Stepper: React.FC<StepperProps> = ({ steps, currentStep = 0, onStepChange }) => {
  const [step, setStep] = useState(currentStep);
  const [direction, setDirection] = useState(1);

  const goTo = (newStep: number) => {
    setDirection(newStep > step ? 1 : -1);
    setStep(newStep);
    onStepChange?.(newStep);
  };

  return (
    <div>
      {/* ステップインジケーター */}
      <div className="flex items-center justify-center gap-2 mb-8">
        {steps.map((s, i) => (
          <div key={i} className="flex items-center">
            <button
              onClick={() => goTo(i)}
              className={`w-10 h-10 rounded-full flex items-center justify-center text-sm font-bold transition-all duration-300 ${
                i <= step
                  ? 'bg-indigo-600 text-white scale-110'
                  : 'bg-gray-200 text-gray-500'
              }`}
            >
              {i + 1}
            </button>
            {i < steps.length - 1 && (
              <div className={`w-12 h-0.5 mx-1 transition-colors duration-300 ${
                i < step ? 'bg-indigo-600' : 'bg-gray-200'
              }`} />
            )}
          </div>
        ))}
      </div>

      {/* ステップコンテンツ */}
      <AnimatePresence mode="wait" custom={direction}>
        <motion.div
          key={step}
          custom={direction}
          initial={{ x: direction * 100, opacity: 0 }}
          animate={{ x: 0, opacity: 1 }}
          exit={{ x: -direction * 100, opacity: 0 }}
          transition={{ duration: 0.3, ease: [0.25, 0.1, 0.25, 1] }}
        >
          {steps[step].content}
        </motion.div>
      </AnimatePresence>
    </div>
  );
};
```
