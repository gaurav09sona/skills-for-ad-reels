# GSAP アニメーションパターン

ReactBitsのSplitText, ScrollReveal, ScrollText, FlowingMenu等で使われるGSAPパターン集。

## 目次
1. [GSAP + React 基本構造](#gsap--react-基本構造)
2. [ScrollTrigger パターン](#scrolltrigger-パターン)
3. [タイムラインアニメーション](#タイムラインアニメーション)
4. [SplitText パターン](#splittext-パターン)
5. [スタガーアニメーション](#スタガーアニメーション)
6. [パフォーマンスガイド](#パフォーマンスガイド)

---

## GSAP + React 基本構造

### セットアップ

```tsx
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { useGSAP } from '@gsap/react';
import { useRef } from 'react';

// プラグインの登録（アプリ全体で1回）
gsap.registerPlugin(ScrollTrigger);
```

### useGSAP フック（推奨）

`@gsap/react` の `useGSAP` はコンテキスト管理とクリーンアップを自動化する。

```tsx
const AnimatedComponent: React.FC = () => {
  const containerRef = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    // このスコープ内で作成したアニメーションは
    // コンポーネントのアンマウント時に自動クリーンアップされる
    gsap.from('.box', {
      y: 100,
      opacity: 0,
      stagger: 0.1,
      duration: 0.8,
      ease: 'power3.out',
    });
  }, { scope: containerRef }); // scopeでセレクタの対象をcontainer内に限定

  return (
    <div ref={containerRef}>
      <div className="box">Box 1</div>
      <div className="box">Box 2</div>
      <div className="box">Box 3</div>
    </div>
  );
};
```

### useEffect で使う場合（useGSAPが使えない場合）

```tsx
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.from('.element', { opacity: 0, y: 50 });
  }, containerRef);

  return () => ctx.revert(); // 全アニメーションをクリーンアップ
}, []);
```

---

## ScrollTrigger パターン

### 基本的なスクロールトリガー

```tsx
const ScrollFadeIn: React.FC<{
  children: React.ReactNode;
  direction?: 'up' | 'down' | 'left' | 'right';
  distance?: number;
}> = ({ children, direction = 'up', distance = 60 }) => {
  const ref = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    const translate = {
      up: { y: distance },
      down: { y: -distance },
      left: { x: distance },
      right: { x: -distance },
    }[direction];

    gsap.from(ref.current, {
      ...translate,
      opacity: 0,
      duration: 0.8,
      ease: 'power3.out',
      scrollTrigger: {
        trigger: ref.current,
        start: 'top 85%',      // 要素のtopがビューポートの85%に達したら開始
        end: 'top 50%',
        toggleActions: 'play none none reverse',
        // play: 正方向にスクロールして開始位置通過
        // none: 正方向にスクロールして終了位置通過
        // none: 逆方向にスクロールして終了位置通過
        // reverse: 逆方向にスクロールして開始位置通過
      },
    });
  }, { scope: ref });

  return <div ref={ref}>{children}</div>;
};
```

### Scrub（スクロール量に連動）

```tsx
const ScrollProgress: React.FC = () => {
  const ref = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    gsap.to('.progress-bar', {
      scaleX: 1,
      ease: 'none',
      scrollTrigger: {
        trigger: ref.current,
        start: 'top top',
        end: 'bottom bottom',
        scrub: true, // スクロール量にアニメーション進行を同期
        // scrub: 0.5 で0.5秒の遅延付きスムース同期
      },
    });
  }, { scope: ref });

  return (
    <div ref={ref}>
      <div className="progress-bar fixed top-0 left-0 h-1 bg-indigo-600 origin-left scale-x-0 w-full z-50" />
    </div>
  );
};
```

### Pin（要素の固定）

```tsx
const PinnedSection: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const ref = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    ScrollTrigger.create({
      trigger: ref.current,
      start: 'top top',
      end: '+=200%', // ビューポートの200%分スクロールするまでピン
      pin: true,
      pinSpacing: true,
    });
  }, { scope: ref });

  return <div ref={ref} className="min-h-screen">{children}</div>;
};
```

### 横スクロール（Horizontal Scroll）

```tsx
const HorizontalScroll: React.FC<{ panels: React.ReactNode[] }> = ({ panels }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const panelsRef = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    const panelWidth = panelsRef.current!.scrollWidth - window.innerWidth;

    gsap.to(panelsRef.current, {
      x: -panelWidth,
      ease: 'none',
      scrollTrigger: {
        trigger: containerRef.current,
        start: 'top top',
        end: () => `+=${panelWidth}`,
        scrub: 1,
        pin: true,
        anticipatePin: 1,
      },
    });
  }, { scope: containerRef });

  return (
    <div ref={containerRef} className="overflow-hidden">
      <div ref={panelsRef} className="flex">
        {panels.map((panel, i) => (
          <div key={i} className="min-w-screen flex-shrink-0 h-screen flex items-center justify-center">
            {panel}
          </div>
        ))}
      </div>
    </div>
  );
};
```

---

## タイムラインアニメーション

複数のアニメーションを順序制御する。

```tsx
const TimelineAnimation: React.FC = () => {
  const containerRef = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    const tl = gsap.timeline({
      scrollTrigger: {
        trigger: containerRef.current,
        start: 'top 60%',
        toggleActions: 'play none none reverse',
      },
    });

    tl
      .from('.title', { y: 50, opacity: 0, duration: 0.6 })
      .from('.subtitle', { y: 30, opacity: 0, duration: 0.4 }, '-=0.2') // 0.2秒重ねる
      .from('.cards > *', {
        y: 80,
        opacity: 0,
        stagger: 0.15,
        duration: 0.5,
        ease: 'back.out(1.7)',
      }, '-=0.1')
      .from('.cta', { scale: 0, opacity: 0, duration: 0.3, ease: 'back.out(2)' });
  }, { scope: containerRef });

  return (
    <div ref={containerRef}>
      <h1 className="title">Title</h1>
      <p className="subtitle">Subtitle</p>
      <div className="cards">{/* ... */}</div>
      <button className="cta">CTA</button>
    </div>
  );
};
```

---

## SplitText パターン

テキストを文字・単語・行単位に分割してアニメーションする。

### 手動Split実装（GSAPのSplitTextプラグインの代替）

```tsx
const splitText = (
  text: string,
  splitBy: 'chars' | 'words' | 'lines'
): string[] => {
  switch (splitBy) {
    case 'chars': return text.split('');
    case 'words': return text.split(/\s+/);
    case 'lines': return text.split('\n');
  }
};

const SplitTextAnimation: React.FC<{
  text: string;
  splitBy?: 'chars' | 'words';
  animation?: 'fadeUp' | 'fadeIn' | 'scale' | 'rotate' | 'blur';
  stagger?: number;
  duration?: number;
  ease?: string;
}> = ({
  text,
  splitBy = 'chars',
  animation = 'fadeUp',
  stagger = 0.03,
  duration = 0.6,
  ease = 'power3.out',
}) => {
  const containerRef = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    const els = containerRef.current?.querySelectorAll('.split-el');
    if (!els) return;

    const animations: Record<string, { from: gsap.TweenVars }> = {
      fadeUp: { from: { y: 40, opacity: 0 } },
      fadeIn: { from: { opacity: 0 } },
      scale: { from: { scale: 0, opacity: 0 } },
      rotate: { from: { rotateX: 90, opacity: 0, transformOrigin: 'bottom' } },
      blur: { from: { filter: 'blur(10px)', opacity: 0, y: 8 } },
    };

    gsap.from(els, {
      ...animations[animation].from,
      duration,
      stagger,
      ease,
      scrollTrigger: {
        trigger: containerRef.current,
        start: 'top 80%',
        toggleActions: 'play none none reverse',
      },
    });
  }, { scope: containerRef });

  const elements = splitBy === 'chars'
    ? text.split('').map((char, i) => (
        <span
          key={i}
          className="split-el inline-block"
          style={{ whiteSpace: char === ' ' ? 'pre' : undefined }}
        >
          {char === ' ' ? '\u00A0' : char}
        </span>
      ))
    : text.split(' ').map((word, i) => (
        <span key={i} className="split-el inline-block mr-[0.25em]">{word}</span>
      ));

  return <div ref={containerRef}>{elements}</div>;
};
```

---

## スタガーアニメーション

### グリッドスタガー

```tsx
const StaggerGrid: React.FC<{
  items: React.ReactNode[];
  columns?: number;
}> = ({ items, columns = 3 }) => {
  const ref = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    gsap.from('.grid-item', {
      opacity: 0,
      y: 60,
      scale: 0.9,
      duration: 0.6,
      ease: 'power3.out',
      stagger: {
        amount: 0.8,        // 全体の時間
        grid: [Math.ceil(items.length / columns), columns],
        from: 'center',     // 中央から外側へ
        // from: 'start'    // 左上から
        // from: 'end'      // 右下から
        // from: 'edges'    // 外側から中央へ
        // from: 'random'   // ランダム
      },
      scrollTrigger: {
        trigger: ref.current,
        start: 'top 80%',
      },
    });
  }, { scope: ref });

  return (
    <div ref={ref} className={`grid grid-cols-${columns} gap-4`}>
      {items.map((item, i) => (
        <div key={i} className="grid-item">{item}</div>
      ))}
    </div>
  );
};
```

### テキストの段階的表示

```tsx
const RevealByLine: React.FC<{ lines: string[] }> = ({ lines }) => {
  const ref = useRef<HTMLDivElement>(null);

  useGSAP(() => {
    gsap.from('.reveal-line', {
      opacity: 0,
      y: '100%',
      duration: 0.8,
      ease: 'power4.out',
      stagger: 0.15,
      scrollTrigger: {
        trigger: ref.current,
        start: 'top 75%',
        toggleActions: 'play none none reverse',
      },
    });
  }, { scope: ref });

  return (
    <div ref={ref}>
      {lines.map((line, i) => (
        <div key={i} className="overflow-hidden">
          <div className="reveal-line">{line}</div>
        </div>
      ))}
    </div>
  );
};
```

---

## パフォーマンスガイド

### GSAPのベストプラクティス

```tsx
// ✅ GOOD: will-changeを適切に使う
gsap.set('.element', { willChange: 'transform, opacity' });
gsap.to('.element', {
  x: 100,
  opacity: 0.5,
  onComplete: () => {
    gsap.set('.element', { willChange: 'auto' }); // 完了後に解除
  },
});

// ✅ GOOD: transformとopacityのみをアニメーション（GPU最適化）
gsap.to('.element', { x: 100, y: 50, scale: 1.2, rotation: 45, opacity: 0.8 });

// ❌ BAD: レイアウトを発生させるプロパティのアニメーション
gsap.to('.element', { width: 200, height: 100, marginTop: 50 });

// ✅ GOOD: gsap.context でクリーンアップ
useEffect(() => {
  const ctx = gsap.context(() => {
    // アニメーション定義
  }, containerRef);
  return () => ctx.revert();
}, []);

// ✅ GOOD: ScrollTriggerのリフレッシュ（レイアウト変更後）
useEffect(() => {
  ScrollTrigger.refresh();
}, [layoutDependency]);
```

### イージング早見表

| ease | 特徴 | 用途 |
|------|------|------|
| `power1.out` | 緩やか | 微妙な動き |
| `power2.out` | 標準 | 一般的なUI |
| `power3.out` | しっかり | テキスト出現 |
| `power4.out` | 強い | ドラマチック |
| `back.out(1.7)` | オーバーシュート | ポップ感 |
| `elastic.out(1, 0.3)` | バウンド | 遊び心 |
| `expo.out` | 急減速 | ヒーロー演出 |
| `none` | 等速 | scrub連動 |
