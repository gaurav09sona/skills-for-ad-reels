# CSS 3D Module

## Core CSS Properties

```css
/* Enable 3D space */
.parent {
  perspective: 800px;          /* distance from viewer — lower = more dramatic */
  perspective-origin: 50% 50%; /* vanishing point */
}

.child {
  transform-style: preserve-3d;  /* children live in 3D space */
  backface-visibility: hidden;   /* hide back face during flips */
  transform: rotateY(45deg) translateZ(100px);
}
```

---

## Mouse Tilt Effect

```tsx
import { useRef } from 'react'

export function TiltCard({ children }: { children: React.ReactNode }) {
  const card = useRef<HTMLDivElement>(null)

  const handleMove = (e: React.MouseEvent) => {
    const rect = card.current!.getBoundingClientRect()
    const x = ((e.clientX - rect.left) / rect.width - 0.5) * 24   // degrees
    const y = ((e.clientY - rect.top) / rect.height - 0.5) * -24
    card.current!.style.transform =
      `perspective(700px) rotateX(${y}deg) rotateY(${x}deg) scale3d(1.02, 1.02, 1.02)`
  }

  const handleLeave = () => {
    card.current!.style.transform =
      'perspective(700px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)'
  }

  return (
    <div
      ref={card}
      onMouseMove={handleMove}
      onMouseLeave={handleLeave}
      style={{
        transition: 'transform 0.15s ease',
        transformStyle: 'preserve-3d',
        willChange: 'transform',
      }}
    >
      {children}
    </div>
  )
}
```

### Add a floating layer (parallax depth)
```tsx
// Inside TiltCard children — moves more than parent for depth
<div style={{ transform: 'translateZ(40px)', pointerEvents: 'none' }}>
  <span>Floating text</span>
</div>
```

---

## Card Flip

```tsx
function FlipCard({ front, back }: { front: React.ReactNode; back: React.ReactNode }) {
  const [flipped, setFlipped] = useState(false)

  return (
    <div
      onClick={() => setFlipped(f => !f)}
      style={{ perspective: '1000px', width: 300, height: 200, cursor: 'pointer' }}
    >
      <div style={{
        position: 'relative',
        width: '100%',
        height: '100%',
        transformStyle: 'preserve-3d',
        transition: 'transform 0.6s cubic-bezier(0.4, 0, 0.2, 1)',
        transform: flipped ? 'rotateY(180deg)' : 'rotateY(0deg)',
      }}>
        {/* Front */}
        <div style={{
          position: 'absolute', inset: 0,
          backfaceVisibility: 'hidden',
        }}>{front}</div>

        {/* Back */}
        <div style={{
          position: 'absolute', inset: 0,
          backfaceVisibility: 'hidden',
          transform: 'rotateY(180deg)',
        }}>{back}</div>
      </div>
    </div>
  )
}
```

---

## 3D Rotating Carousel

```tsx
function Carousel({ items }: { items: string[] }) {
  const [active, setActive] = useState(0)
  const count = items.length
  const angle = 360 / count
  const radius = Math.round(200 / Math.tan(Math.PI / count))

  return (
    <div style={{ perspective: '1000px', height: 300 }}>
      <div style={{
        position: 'relative',
        width: 200,
        height: 300,
        transformStyle: 'preserve-3d',
        transform: `rotateY(${-active * angle}deg)`,
        transition: 'transform 0.8s cubic-bezier(0.4, 0, 0.2, 1)',
        margin: '0 auto',
      }}>
        {items.map((item, i) => (
          <div
            key={i}
            onClick={() => setActive(i)}
            style={{
              position: 'absolute',
              width: '100%', height: '100%',
              transform: `rotateY(${i * angle}deg) translateZ(${radius}px)`,
              backfaceVisibility: 'hidden',
            }}
          >
            {item}
          </div>
        ))}
      </div>
      <button onClick={() => setActive(a => (a + 1) % count)}>Next</button>
    </div>
  )
}
```

---

## CSS Keyframe Animations

```css
/* Float */
@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50%       { transform: translateY(-20px); }
}
.floating { animation: float 3s ease-in-out infinite; }

/* Spin 3D */
@keyframes spin3d {
  from { transform: perspective(600px) rotateY(0deg); }
  to   { transform: perspective(600px) rotateY(360deg); }
}
.spinning { animation: spin3d 4s linear infinite; }

/* Reveal (clip-path) */
@keyframes reveal {
  from { clip-path: inset(0 100% 0 0); }
  to   { clip-path: inset(0 0% 0 0); }
}
.revealed { animation: reveal 0.8s cubic-bezier(0.77, 0, 0.18, 1) forwards; }
```

---

## Framer Motion 3D-style transitions

```tsx
import { motion } from 'framer-motion'

// Page transition with depth feel
<motion.div
  initial={{ opacity: 0, rotateX: 15, y: 40 }}
  animate={{ opacity: 1, rotateX: 0, y: 0 }}
  exit={{ opacity: 0, rotateX: -15, y: -40 }}
  transition={{ duration: 0.5, ease: [0.4, 0, 0.2, 1] }}
  style={{ transformPerspective: 800 }}
>
  {children}
</motion.div>

// Shared element transition
<motion.img layoutId="hero-image" src={src} />
// → on next page, same layoutId = smooth morph
```

---

## Common Fixes

| Problem | Fix |
|---|---|
| 3D looks flat | Add `perspective` to parent, not the element itself |
| Back face shows during flip | Add `backface-visibility: hidden` to both faces |
| Choppy on Safari | Add `-webkit-transform-style: preserve-3d` |
| Tilt flickers | Use `will-change: transform` — remove it after animation ends |
| Framer Motion rotateX not working | Add `style={{ transformPerspective: 800 }}` to the element |
| Child clips outside 3D parent | Avoid `overflow: hidden` on `preserve-3d` containers |
