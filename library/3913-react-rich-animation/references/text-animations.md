# TextAnimations カテゴリ リファレンス（23種）

テキストの出現・変化・スクロール連動のアニメーション集。

## 目次
1. [カテゴリ概要](#カテゴリ概要)
2. [文字分割アニメ](#文字分割アニメ)
3. [スクロール連動アニメ](#スクロール連動アニメ)
4. [変形・モーフィング系](#変形モーフィング系)
5. [タイプライター・デコード系](#タイプライターデコード系)
6. [グラデーション・ビジュアル系](#グラデーションビジュアル系)
7. [実装テンプレート](#実装テンプレート)

---

## カテゴリ概要

| コンポーネント | ライブラリ | 説明 |
|-------------|----------|------|
| **ASCIIText** | Three.js + R3F | テキストをASCIIアートで3D表示 |
| **BlurText** | CSS + JS | ぼかしから出現するテキスト |
| **CountUp** | JS Animation | 数値カウントアップ |
| **DecryptedText** | JS Animation | 暗号解読風テキスト出現 |
| **FallingText** | Framer Motion | 上から落下するテキスト |
| **FlipText** | CSS 3D Transform | カードフリップ風テキスト変化 |
| **FuzzyText** | CSS Filter | ぼやけたテキスト（ホバーでクリアに） |
| **GlitchText** | CSS Animation | グリッチ/ノイズテキスト |
| **GradientText** | CSS Gradient | アニメーションするグラデーションテキスト |
| **LetterSwap** | JS Animation | 文字入れ替えアニメ |
| **MorphingText** | CSS/JS | テキスト形状モーフィング |
| **RotatingText** | CSS/Framer Motion | 回転切り替えテキスト |
| **ScrollFloat** | Intersection Observer | スクロールで浮かび上がるテキスト |
| **ScrollReveal** | GSAP ScrollTrigger | スクロールで順次出現 |
| **ScrollText** | GSAP ScrollTrigger | スクロール連動テキストアニメ |
| **ScrollVelocity** | Framer Motion | スクロール速度に連動した無限スクロール |
| **ShinyText** | CSS Animation | 光沢が流れるテキスト |
| **SplitText** | GSAP SplitText | 文字・単語単位の分割アニメ |
| **TextMorph** | SVG + JS | SVGパスでのテキスト変形 |
| **TextShimmer** | CSS Animation | テキストのシマーエフェクト |
| **TrueFocus** | CSS + JS | フォーカス文字以外をぼかす |
| **TypeWriter** | JS Animation | タイプライター風テキスト |
| **VariableFont** | Variable Fonts + JS | Variable Fontsのアニメーション |

---

## 文字分割アニメ

### SplitText パターン（GSAP使用）

テキストを文字・単語・行単位で分割し、個別にアニメーションする。

```tsx
import { useRef, useEffect } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

interface SplitTextProps {
  text: string;
  splitBy?: 'chars' | 'words' | 'lines';
  animation?: 'fadeUp' | 'fadeIn' | 'scale' | 'rotate';
  stagger?: number;
  duration?: number;
  trigger?: 'onMount' | 'onScroll';
  className?: string;
}

const SplitText: React.FC<SplitTextProps> = ({
  text,
  splitBy = 'chars',
  animation = 'fadeUp',
  stagger = 0.03,
  duration = 0.6,
  trigger = 'onScroll',
  className = '',
}) => {
  const containerRef = useRef<HTMLDivElement>(null);

  const elements = splitBy === 'chars'
    ? text.split('').map((char, i) => (
        <span key={i} className="inline-block split-element" style={{ whiteSpace: char === ' ' ? 'pre' : undefined }}>
          {char === ' ' ? '\u00A0' : char}
        </span>
      ))
    : splitBy === 'words'
    ? text.split(' ').map((word, i) => (
        <span key={i} className="inline-block split-element mr-[0.25em]">{word}</span>
      ))
    : [<span key={0} className="split-element">{text}</span>];

  useEffect(() => {
    const els = containerRef.current?.querySelectorAll('.split-element');
    if (!els) return;

    const animationProps = {
      fadeUp: { from: { y: 40, opacity: 0 }, to: { y: 0, opacity: 1 } },
      fadeIn: { from: { opacity: 0 }, to: { opacity: 1 } },
      scale: { from: { scale: 0, opacity: 0 }, to: { scale: 1, opacity: 1 } },
      rotate: { from: { rotateX: 90, opacity: 0 }, to: { rotateX: 0, opacity: 1 } },
    }[animation];

    gsap.set(els, animationProps.from);

    const tween = gsap.to(els, {
      ...animationProps.to,
      duration,
      stagger,
      ease: 'power3.out',
      scrollTrigger: trigger === 'onScroll' ? {
        trigger: containerRef.current,
        start: 'top 80%',
        toggleActions: 'play none none reverse',
      } : undefined,
    });

    return () => {
      tween.kill();
    };
  }, [animation, stagger, duration, trigger]);

  return (
    <div ref={containerRef} className={className}>
      {elements}
    </div>
  );
};
```

### BlurText パターン

```tsx
const BlurText: React.FC<{
  text: string;
  delay?: number;
  className?: string;
}> = ({ text, delay = 0, className = '' }) => {
  const [isVisible, setIsVisible] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => { if (entry.isIntersecting) setIsVisible(true); },
      { threshold: 0.5 }
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);

  return (
    <div ref={ref} className={className}>
      {text.split('').map((char, i) => (
        <span
          key={i}
          className="inline-block transition-all duration-500"
          style={{
            filter: isVisible ? 'blur(0px)' : 'blur(10px)',
            opacity: isVisible ? 1 : 0,
            transform: isVisible ? 'translateY(0)' : 'translateY(8px)',
            transitionDelay: `${delay + i * 30}ms`,
          }}
        >
          {char === ' ' ? '\u00A0' : char}
        </span>
      ))}
    </div>
  );
};
```

---

## スクロール連動アニメ

### ScrollReveal パターン

```tsx
const ScrollReveal: React.FC<{
  children: React.ReactNode;
  direction?: 'up' | 'down' | 'left' | 'right';
  distance?: number;
  duration?: number;
  delay?: number;
}> = ({ children, direction = 'up', distance = 60, duration = 0.8, delay = 0 }) => {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;

    const translateMap = {
      up: { y: distance },
      down: { y: -distance },
      left: { x: distance },
      right: { x: -distance },
    };

    gsap.set(el, { opacity: 0, ...translateMap[direction] });

    gsap.to(el, {
      opacity: 1,
      x: 0,
      y: 0,
      duration,
      delay,
      ease: 'power3.out',
      scrollTrigger: {
        trigger: el,
        start: 'top 85%',
        toggleActions: 'play none none reverse',
      },
    });
  }, [direction, distance, duration, delay]);

  return <div ref={ref}>{children}</div>;
};
```

### ScrollVelocity パターン（無限スクロールテキスト）

```tsx
import { useScroll, useTransform, useSpring, motion } from 'framer-motion';

const ScrollVelocity: React.FC<{
  text: string;
  baseVelocity?: number;
  className?: string;
}> = ({ text, baseVelocity = 5, className = '' }) => {
  const { scrollY } = useScroll();
  const baseX = useRef(0);
  const scrollVelocity = useRef(0);

  // スクロール速度に応じてテキスト移動速度を変化させる
  useEffect(() => {
    let lastScrollY = window.scrollY;
    const handleScroll = () => {
      scrollVelocity.current = window.scrollY - lastScrollY;
      lastScrollY = window.scrollY;
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  // rAFでアニメーション
  // テキストを複数コピーして繋げ、位置がテキスト幅を超えたらリセット

  return (
    <div className={`overflow-hidden whitespace-nowrap ${className}`}>
      <motion.div className="inline-block">
        {/* テキストを4回繰り返して無限スクロール感を出す */}
        {Array.from({ length: 4 }).map((_, i) => (
          <span key={i} className="inline-block mr-8">{text}</span>
        ))}
      </motion.div>
    </div>
  );
};
```

---

## 変形モーフィング系

### RotatingText パターン

```tsx
const RotatingText: React.FC<{
  words: string[];
  interval?: number;
  className?: string;
}> = ({ words, interval = 3000, className = '' }) => {
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentIndex(prev => (prev + 1) % words.length);
    }, interval);
    return () => clearInterval(timer);
  }, [words.length, interval]);

  return (
    <span className={`inline-block overflow-hidden ${className}`}>
      <motion.span
        key={currentIndex}
        initial={{ y: '100%', opacity: 0 }}
        animate={{ y: '0%', opacity: 1 }}
        exit={{ y: '-100%', opacity: 0 }}
        transition={{ duration: 0.5, ease: [0.25, 0.1, 0.25, 1] }}
        className="inline-block"
      >
        {words[currentIndex]}
      </motion.span>
    </span>
  );
};
```

---

## タイプライターデコード系

### DecryptedText パターン

```tsx
const DecryptedText: React.FC<{
  text: string;
  speed?: number;
  characters?: string;
  className?: string;
}> = ({
  text,
  speed = 50,
  characters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()',
  className = '',
}) => {
  const [displayText, setDisplayText] = useState('');
  const [isVisible, setIsVisible] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      ([entry]) => { if (entry.isIntersecting) setIsVisible(true); },
      { threshold: 0.5 }
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    if (!isVisible) return;

    let revealedCount = 0;
    const interval = setInterval(() => {
      if (revealedCount >= text.length) {
        clearInterval(interval);
        setDisplayText(text);
        return;
      }

      setDisplayText(
        text.split('').map((char, i) => {
          if (i < revealedCount) return char;
          return characters[Math.floor(Math.random() * characters.length)];
        }).join('')
      );

      revealedCount++;
    }, speed);

    return () => clearInterval(interval);
  }, [isVisible, text, speed, characters]);

  return <div ref={ref} className={className}>{displayText || text.replace(/./g, '\u00A0')}</div>;
};
```

### TypeWriter パターン

```tsx
const TypeWriter: React.FC<{
  text: string | string[];
  speed?: number;
  deleteSpeed?: number;
  pauseDuration?: number;
  loop?: boolean;
  cursor?: boolean;
  className?: string;
}> = ({
  text,
  speed = 80,
  deleteSpeed = 40,
  pauseDuration = 2000,
  loop = true,
  cursor = true,
  className = '',
}) => {
  const [display, setDisplay] = useState('');
  const texts = Array.isArray(text) ? text : [text];

  useEffect(() => {
    let textIndex = 0;
    let charIndex = 0;
    let isDeleting = false;
    let timeout: NodeJS.Timeout;

    const type = () => {
      const current = texts[textIndex];

      if (!isDeleting) {
        setDisplay(current.slice(0, charIndex + 1));
        charIndex++;

        if (charIndex === current.length) {
          if (!loop && textIndex === texts.length - 1) return;
          timeout = setTimeout(() => { isDeleting = true; type(); }, pauseDuration);
          return;
        }
      } else {
        setDisplay(current.slice(0, charIndex - 1));
        charIndex--;

        if (charIndex === 0) {
          isDeleting = false;
          textIndex = (textIndex + 1) % texts.length;
        }
      }

      timeout = setTimeout(type, isDeleting ? deleteSpeed : speed);
    };

    type();
    return () => clearTimeout(timeout);
  }, []);

  return (
    <span className={className}>
      {display}
      {cursor && <span className="animate-pulse">|</span>}
    </span>
  );
};
```

---

## グラデーションビジュアル系

### GradientText パターン

```tsx
const GradientText: React.FC<{
  text: string;
  colors?: string[];
  animationSpeed?: number;
  className?: string;
}> = ({
  text,
  colors = ['#5227FF', '#FF9FFC', '#5227FF'],
  animationSpeed = 3,
  className = '',
}) => (
  <span
    className={`inline-block bg-clip-text text-transparent ${className}`}
    style={{
      backgroundImage: `linear-gradient(90deg, ${colors.join(', ')})`,
      backgroundSize: '200% auto',
      animation: `gradient-flow ${animationSpeed}s linear infinite`,
    }}
  >
    {text}
    <style>{`
      @keyframes gradient-flow {
        0% { background-position: 0% center; }
        100% { background-position: 200% center; }
      }
    `}</style>
  </span>
);
```

### ShinyText パターン

```tsx
const ShinyText: React.FC<{
  text: string;
  shimmerWidth?: number;
  speed?: number;
  className?: string;
}> = ({ text, shimmerWidth = 100, speed = 2, className = '' }) => (
  <span
    className={`inline-block relative overflow-hidden ${className}`}
    style={{
      background: `linear-gradient(
        90deg,
        currentColor 0%,
        rgba(255,255,255,0.8) 50%,
        currentColor 100%
      )`,
      backgroundSize: `${shimmerWidth}% 100%`,
      WebkitBackgroundClip: 'text',
      WebkitTextFillColor: 'transparent',
      animation: `shiny-slide ${speed}s linear infinite`,
    }}
  >
    {text}
    <style>{`
      @keyframes shiny-slide {
        from { background-position: -${shimmerWidth}% center; }
        to { background-position: ${shimmerWidth}% center; }
      }
    `}</style>
  </span>
);
```
