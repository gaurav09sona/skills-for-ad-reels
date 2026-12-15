# Converting hand-rolled scroll code to Motion

A playbook for replacing vanilla JS scroll logic with Motion's React APIs. Every pattern below is a real before/after, not theoretical.

## Recognizing hand-rolled scroll code

Look for these signals in the user's existing code:

- `window.addEventListener('scroll', ...)` — manual scroll listener
- `requestAnimationFrame` loops tied to scroll
- `IntersectionObserver` with a class-toggle callback
- `getBoundingClientRect()` called inside scroll handlers
- Manual `lerp()` / `clamp()` helpers mapping scroll to values
- `ticking = false` rAF throttle patterns
- CSS `transform` strings being assembled and assigned in JS

All of these can be replaced with Motion hooks, usually shrinking the code by 60–80%.

## The three canonical conversions

### Conversion 1: IntersectionObserver → `whileInView` or `useInView`

**Before:**

```tsx
useEffect(() => {
  const items = document.querySelectorAll(".reveal-item")
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("visible")
          observer.unobserve(e.target)
        }
      })
    },
    { threshold: 0.15 }
  )
  items.forEach((el) => observer.observe(el))
  return () => observer.disconnect()
}, [])
```

```css
.reveal-item {
  opacity: 0;
  transform: translateY(40px);
  transition: opacity 0.6s, transform 0.6s;
}
.reveal-item.visible {
  opacity: 1;
  transform: translateY(0);
}
```

**After:**

```tsx
<motion.div
  initial={{ opacity: 0, y: 40 }}
  whileInView={{ opacity: 1, y: 0 }}
  viewport={{ once: true, amount: 0.15 }}
  transition={{ duration: 0.6 }}
>
  ...
</motion.div>
```

**What got removed:** the entire `useEffect`, the observer setup, the cleanup, the class-toggle CSS. The `threshold: 0.15` became `amount: 0.15`.

**When to use `useInView` instead:** If the trigger should affect something other than the element itself (e.g., start a video, mount a heavy chart, update a parent's active state), use `useInView`:

```tsx
const ref = useRef(null)
const isInView = useInView(ref, { once: true, amount: 0.15 })
// Then: use isInView in conditional renders, effects, etc.
```

---

### Conversion 2: Scroll listener + rAF + manual progress math → `useScroll` + `useTransform`

This is the biggest win — usually turns 30 lines of rAF boilerplate into 5 lines.

**Before (parallax via manual math):**

```tsx
useEffect(() => {
  const el = document.querySelector(".parallax-bg")
  const stage = document.querySelector(".parallax-stage")
  let ticking = false

  const update = () => {
    const rect = stage.getBoundingClientRect()
    const vh = window.innerHeight
    const progress = Math.max(0, Math.min(1, (vh - rect.top) / (vh + rect.height)))
    const shift = (progress - 0.5) * 2 // -1..1
    el.style.transform = `translateY(${shift * 15}%) scale(1.15)`
    ticking = false
  }

  const onScroll = () => {
    if (!ticking) {
      requestAnimationFrame(update)
      ticking = true
    }
  }

  update()
  window.addEventListener("scroll", onScroll, { passive: true })
  window.addEventListener("resize", onScroll)
  return () => {
    window.removeEventListener("scroll", onScroll)
    window.removeEventListener("resize", onScroll)
  }
}, [])
```

**After:**

```tsx
const ref = useRef(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end start"],
})
const y = useTransform(scrollYProgress, [0, 1], ["-15%", "15%"])

return (
  <div ref={ref} className="parallax-stage">
    <motion.div style={{ y }} className="parallax-bg scale-110" />
  </div>
)
```

**What happened:**
- `useScroll({ target, offset })` replaces the `getBoundingClientRect` math. The `offset: ["start end", "end start"]` gives the same "0 when entering, 1 when exiting" behavior.
- `useTransform(progress, [0,1], [-15%, 15%])` replaces the manual `lerp` / shift math.
- Motion handles rAF throttling, resize, and cleanup internally.
- Bonus: Motion upgrades this to GPU-accelerated `ScrollTimeline` automatically since `y` is a transform.

---

### Conversion 3: Manual progress bar → `scrollYProgress` directly

**Before:**

```tsx
const [progress, setProgress] = useState(0)

useEffect(() => {
  const update = () => {
    const total = document.documentElement.scrollHeight - window.innerHeight
    setProgress(total > 0 ? window.scrollY / total : 0)
  }
  update()
  window.addEventListener("scroll", update, { passive: true })
  return () => window.removeEventListener("scroll", update)
}, [])

return <div style={{ transform: `scaleX(${progress})`, transformOrigin: "left" }} />
```

**After:**

```tsx
const { scrollYProgress } = useScroll()
return <motion.div style={{ scaleX: scrollYProgress, originX: 0 }} />
```

**Why this is better:** the `useState` version re-renders the entire component on every scroll frame. Motion values update DOM styles directly without re-rendering — dramatically faster on pages with any other React state.

---

## Quick-reference mapping table

| Hand-rolled pattern | Motion equivalent |
|---|---|
| `new IntersectionObserver((entries) => ...)` + class toggle | `<motion.div whileInView={...} viewport={{ once: true }}>` |
| `IntersectionObserver` driving React state | `useInView(ref, options)` |
| `window.addEventListener('scroll', handler)` | `useScroll()` + `useMotionValueEvent(scrollY, 'change', ...)` |
| `requestAnimationFrame` loop reading scroll | `useScroll()` + `useTransform(...)` |
| `getBoundingClientRect()` + viewport math | `useScroll({ target: ref, offset: [...] })` |
| `lerp(a, b, progress)` | `useTransform(progress, [0, 1], [a, b])` |
| Multi-stop interpolation (manual piecewise) | `useTransform(progress, [0, 0.3, 0.7, 1], [a, b, c, d])` |
| Manual smoothing / easing of scroll values | `useSpring(motionValue, { stiffness, damping })` |
| `el.style.transform = \`translateY(${y}px)\`` in scroll handler | `<motion.div style={{ y: motionValue }}>` |
| `document.documentElement.scrollHeight` math | `scrollYProgress` (already 0..1) |
| `window.scrollY > X ? 'down' : 'up'` direction tracking | `useMotionValueEvent(scrollY, 'change', (v) => scrollY.getPrevious())` |
| Manual resize listener to recalculate | None needed — Motion handles it |
| Per-element `IntersectionObserver` for staggered reveal | Variants + `staggerChildren` on parent |

---

## Step-by-step conversion checklist

When the user shares hand-rolled scroll code, walk through this:

1. **Identify the mechanism.** Is it IntersectionObserver (trigger) or scroll listener (continuous)? This decides between `whileInView`/`useInView` vs. `useScroll`.
2. **Identify the input range.** Is it the whole document? A specific element's progress through the viewport? A scrollable container? This maps to `useScroll`'s options.
3. **Identify the output.** What property is being set? What's the input → output mapping? This becomes `useTransform`.
4. **Check GPU-acceleration.** Is the code setting `top`/`left`/`width`/`height`? Suggest switching to `x`/`y`/`scale` on the way.
5. **Remove the lifecycle code.** Delete `useEffect`, the cleanup, the rAF throttle, the resize listener, the manual state.
6. **Add `"use client"` if in Next.js App Router.** Any file with Motion scroll hooks must be a client component.
7. **Verify reduced-motion.** If the original code respected `prefers-reduced-motion`, port that behavior to `useReducedMotion`.

---

## Real-world conversion: the full scroll-effects demo page

A concrete case: converting a hand-rolled rAF-throttled scroll handler that drove 8 different effects (progress bar, parallax, scrub rings, kinetic marquees, word reveal, morphing blob, horizontal scroll, HUD).

**Original approach:** one global `requestAnimationFrame` loop listening to window scroll, reading each element's `getBoundingClientRect()`, calculating per-element progress, and setting inline transforms. ~180 lines of scroll logic.

**Motion equivalent:** each effect becomes its own component using the right hook.

```tsx
// Progress bar — was 12 lines, now 2
const { scrollYProgress } = useScroll()
<motion.div style={{ scaleX: scrollYProgress, originX: 0 }} />

// Parallax — was 25 lines, now 6
const ref = useRef(null)
const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] })
const bgY = useTransform(scrollYProgress, [0, 1], ["-10%", "10%"])
const midY = useTransform(scrollYProgress, [0, 1], ["-30%", "30%"])
const fgY = useTransform(scrollYProgress, [0, 1], ["-60%", "60%"])

// Horizontal scroll — was 20 lines, now 5
const { scrollYProgress } = useScroll({ target: wrapRef, offset: ["start start", "end end"] })
const x = useTransform(scrollYProgress, [0, 1], [0, -maxShift])

// Morph — was 35 lines of keyframe interpolation, now ~10
const rotate = useTransform(scrollYProgress, [0, 1], [0, 360])
const scale = useTransform(scrollYProgress, [0, 0.5, 1], [0.6, 1, 0.6])
const bg = useTransform(scrollYProgress, [0, 0.5, 1], ["#141310", "#d94f2e", "#141310"])
```

Total reduction: roughly 180 lines → 40 lines, while also gaining GPU acceleration and cross-browser consistency for free.

---

## Migration edge cases

**The hand-rolled code uses a library like Lenis for smooth scroll.**
Motion is compatible with Lenis — keep Lenis for the scroll smoothing itself and use Motion for the animations. Don't try to replace Lenis with `useSpring` — they solve different problems (Lenis smooths the browser's scroll position; `useSpring` smooths an animation value derived from scroll).

**The hand-rolled code pins an element with `position: fixed` + JS.**
Switch to `position: sticky` in CSS and let Motion drive the content. Sticky is the modern way and avoids all the edge cases of fixed-positioning (layout thrash when pinning, needing to manually restore flow).

**The hand-rolled code uses GSAP ScrollTrigger.**
GSAP is a fine library and Motion isn't always a direct replacement — GSAP's scrub/timeline system is more powerful for complex choreographed sequences. But for 80% of typical website scroll effects, Motion is simpler and lighter. Translate piece by piece: `ScrollTrigger` → `useScroll`, `scrub: true` → `useTransform`, `pin: true` → CSS `position: sticky`.

**The code is in a non-React context (plain HTML page).**
Motion has a vanilla JS API (`scroll()`, `animate()`, `inView()`) that works outside React. Point the user to `motion.dev/docs/scroll` — but this skill is scoped to React.
