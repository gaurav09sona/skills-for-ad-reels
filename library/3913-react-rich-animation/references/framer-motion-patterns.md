# Framer Motion + ジェスチャー パターン

ReactBitsのDock, AnimatedList, FallingText, ScrollVelocity等で使われるFramer Motionパターン集。

## 目次
1. [基本構造](#基本構造)
2. [AnimatePresence パターン](#animatepresence-パターン)
3. [ジェスチャー・インタラクション](#ジェスチャーインタラクション)
4. [スクロール連動](#スクロール連動)
5. [レイアウトアニメーション](#レイアウトアニメーション)
6. [Spring物理](#spring物理)
7. [パフォーマンスガイド](#パフォーマンスガイド)

---

## 基本構造

### セットアップ

```tsx
import { motion, AnimatePresence } from 'framer-motion';
// または motion ライブラリから
import { motion, AnimatePresence, useMotionValue, useTransform, useSpring } from 'motion/react';
```

### 基本的なアニメーション

```tsx
const FadeIn: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    exit={{ opacity: 0, y: -20 }}
    transition={{ duration: 0.5, ease: [0.25, 0.1, 0.25, 1] }}
  >
    {children}
  </motion.div>
);
```

### Variants パターン

```tsx
const containerVariants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: {
      staggerChildren: 0.1,
      delayChildren: 0.2,
    },
  },
};

const itemVariants = {
  hidden: { opacity: 0, y: 30 },
  visible: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.5, ease: 'easeOut' },
  },
};

const StaggeredList: React.FC<{ items: string[] }> = ({ items }) => (
  <motion.ul variants={containerVariants} initial="hidden" animate="visible">
    {items.map((item, i) => (
      <motion.li key={i} variants={itemVariants}>
        {item}
      </motion.li>
    ))}
  </motion.ul>
);
```

---

## AnimatePresence パターン

### AnimatedList（要素の追加・削除アニメーション）

```tsx
import { AnimatePresence, motion } from 'framer-motion';

interface AnimatedListProps<T> {
  items: T[];
  renderItem: (item: T, index: number) => React.ReactNode;
  keyExtractor: (item: T) => string;
  direction?: 'up' | 'down';
}

function AnimatedList<T>({
  items,
  renderItem,
  keyExtractor,
  direction = 'up',
}: AnimatedListProps<T>) {
  const yOffset = direction === 'up' ? 40 : -40;

  return (
    <AnimatePresence mode="popLayout">
      {items.map((item, index) => (
        <motion.div
          key={keyExtractor(item)}
          layout
          initial={{ opacity: 0, y: yOffset, scale: 0.95 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: -yOffset, scale: 0.95 }}
          transition={{
            duration: 0.4,
            ease: [0.25, 0.1, 0.25, 1],
            layout: { duration: 0.3 },
          }}
        >
          {renderItem(item, index)}
        </motion.div>
      ))}
    </AnimatePresence>
  );
}
```

### RotatingText（テキスト切り替え）

```tsx
const RotatingText: React.FC<{
  words: string[];
  interval?: number;
  className?: string;
}> = ({ words, interval = 3000, className = '' }) => {
  const [index, setIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setIndex(prev => (prev + 1) % words.length);
    }, interval);
    return () => clearInterval(timer);
  }, [words.length, interval]);

  return (
    <span className={`inline-block overflow-hidden ${className}`}>
      <AnimatePresence mode="wait">
        <motion.span
          key={index}
          initial={{ y: '100%', opacity: 0, rotateX: -90 }}
          animate={{ y: '0%', opacity: 1, rotateX: 0 }}
          exit={{ y: '-100%', opacity: 0, rotateX: 90 }}
          transition={{
            duration: 0.5,
            ease: [0.25, 0.1, 0.25, 1],
          }}
          className="inline-block"
          style={{ transformOrigin: 'bottom' }}
        >
          {words[index]}
        </motion.span>
      </AnimatePresence>
    </span>
  );
};
```

### FallingText（落下テキスト）

```tsx
const FallingText: React.FC<{
  text: string;
  stagger?: number;
  className?: string;
}> = ({ text, stagger = 0.05, className = '' }) => {
  const chars = text.split('');

  return (
    <div className={className}>
      {chars.map((char, i) => (
        <motion.span
          key={i}
          className="inline-block"
          initial={{
            opacity: 0,
            y: -100,
            rotateZ: Math.random() * 40 - 20,
          }}
          animate={{
            opacity: 1,
            y: 0,
            rotateZ: 0,
          }}
          transition={{
            delay: i * stagger,
            type: 'spring',
            stiffness: 200,
            damping: 15,
          }}
        >
          {char === ' ' ? '\u00A0' : char}
        </motion.span>
      ))}
    </div>
  );
};
```

---

## ジェスチャーインタラクション

### Dock（macOS風 拡大Dock）

```tsx
import { motion, useMotionValue, useTransform, useSpring } from 'framer-motion';

interface DockItem {
  icon: React.ReactNode;
  label: string;
  onClick?: () => void;
}

const Dock: React.FC<{
  items: DockItem[];
  baseSize?: number;
  maxSize?: number;
  distance?: number;
}> = ({ items, baseSize = 48, maxSize = 72, distance = 150 }) => {
  const mouseX = useMotionValue(-1000);

  return (
    <motion.div
      className="flex items-end gap-2 p-3 bg-white/10 backdrop-blur-xl rounded-2xl"
      onMouseMove={(e) => mouseX.set(e.clientX)}
      onMouseLeave={() => mouseX.set(-1000)}
    >
      {items.map((item, i) => (
        <DockIcon
          key={i}
          mouseX={mouseX}
          item={item}
          baseSize={baseSize}
          maxSize={maxSize}
          distance={distance}
        />
      ))}
    </motion.div>
  );
};

const DockIcon: React.FC<{
  mouseX: any;
  item: DockItem;
  baseSize: number;
  maxSize: number;
  distance: number;
}> = ({ mouseX, item, baseSize, maxSize, distance }) => {
  const ref = useRef<HTMLDivElement>(null);

  const distanceFromMouse = useTransform(mouseX, (val: number) => {
    const bounds = ref.current?.getBoundingClientRect() ?? { x: 0, width: 0 };
    return val - bounds.x - bounds.width / 2;
  });

  const size = useTransform(distanceFromMouse, [-distance, 0, distance], [baseSize, maxSize, baseSize]);
  const smoothSize = useSpring(size, { mass: 0.1, stiffness: 150, damping: 12 });

  return (
    <motion.div
      ref={ref}
      className="flex items-center justify-center cursor-pointer rounded-xl bg-white/20 hover:bg-white/30"
      style={{ width: smoothSize, height: smoothSize }}
      whileTap={{ scale: 0.9 }}
      onClick={item.onClick}
    >
      {item.icon}
    </motion.div>
  );
};
```

### ドラッグ可能なカード

```tsx
import { motion, useMotionValue, useTransform } from 'framer-motion';

const DraggableCard: React.FC<{
  children: React.ReactNode;
  onSwipeLeft?: () => void;
  onSwipeRight?: () => void;
}> = ({ children, onSwipeLeft, onSwipeRight }) => {
  const x = useMotionValue(0);
  const rotate = useTransform(x, [-200, 200], [-15, 15]);
  const opacity = useTransform(x, [-200, -100, 0, 100, 200], [0.5, 1, 1, 1, 0.5]);

  return (
    <motion.div
      drag="x"
      dragConstraints={{ left: 0, right: 0 }}
      dragElastic={0.7}
      style={{ x, rotate, opacity }}
      onDragEnd={(_, info) => {
        if (info.offset.x > 100) onSwipeRight?.();
        if (info.offset.x < -100) onSwipeLeft?.();
      }}
      whileDrag={{ cursor: 'grabbing', scale: 1.02 }}
      className="cursor-grab"
    >
      {children}
    </motion.div>
  );
};
```

### @use-gesture/react との統合

```tsx
import { useGesture } from '@use-gesture/react';
import { useSpring, animated } from '@react-spring/web';

const GestureCard: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [{ x, y, rotateX, rotateY, scale }, api] = useSpring(() => ({
    x: 0, y: 0, rotateX: 0, rotateY: 0, scale: 1,
    config: { mass: 1, tension: 170, friction: 26 },
  }));

  const bind = useGesture({
    onMove: ({ xy: [px, py] }) => {
      // マウス位置に基づく3D回転
      const rect = (event?.target as HTMLElement)?.getBoundingClientRect();
      if (!rect) return;
      const x = (px - rect.left) / rect.width - 0.5;
      const y = (py - rect.top) / rect.height - 0.5;
      api.start({
        rotateX: -y * 20,
        rotateY: x * 20,
        scale: 1.05,
      });
    },
    onHover: ({ hovering }) => {
      if (!hovering) {
        api.start({ rotateX: 0, rotateY: 0, scale: 1 });
      }
    },
  });

  return (
    <animated.div
      {...bind()}
      style={{
        x, y, rotateX, rotateY, scale,
        perspective: 600,
        transformStyle: 'preserve-3d',
      }}
    >
      {children}
    </animated.div>
  );
};
```

---

## スクロール連動

### whileInView（ビューポート進入時）

```tsx
const ScrollFadeIn: React.FC<{
  children: React.ReactNode;
  direction?: 'up' | 'down' | 'left' | 'right';
  distance?: number;
  delay?: number;
}> = ({ children, direction = 'up', distance = 50, delay = 0 }) => {
  const translate = {
    up: { y: distance },
    down: { y: -distance },
    left: { x: distance },
    right: { x: -distance },
  }[direction];

  return (
    <motion.div
      initial={{ opacity: 0, ...translate }}
      whileInView={{ opacity: 1, x: 0, y: 0 }}
      viewport={{ once: true, margin: '-100px' }}
      transition={{ duration: 0.6, delay, ease: [0.25, 0.1, 0.25, 1] }}
    >
      {children}
    </motion.div>
  );
};
```

### useScroll + useTransform（スクロール進行連動）

```tsx
import { useScroll, useTransform, motion } from 'framer-motion';

const ParallaxSection: React.FC<{
  children: React.ReactNode;
  speed?: number;
}> = ({ children, speed = 0.5 }) => {
  const ref = useRef<HTMLDivElement>(null);
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ['start end', 'end start'],
  });

  const y = useTransform(scrollYProgress, [0, 1], [100 * speed, -100 * speed]);
  const opacity = useTransform(scrollYProgress, [0, 0.3, 0.7, 1], [0, 1, 1, 0]);

  return (
    <div ref={ref} className="relative overflow-hidden">
      <motion.div style={{ y, opacity }}>
        {children}
      </motion.div>
    </div>
  );
};
```

### ScrollVelocity（速度連動テキストスクロール）

```tsx
import { useScroll, useVelocity, useTransform, useSpring, motion, useAnimationFrame } from 'framer-motion';
import { wrap } from '@motionone/utils';

const ScrollVelocityText: React.FC<{
  text: string;
  baseVelocity?: number;
  className?: string;
}> = ({ text, baseVelocity = 3, className = '' }) => {
  const baseX = useMotionValue(0);
  const { scrollY } = useScroll();
  const scrollVelocity = useVelocity(scrollY);
  const smoothVelocity = useSpring(scrollVelocity, {
    damping: 50,
    stiffness: 400,
  });
  const velocityFactor = useTransform(smoothVelocity, [0, 1000], [0, 5], {
    clamp: false,
  });

  const directionFactor = useRef(1);

  useAnimationFrame((_, delta) => {
    let moveBy = directionFactor.current * baseVelocity * (delta / 1000);

    if (velocityFactor.get() < 0) {
      directionFactor.current = -1;
    } else if (velocityFactor.get() > 0) {
      directionFactor.current = 1;
    }

    moveBy += directionFactor.current * moveBy * velocityFactor.get();
    baseX.set(baseX.get() + moveBy);
  });

  const x = useTransform(baseX, (v) => `${wrap(-25, -50, v)}%`);

  return (
    <div className={`overflow-hidden whitespace-nowrap flex ${className}`}>
      <motion.div className="flex whitespace-nowrap gap-8" style={{ x }}>
        {Array.from({ length: 4 }).map((_, i) => (
          <span key={i} className="block">{text}</span>
        ))}
      </motion.div>
    </div>
  );
};
```

---

## レイアウトアニメーション

### layout prop（自動レイアウト遷移）

```tsx
const ExpandableCard: React.FC<{
  title: string;
  content: string;
}> = ({ title, content }) => {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <motion.div
      layout
      onClick={() => setIsOpen(!isOpen)}
      className="bg-white rounded-xl p-4 cursor-pointer overflow-hidden"
      style={{ borderRadius: 16 }}
    >
      <motion.h3 layout="position" className="font-bold">
        {title}
      </motion.h3>
      <AnimatePresence>
        {isOpen && (
          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="mt-2 text-gray-600"
          >
            {content}
          </motion.p>
        )}
      </AnimatePresence>
    </motion.div>
  );
};
```

### Shared Layout（要素間の遷移）

```tsx
const TabBar: React.FC<{
  tabs: string[];
  activeTab: string;
  onTabChange: (tab: string) => void;
}> = ({ tabs, activeTab, onTabChange }) => (
  <div className="flex gap-2 relative">
    {tabs.map((tab) => (
      <button
        key={tab}
        onClick={() => onTabChange(tab)}
        className="relative px-4 py-2 text-sm"
      >
        {tab}
        {activeTab === tab && (
          <motion.div
            layoutId="active-tab-indicator"
            className="absolute inset-0 bg-indigo-500/10 rounded-lg"
            transition={{ type: 'spring', stiffness: 300, damping: 30 }}
          />
        )}
      </button>
    ))}
  </div>
);
```

---

## Spring物理

### useSpring の活用

```tsx
// バネの設定パターン
const springPresets = {
  // スナップ感のある動き
  snappy: { stiffness: 300, damping: 30, mass: 0.5 },
  // なめらかな動き
  smooth: { stiffness: 100, damping: 20, mass: 1 },
  // 弾む動き
  bouncy: { stiffness: 400, damping: 10, mass: 1 },
  // 重い動き
  heavy: { stiffness: 50, damping: 25, mass: 3 },
  // Dock用（高速追従）
  dock: { mass: 0.1, stiffness: 150, damping: 12 },
};

// カスタムtransition
const transition = {
  type: 'spring',
  ...springPresets.snappy,
};
```

### useMotionValueEvent

```tsx
import { useMotionValue, useMotionValueEvent } from 'framer-motion';

const ProgressTracker: React.FC = () => {
  const x = useMotionValue(0);
  const [direction, setDirection] = useState<'left' | 'right'>('right');

  useMotionValueEvent(x, 'change', (latest) => {
    const previous = x.getPrevious();
    if (latest > previous) setDirection('right');
    else setDirection('left');
  });

  return (
    <motion.div drag="x" style={{ x }}>
      Moving {direction}
    </motion.div>
  );
};
```

---

## パフォーマンスガイド

### ベストプラクティス

```tsx
// ✅ GOOD: transformとopacityのみをアニメーション
<motion.div
  animate={{ x: 100, opacity: 0.5, scale: 1.2, rotate: 45 }}
/>

// ❌ BAD: レイアウトプロパティのアニメーション
<motion.div
  animate={{ width: 200, height: 100, padding: 20 }}
/>

// ✅ GOOD: layoutで自動最適化
<motion.div layout animate={{ /* stateに応じた値 */ }} />

// ✅ GOOD: will-changeのヒント
<motion.div
  style={{ willChange: 'transform' }}
  animate={{ x: 100 }}
/>

// ✅ GOOD: 条件付きアニメーション
const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

<motion.div
  initial={prefersReducedMotion ? false : { opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={prefersReducedMotion ? { duration: 0 } : { duration: 0.5 }}
/>
```

### イージング早見表

| easing | 値 | 用途 |
|--------|---|------|
| easeOut | `[0, 0, 0.58, 1]` | UI要素の出現 |
| easeInOut | `[0.42, 0, 0.58, 1]` | 滑らかな遷移 |
| cubicBezier | `[0.25, 0.1, 0.25, 1]` | 標準的なUI |
| backOut | `[0.34, 1.56, 0.64, 1]` | ポップ感 |
| spring | `type: 'spring'` | 物理的な動き |
