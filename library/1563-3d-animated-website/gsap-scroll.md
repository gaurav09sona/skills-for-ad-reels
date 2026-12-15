# GSAP + ScrollTrigger Module

## Setup

```bash
npm install gsap @gsap/react
```

```tsx
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'
import { useGSAP } from '@gsap/react'

gsap.registerPlugin(ScrollTrigger)
```

> Always use `useGSAP()` in React — it handles cleanup automatically.

---

## Basic Scroll Animation

```tsx
function Section() {
  const ref = useRef()

  useGSAP(() => {
    gsap.from(ref.current, {
      opacity: 0,
      y: 80,
      duration: 1,
      scrollTrigger: {
        trigger: ref.current,
        start: 'top 80%',   // when top of element hits 80% of viewport
        end: 'top 30%',
        toggleActions: 'play none none reverse',
      },
    })
  })

  return <div ref={ref}>Hello</div>
}
```

---

## Scrub (1:1 scroll-linked)

```tsx
useGSAP(() => {
  gsap.to('.box', {
    x: 500,
    rotation: 360,
    scrollTrigger: {
      trigger: '.box',
      start: 'top center',
      end: '+=500',
      scrub: 1,     // 1 = 1s lag (smooth), true = instant
    },
  })
})
```

---

## Pin a Section

```tsx
useGSAP(() => {
  const tl = gsap.timeline({
    scrollTrigger: {
      trigger: '#panel',
      start: 'top top',
      end: '+=2000',
      pin: true,      // pins the element while scrolling through
      scrub: true,
    },
  })

  tl.to('.title', { opacity: 0, y: -50 })
    .to('.subtitle', { opacity: 1, y: 0 })
    .to('.cta', { scale: 1.2 })
})
```

---

## Three.js Object with ScrollTrigger

```tsx
function RotatingModel() {
  const meshRef = useRef()

  useGSAP(() => {
    gsap.to(meshRef.current.rotation, {
      y: Math.PI * 2,
      scrollTrigger: {
        trigger: '#hero',
        start: 'top top',
        end: 'bottom top',
        scrub: 1,
      },
    })
  })

  return <mesh ref={meshRef}><boxGeometry /><meshStandardMaterial /></mesh>
}
```

---

## Lenis Smooth Scroll + GSAP Integration

```tsx
import Lenis from 'lenis'
import { useEffect } from 'react'

export function useSmoothScroll() {
  useEffect(() => {
    const lenis = new Lenis({ duration: 1.2, easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)) })

    lenis.on('scroll', ScrollTrigger.update)

    gsap.ticker.add((time) => lenis.raf(time * 1000))
    gsap.ticker.lagSmoothing(0)

    return () => {
      lenis.destroy()
      gsap.ticker.remove((time) => lenis.raf(time * 1000))
    }
  }, [])
}
```

---

## Stagger — Animate a List

```tsx
useGSAP(() => {
  gsap.from('.card', {
    opacity: 0,
    y: 40,
    stagger: 0.1,       // 100ms between each
    duration: 0.6,
    ease: 'power2.out',
    scrollTrigger: {
      trigger: '.cards-container',
      start: 'top 75%',
    },
  })
})
```

---

## Text Split Animation

```tsx
import { SplitText } from 'gsap/SplitText'
gsap.registerPlugin(SplitText)

useGSAP(() => {
  const split = new SplitText('h1', { type: 'chars,words' })

  gsap.from(split.chars, {
    opacity: 0,
    y: 20,
    rotateX: -90,
    stagger: 0.03,
    duration: 0.5,
    ease: 'back.out(1.7)',
    scrollTrigger: { trigger: 'h1', start: 'top 80%' },
  })
})
```

> SplitText requires GSAP Club (paid). Free alternative: split manually with `span` per character.

---

## Common Fixes

| Problem | Fix |
|---|---|
| ScrollTrigger not firing | Call `ScrollTrigger.refresh()` after layout settles |
| Animations play on load, not scroll | Wrap in `scrollTrigger: { trigger }` |
| Jumpy scrub | Use `scrub: 1` instead of `scrub: true` |
| Conflict with Lenis | Add `lenis.on('scroll', ScrollTrigger.update)` |
| R3F + ScrollTrigger | Use `useGSAP` inside Canvas children, pass `scope` ref |
| Memory leak in React | Always use `useGSAP()` — it auto-reverts on unmount |
