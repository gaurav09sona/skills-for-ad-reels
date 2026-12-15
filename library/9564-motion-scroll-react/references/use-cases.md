# Scroll effect use cases — when to use what

This is the main decision reference. Each entry describes a real-world website effect, identifies the right Motion API, and gives copy-paste code.

## Table of contents

**Scroll-triggered (fires on enter/leave)**
1. [Fade / slide in on scroll](#1-fade--slide-in-on-scroll)
2. [Staggered list reveal](#2-staggered-list-reveal)
3. [One-shot hero reveal](#3-one-shot-hero-reveal)
4. [Lazy-load content when visible](#4-lazy-load-content-when-visible)
5. [Auto-play / auto-pause video](#5-auto-play--auto-pause-video)
6. [Counter that starts when visible](#6-counter-that-starts-when-visible)
7. [Section-active navigation highlight](#7-section-active-navigation-highlight)

**Scroll-linked (continuously bound to scroll)**
8. [Top-of-page progress bar](#8-top-of-page-progress-bar)
9. [Per-article reading progress](#9-per-article-reading-progress)
10. [Parallax (background slower than foreground)](#10-parallax-background-slower-than-foreground)
11. [Hero image zoom on scroll](#11-hero-image-zoom-on-scroll)
12. [Horizontal scroll section](#12-horizontal-scroll-section)
13. [Pinned section with scroll-scrubbed animation](#13-pinned-section-with-scroll-scrubbed-animation)
14. [Image reveal via clip-path](#14-image-reveal-via-clip-path)
15. [Scroll-linked color / filter transitions](#15-scroll-linked-color--filter-transitions)
16. [Sticky header that hides on scroll-down](#16-sticky-header-that-hides-on-scroll-down)
17. [Scroll-driven number or text morph](#17-scroll-driven-number-or-text-morph)
18. [Springy smooth-scroll feel](#18-springy-smooth-scroll-feel)
19. [Scroll progress inside a carousel or scrollable div](#19-scroll-progress-inside-a-carousel-or-scrollable-div)
20. [Stacking cards (deck-of-cards effect)](#20-stacking-cards-deck-of-cards-effect)
21. [Marquee that speeds up on scroll](#21-marquee-that-speeds-up-on-scroll)
22. [3D tilt / rotate driven by scroll](#22-3d-tilt--rotate-driven-by-scroll)
23. [SVG path drawing on scroll](#23-svg-path-drawing-on-scroll)
24. [Split-text reveal (word or character by character)](#24-split-text-reveal-word-or-character-by-character)
25. [Scroll-scrubbed video playback](#25-scroll-scrubbed-video-playback)
26. [Scroll-driven theme transition (light → dark)](#26-scroll-driven-theme-transition-light--dark)
27. [Multi-section orchestrated pinning](#27-multi-section-orchestrated-pinning)

---

## Scroll-triggered

### 1. Fade / slide in on scroll

**Use when:** User wants content to animate in as they reach it — cards, paragraphs, images, section headings. The most common request.

**API:** `whileInView` on a `motion.*` component.

```tsx
<motion.div
  initial={{ opacity: 0, y: 40 }}
  whileInView={{ opacity: 1, y: 0 }}
  viewport={{ once: true, amount: 0.3 }}
  transition={{ duration: 0.6, ease: "easeOut" }}
>
  Content
</motion.div>
```

**Variants:**
- Slide from the side: `y: 0, x: -40` in `initial`
- Scale in: `scale: 0.9` in `initial`
- Blur in: `filter: "blur(10px)"` in `initial`, `filter: "blur(0px)"` in `whileInView`

**Avoid:** Don't use for continuous scrubbing — this is a one-shot animation. For scrub, see use case 13.

---

### 2. Staggered list reveal

**Use when:** A list of cards, features, or images should reveal one after another as the section enters view.

**API:** `whileInView` with variants on the parent, children inherit.

```tsx
const container = {
  hidden: {},
  visible: {
    transition: { staggerChildren: 0.1, delayChildren: 0.2 },
  },
}

const item = {
  hidden: { opacity: 0, y: 30 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5 } },
}

return (
  <motion.ul
    variants={container}
    initial="hidden"
    whileInView="visible"
    viewport={{ once: true, amount: 0.2 }}
  >
    {items.map((it) => (
      <motion.li key={it.id} variants={item}>
        {it.label}
      </motion.li>
    ))}
  </motion.ul>
)
```

**Why variants:** staggering requires the parent to orchestrate children. Setting `staggerChildren` on the parent's transition propagates down.

---

### 3. One-shot hero reveal

**Use when:** Hero headline, subtitle, and CTA appear in sequence on page load. Technically not "scroll" but often grouped with reveals.

**API:** `initial` + `animate` (not `whileInView`, since the hero is already visible on load).

```tsx
<motion.h1
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 0.8, delay: 0.1 }}
>
  Headline
</motion.h1>
```

For staggered hero, use the same variants pattern as use case 2 but with `animate` instead of `whileInView`.

---

### 4. Lazy-load content when visible

**Use when:** Expensive components (charts, embeds, iframes) should only mount when scrolled to.

**API:** `useInView` hook with `once: true`.

```tsx
const ref = useRef<HTMLDivElement>(null)
const isInView = useInView(ref, { once: true, margin: "0px 0px -100px 0px" })

return (
  <div ref={ref}>
    {isInView ? <HeavyChart /> : <div style={{ minHeight: 400 }} />}
  </div>
)
```

**Key option:** `margin: "0px 0px -100px 0px"` triggers 100px before it enters — gives content time to mount before it's actually seen.

---

### 5. Auto-play / auto-pause video

**Use when:** Background videos or product demos should only play when visible to save battery.

**API:** `useInView` driving a ref-based video control.

```tsx
const videoRef = useRef<HTMLVideoElement>(null)
const containerRef = useRef<HTMLDivElement>(null)
const isInView = useInView(containerRef, { amount: 0.5 })

useEffect(() => {
  if (!videoRef.current) return
  if (isInView) videoRef.current.play()
  else videoRef.current.pause()
}, [isInView])

return (
  <div ref={containerRef}>
    <video ref={videoRef} src="..." muted loop playsInline />
  </div>
)
```

---

### 6. Counter that starts when visible

**Use when:** Stats sections — "10,000+ customers," "99.9% uptime" — should count up when scrolled to.

**API:** `useInView` as a trigger, combined with a custom counter effect. (Motion+ has `AnimateNumber` for this; here's the free-tier version.)

```tsx
function CountUp({ to, duration = 2 }: { to: number; duration?: number }) {
  const ref = useRef<HTMLSpanElement>(null)
  const isInView = useInView(ref, { once: true })
  const [value, setValue] = useState(0)

  useEffect(() => {
    if (!isInView) return
    const start = performance.now()
    const tick = (now: number) => {
      const t = Math.min((now - start) / (duration * 1000), 1)
      setValue(Math.round(to * t))
      if (t < 1) requestAnimationFrame(tick)
    }
    requestAnimationFrame(tick)
  }, [isInView, to, duration])

  return <span ref={ref}>{value.toLocaleString()}</span>
}
```

---

### 7. Section-active navigation highlight

**Use when:** A sticky side nav or top nav should highlight which section is currently in view.

**API:** `useInView` per section, driving shared state.

```tsx
function Section({ id, onInView, children }: Props) {
  const ref = useRef<HTMLElement>(null)
  const isInView = useInView(ref, { amount: 0.5, margin: "-30% 0px -30% 0px" })

  useEffect(() => {
    if (isInView) onInView(id)
  }, [isInView, id, onInView])

  return <section ref={ref}>{children}</section>
}
```

The negative vertical margin on both sides creates a "band" in the middle of the viewport — the section is "active" only when it crosses the middle third.

---

## Scroll-linked

### 8. Top-of-page progress bar

**Use when:** A thin bar at the top of the page fills as the user scrolls through the entire document.

**API:** `useScroll` with no target (tracks document) → `scaleX`.

```tsx
"use client"
import { motion, useScroll } from "motion/react"

export function ScrollProgress() {
  const { scrollYProgress } = useScroll()
  return (
    <motion.div
      style={{ scaleX: scrollYProgress, originX: 0 }}
      className="fixed top-0 left-0 right-0 h-1 bg-accent origin-left z-50"
    />
  )
}
```

`originX: 0` is mandatory — without it, the bar scales from center.

---

### 9. Per-article reading progress

**Use when:** A progress indicator that tracks only the article body's progress, not the whole page (useful when footers and comments would skew the full-page calculation).

**API:** `useScroll` with a `target` ref.

```tsx
const articleRef = useRef<HTMLElement>(null)
const { scrollYProgress } = useScroll({
  target: articleRef,
  offset: ["start start", "end end"],
})

return (
  <>
    <motion.div
      style={{ scaleX: scrollYProgress, originX: 0 }}
      className="fixed top-0 left-0 right-0 h-1 bg-accent z-50"
    />
    <article ref={articleRef}>...</article>
  </>
)
```

Offset `["start start", "end end"]` means "progress goes 0 → 1 as the article's top scrolls from viewport top to viewport top, and the article's bottom scrolls to the bottom" — i.e., from "article just started" to "article finished."

---

### 10. Parallax (background slower than foreground)

**Use when:** Marketing sections with depth — a photo background that moves slower than the text in front, or multi-layer illustrations.

**API:** `useScroll` with target ref + `useTransform` per layer.

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end start"],
})

const bgY = useTransform(scrollYProgress, [0, 1], ["-15%", "15%"])
const fgY = useTransform(scrollYProgress, [0, 1], ["-50%", "50%"])

return (
  <section ref={ref} className="relative h-screen overflow-hidden">
    <motion.div style={{ y: bgY }} className="absolute inset-0 scale-110">
      <img src="/hero.jpg" className="w-full h-full object-cover" />
    </motion.div>
    <motion.div style={{ y: fgY }} className="relative z-10">
      <h1>Foreground text</h1>
    </motion.div>
  </section>
)
```

**Tuning:** smaller range (`-15%` to `15%`) = slower layer. Always scale the background by 110–120% so translation doesn't reveal edges.

---

### 11. Hero image zoom on scroll

**Use when:** A full-bleed hero image that slowly zooms in (or out) as you scroll past it.

**API:** `useScroll` + `useTransform` on `scale`.

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start start", "end start"],
})
const scale = useTransform(scrollYProgress, [0, 1], [1, 1.3])
const opacity = useTransform(scrollYProgress, [0, 0.8], [1, 0])

return (
  <section ref={ref} className="relative h-screen overflow-hidden">
    <motion.img
      src="/hero.jpg"
      style={{ scale, opacity }}
      className="absolute inset-0 w-full h-full object-cover"
    />
  </section>
)
```

---

### 12. Horizontal scroll section

**Use when:** A gallery, case studies grid, or features grid should scroll sideways while the user continues scrolling vertically.

**API:** `useScroll` on tall outer container + inner sticky wrapper + `useTransform` → `x`.

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start start", "end end"],
})

// -75% means the track travels 75% of its own width leftward.
// Tune based on number of panels: 4 panels across → -75%, 5 panels → -80%
const x = useTransform(scrollYProgress, [0, 1], ["0%", "-75%"])

return (
  <section ref={ref} className="relative h-[300vh]">
    <div className="sticky top-0 h-screen flex items-center overflow-hidden">
      <motion.div style={{ x }} className="flex gap-6 px-8">
        {panels.map((p) => (
          <article key={p.id} className="shrink-0 w-[80vw] max-w-[500px] h-[70vh]">
            {p.content}
          </article>
        ))}
      </motion.div>
    </div>
  </section>
)
```

**Rules of thumb:**
- Outer height = `(panels count × 80vh) + 100vh` approximately. Taller outer = slower sideways scroll.
- Panels must be `shrink-0` or fixed width — flex children would collapse.
- Don't forget `overflow-hidden` on the sticky wrapper — panels will overflow the viewport.

---

### 13. Pinned section with scroll-scrubbed animation

**Use when:** Product page feature reveals where a visual stays pinned and a sequence plays out as you scroll — the iPhone spin, the "how it works" three-step explainer.

**API:** Sticky container + `useScroll` target + multiple `useTransform` outputs.

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start start", "end end"],
})

const rotate = useTransform(scrollYProgress, [0, 1], [0, 360])
const step1Opacity = useTransform(scrollYProgress, [0, 0.25, 0.35], [1, 1, 0])
const step2Opacity = useTransform(scrollYProgress, [0.3, 0.4, 0.6, 0.7], [0, 1, 1, 0])
const step3Opacity = useTransform(scrollYProgress, [0.65, 0.75, 1], [0, 1, 1])

return (
  <section ref={ref} className="relative h-[300vh]">
    <div className="sticky top-0 h-screen grid place-items-center">
      <motion.div style={{ rotate }} className="w-64 h-64 bg-accent rounded-full" />
      <motion.p style={{ opacity: step1Opacity }} className="absolute">Step 1</motion.p>
      <motion.p style={{ opacity: step2Opacity }} className="absolute">Step 2</motion.p>
      <motion.p style={{ opacity: step3Opacity }} className="absolute">Step 3</motion.p>
    </div>
  </section>
)
```

**Pattern:** multi-stop input arrays create "windows" where an element is visible. `[0.3, 0.4, 0.6, 0.7]` with output `[0, 1, 1, 0]` means: invisible 0-0.3, fading in 0.3-0.4, visible 0.4-0.6, fading out 0.6-0.7.

---

### 14. Image reveal via clip-path

**Use when:** Images "open up" from the center as they enter view — a classic editorial effect.

**API:** `useScroll` target + `useTransform` on `clipPath`.

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "center center"],
})

const clipPath = useTransform(
  scrollYProgress,
  [0, 1],
  ["inset(0% 50% 0% 50%)", "inset(0% 0% 0% 0%)"]
)

return (
  <motion.div ref={ref} style={{ clipPath }} className="overflow-hidden">
    <img src="/photo.jpg" className="w-full" />
  </motion.div>
)
```

`inset()` values are top/right/bottom/left. Starting at `0% 50% 0% 50%` means the image is clipped to a vertical sliver in the middle; ending at `0% 0% 0% 0%` fully reveals it.

**Other reveal shapes:**
- Horizontal wipe: `inset(50% 0% 50% 0%)` → `inset(0% 0% 0% 0%)`
- Circle grow: `circle(0% at 50% 50%)` → `circle(100% at 50% 50%)`

---

### 15. Scroll-linked color / filter transitions

**Use when:** Background color shifts through a palette as you scroll, or a blur/saturation gradually clears.

**API:** `useTransform` with color or filter strings.

```tsx
const { scrollYProgress } = useScroll()
const backgroundColor = useTransform(
  scrollYProgress,
  [0, 0.5, 1],
  ["#0a0a0a", "#d94f2e", "#f2ece1"]
)
const blur = useTransform(scrollYProgress, [0, 0.3], ["blur(20px)", "blur(0px)"])

return (
  <>
    <motion.div style={{ backgroundColor }} className="fixed inset-0 -z-10" />
    <motion.img style={{ filter: blur }} src="..." />
  </>
)
```

**Performance note:** `filter` is GPU-accelerated. `backgroundColor` is not — use sparingly on large elements, or animate `color` on text only.

---

### 16. Sticky header that hides on scroll-down

**Use when:** Top nav that stays visible but slides out of the way when reading, reappearing when the user scrolls up to look for it.

**API:** `useScroll` + `useMotionValueEvent` to detect direction.

```tsx
const { scrollY } = useScroll()
const [hidden, setHidden] = useState(false)

useMotionValueEvent(scrollY, "change", (latest) => {
  const prev = scrollY.getPrevious() ?? 0
  if (latest > prev && latest > 100) setHidden(true)
  else setHidden(false)
})

return (
  <motion.header
    animate={{ y: hidden ? "-100%" : "0%" }}
    transition={{ duration: 0.3, ease: "easeInOut" }}
    className="fixed top-0 left-0 right-0 z-40 bg-white"
  >
    {/* nav */}
  </motion.header>
)
```

---

### 17. Scroll-driven number or text morph

**Use when:** A pricing figure, percentage, or stat changes value as you scroll through a comparison section.

**API:** `useTransform` with numeric ranges, driving text content via `useMotionValueEvent`.

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] })
const priceMV = useTransform(scrollYProgress, [0, 1], [29, 199])
const [price, setPrice] = useState(29)

useMotionValueEvent(priceMV, "change", (v) => setPrice(Math.round(v)))

return (
  <section ref={ref}>
    <p className="text-6xl">${price}</p>
  </section>
)
```

---

### 18. Springy smooth-scroll feel

**Use when:** Any scroll-linked animation feels too rigid — parallax that snaps, a progress bar that feels twitchy. Smooths the motion with physics.

**API:** `useSpring` wrapping the scroll motion value.

```tsx
const { scrollYProgress } = useScroll()
const smoothProgress = useSpring(scrollYProgress, {
  stiffness: 100,
  damping: 30,
  restDelta: 0.001,
})

return <motion.div style={{ scaleX: smoothProgress, originX: 0 }} className="..." />
```

**Tuning:** lower stiffness = more elastic feel. Higher damping = less bounce. Start with `{ stiffness: 100, damping: 30 }` and adjust.

**Don't confuse with:** Lenis or smooth-scroll libraries that override native scrolling. `useSpring` only smooths the _animation values_, not the scroll itself.

---

### 19. Scroll progress inside a carousel or scrollable div

**Use when:** A horizontally-scrolling carousel needs dots or a bar indicating current position.

**API:** `useScroll({ container: ref })` with `scrollX` / `scrollXProgress`.

```tsx
const containerRef = useRef<HTMLDivElement>(null)
const { scrollXProgress } = useScroll({ container: containerRef, axis: "x" })

return (
  <>
    <div ref={containerRef} className="flex overflow-x-auto snap-x snap-mandatory">
      {items.map((it) => <Card key={it.id} {...it} />)}
    </div>
    <motion.div style={{ scaleX: scrollXProgress, originX: 0 }} className="h-1 bg-accent" />
  </>
)
```

---

### 20. Stacking cards (deck-of-cards effect)

**Use when:** Feature cards that stack on top of each other as you scroll — popularized by Linear, Vercel, Stripe.

**API:** Pure CSS `position: sticky` with incrementing top offsets (no Motion needed for the stack itself), plus optional Motion for scale/opacity scrubbing per card.

```tsx
function StackCard({ index, total }: { index: number; total: number }) {
  const ref = useRef<HTMLDivElement>(null)
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ["start end", "start start"],
  })
  const scale = useTransform(scrollYProgress, [0, 1], [1, 1 - (total - index) * 0.04])

  return (
    <motion.div
      ref={ref}
      style={{ scale, top: `${80 + index * 20}px` }}
      className="sticky h-[70vh] bg-white shadow-xl rounded-lg"
    >
      {/* card content */}
    </motion.div>
  )
}
```

Each card gets a slightly larger `top` offset (`80px`, `100px`, `120px`...) and a subtle scale-down based on its position in the stack.

---

### 21. Marquee that speeds up on scroll

**Use when:** A horizontal text ticker that normally moves at a baseline speed but accelerates when the user scrolls.

**API:** `useScroll` + `useVelocity` + motion value composition.

```tsx
import { useScroll, useVelocity, useTransform, useSpring, motion } from "motion/react"

const { scrollY } = useScroll()
const scrollVelocity = useVelocity(scrollY)
const smoothVelocity = useSpring(scrollVelocity, { damping: 50, stiffness: 400 })
const velocityFactor = useTransform(smoothVelocity, [0, 1000], [0, 5], { clamp: false })

// Then drive your marquee's x translation by combining a baseline tick + velocityFactor
```

Full implementation requires a `useAnimationFrame` loop — see the Motion examples gallery for complete code.

---

### 22. 3D tilt / rotate driven by scroll

**Use when:** A card or image subtly rotates in 3D space as you scroll past — editorial / portfolio aesthetic.

**API:** `useScroll` target + `useTransform` on `rotateX` / `rotateY`.

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end start"],
})
const rotateX = useTransform(scrollYProgress, [0, 0.5, 1], [30, 0, -30])
const rotateY = useTransform(scrollYProgress, [0, 0.5, 1], [-10, 0, 10])

return (
  <div style={{ perspective: 1000 }}>
    <motion.div
      ref={ref}
      style={{ rotateX, rotateY, transformStyle: "preserve-3d" }}
      className="w-96 h-96 bg-gradient-to-br from-accent to-ink rounded-lg"
    />
  </div>
)
```

`perspective` must be set on the parent for 3D rotations to show depth.

---

### 23. SVG path drawing on scroll

**Use when:** A line illustration, signature, map route, data chart, or infographic draws itself as the user scrolls through the section. Very common in editorial, documentation, and storytelling sites.

**API:** `useScroll` target + `useTransform` mapping to `pathLength` via the `motion.path` shorthand.

```tsx
const ref = useRef<HTMLElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end center"],
})

return (
  <section ref={ref} className="relative">
    <svg viewBox="0 0 400 400" className="w-full">
      <motion.path
        d="M 50 200 Q 200 50 350 200 T 650 200"
        fill="none"
        stroke="currentColor"
        strokeWidth="2"
        style={{ pathLength: scrollYProgress }}
      />
    </svg>
  </section>
)
```

**Why `pathLength`:** Motion exposes this as a synthetic attribute that internally handles the `stroke-dasharray` / `stroke-dashoffset` math. Passing `0` hides the path, `1` shows it fully. Much cleaner than hand-calculating path length.

**Variants:**
- Multiple paths drawing in sequence: give each one a different `useTransform` range — `[0, 0.3]` for the first, `[0.3, 0.6]` for the second, etc.
- Signature effect: use a single handwritten-style path with `strokeLinecap="round"` and a slightly delayed `useSpring` for organic feel.
- Fill-on-complete: combine `pathLength` with `opacity` or `fill-opacity` that fades in during the last portion of the scroll range.

---

### 24. Split-text reveal (word or character by character)

**Use when:** A headline or paragraph reveals one word (or letter) at a time as the user scrolls. Editorial, portfolio, and landing-page hero sections.

**API:** Manually split the text, give each span its own `useTransform` range based on its index.

```tsx
function SplitTextReveal({ text }: { text: string }) {
  const ref = useRef<HTMLParagraphElement>(null)
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ["start 0.9", "start 0.25"],
  })
  const words = text.split(" ")

  return (
    <p ref={ref} className="text-4xl leading-tight">
      {words.map((word, i) => {
        const start = i / words.length
        const end = start + 1 / words.length
        return <Word key={i} word={word} range={[start, end]} progress={scrollYProgress} />
      })}
    </p>
  )
}

function Word({ word, range, progress }: {
  word: string
  range: [number, number]
  progress: MotionValue<number>
}) {
  const opacity = useTransform(progress, range, [0.15, 1])
  return (
    <motion.span style={{ opacity }} className="inline-block mr-[0.25em]">
      {word}
    </motion.span>
  )
}
```

**For character-level reveals:** replace `text.split(" ")` with `text.split("")` and render each character as its own `<motion.span>`. Be mindful of accessibility — wrap the whole block in an element with the full readable text as `aria-label`, and give the animated spans `aria-hidden="true"`.

**Performance caveat:** hundreds of per-character `useTransform` calls are fine, but for 1000+ characters, consider a single `useTransform` that computes a "cursor" index and class-toggle siblings, or use the Motion+ `splitText` utility.

---

### 25. Scroll-scrubbed video playback

**Use when:** Apple-style product pages where a cinematic video plays forward and backward based on scroll position. Also useful for before/after reveals, product rotations captured as video, or animated explainers.

**API:** `useScroll` + `useMotionValueEvent` on progress, setting `videoElement.currentTime` imperatively.

```tsx
"use client"

function ScrollScrubVideo({ src, duration }: { src: string; duration: number }) {
  const containerRef = useRef<HTMLDivElement>(null)
  const videoRef = useRef<HTMLVideoElement>(null)
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end end"],
  })

  useMotionValueEvent(scrollYProgress, "change", (progress) => {
    if (videoRef.current && !isNaN(duration)) {
      videoRef.current.currentTime = progress * duration
    }
  })

  return (
    <section ref={containerRef} className="relative h-[400vh]">
      <div className="sticky top-0 h-screen overflow-hidden">
        <video
          ref={videoRef}
          src={src}
          muted
          playsInline
          preload="auto"
          className="w-full h-full object-cover"
        />
      </div>
    </section>
  )
}
```

**Critical requirements:**
- Video must be **muted + playsInline** — some browsers won't allow currentTime scrubbing otherwise.
- Use a **frame-optimized format** (H.264 with frequent keyframes, or HEVC). Standard web videos with sparse keyframes scrub poorly — the browser has to decode from the nearest keyframe on every seek.
- Ideal clip length: 3–8 seconds at 24–30fps. Longer clips mean the user has to scroll further for each frame.
- Outer container height ≈ `(videoDuration / 2) × 100vh` for a natural feel.
- **Pre-encode for scrub**: tools like `ffmpeg -i input.mp4 -g 1 -c:v libx264 -preset slow output.mp4` force a keyframe on every frame (larger file, flawless scrubbing).

**Alternative:** for short sequences (<2s), a PNG image sequence driven by `useTransform` to pick an index is often smoother than video. Pre-load the frames as `<img>` tags with `display: none`.

---

### 26. Scroll-driven theme transition (light → dark)

**Use when:** A landing page where the visual theme shifts as the user scrolls through sections — warm hero → dark product showcase → bright CTA. Also useful for "journey" narratives (day-to-night, seasons, etc.).

**API:** `useTransform` driving CSS custom properties, applied to the document root or a full-bleed wrapper.

```tsx
"use client"

function ThemeScrollWrapper({ children }: { children: React.ReactNode }) {
  const { scrollYProgress } = useScroll()

  const background = useTransform(
    scrollYProgress,
    [0, 0.33, 0.66, 1],
    ["#f2ece1", "#0a0a0a", "#0a0a0a", "#f7d9c4"]
  )
  const color = useTransform(
    scrollYProgress,
    [0, 0.33, 0.66, 1],
    ["#141310", "#f2ece1", "#f2ece1", "#141310"]
  )
  const accent = useTransform(
    scrollYProgress,
    [0, 0.5, 1],
    ["#d94f2e", "#8af", "#d94f2e"]
  )

  return (
    <motion.div
      style={{
        backgroundColor: background,
        color,
        // expose as CSS variable so children can reference it
        ["--accent" as string]: accent,
        minHeight: "100vh",
      } as React.CSSProperties}
    >
      {children}
    </motion.div>
  )
}
```

Children then reference `var(--accent)` in their own styles. Buttons, borders, and links automatically update.

**Alternative pattern — class toggle at thresholds:** If the transition should be instant rather than continuous, use `useMotionValueEvent` to toggle a class on the root at certain progress thresholds:

```tsx
useMotionValueEvent(scrollYProgress, "change", (p) => {
  document.documentElement.classList.toggle("dark", p > 0.4)
})
```

This plays nicely with Tailwind dark mode and avoids animating `backgroundColor` on the entire page (which is main-thread work).

**Performance note:** `backgroundColor` on a full-viewport element is one of the few cases where animating a non-GPU property is acceptable — the alternative (layering two background elements and cross-fading their opacity) is also valid and more performant on large pages.

---

### 27. Multi-section orchestrated pinning

**Use when:** A longform storytelling page where multiple pinned sections hand off to each other — each one plays its own scrubbed animation, releases, the next one pins. Think Apple product pages, Stripe feature tours, NYT interactive articles.

**API:** Multiple `useScroll` instances, each targeting its own container ref. Each section is independent.

```tsx
"use client"

function StorySection({ children }: { children: (progress: MotionValue<number>) => React.ReactNode }) {
  const ref = useRef<HTMLElement>(null)
  const { scrollYProgress } = useScroll({
    target: ref,
    offset: ["start start", "end end"],
  })

  return (
    <section ref={ref} className="relative h-[300vh]">
      <div className="sticky top-0 h-screen overflow-hidden">
        {children(scrollYProgress)}
      </div>
    </section>
  )
}

export function Story() {
  return (
    <>
      <StorySection>
        {(progress) => {
          const scale = useTransform(progress, [0, 1], [1, 2])
          const opacity = useTransform(progress, [0.7, 1], [1, 0])
          return (
            <motion.div style={{ scale, opacity }} className="grid place-items-center h-full">
              <h2 className="text-8xl">Chapter one</h2>
            </motion.div>
          )
        }}
      </StorySection>

      <StorySection>
        {(progress) => {
          const x = useTransform(progress, [0, 1], ["-50%", "50%"])
          return (
            <motion.img
              src="/chapter-2.jpg"
              style={{ x }}
              className="w-[200%] h-full object-cover"
            />
          )
        }}
      </StorySection>

      <StorySection>
        {(progress) => {
          const rotate = useTransform(progress, [0, 1], [0, 360])
          return (
            <motion.div style={{ rotate }} className="grid place-items-center h-full">
              {/* chapter 3 */}
            </motion.div>
          )
        }}
      </StorySection>
    </>
  )
}
```

**Pattern rules:**
- Each `StorySection` has its own `position: sticky` wrapper so they hand off cleanly as the user scrolls.
- No need to coordinate progress globally — each section is self-contained. React hooks inside the render prop are OK because each `StorySection` creates its own component instance.
- Vary the outer height per section (`200vh` for short sections, `400vh` for complex scrubs) to pace the story.
- Add spacer divs between sections if you want a "breathing room" gap where nothing is pinned.

**When not to use:** if all the sections need to share state (e.g., a single element that travels across all of them), use one large container with regions. Multi-pinning is for independent scenes.

---

## Anti-patterns — don't do these

- **Don't animate `top`, `left`, `width`, `height` for scroll effects** — they're not GPU-accelerated and cause layout thrash. Use `x`, `y`, `scale` instead.
- **Don't wrap every section in `useScroll`** — use `whileInView` for simple reveals. `useScroll` is for continuous scrubbing.
- **Don't use `useEffect` + `window.addEventListener('scroll')`** if Motion is already installed — `useScroll` does this more efficiently and can upgrade to `ScrollTimeline`.
- **Don't forget `overflow-hidden` on horizontal scroll containers** — panels will spill out and break the layout.
- **Don't use `whileInView` with `once: false` on performance-sensitive pages** — re-triggering reveals on every entry is expensive and usually not what the user wants.
