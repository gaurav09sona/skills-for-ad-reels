# Motion scroll API cheatsheet (React)

Quick reference for all scroll-related Motion APIs. Import everything from `motion/react`.

## `motion` component

Any HTML/SVG element can be animated by prefixing with `motion.`:

```tsx
<motion.div />   <motion.section />   <motion.img />   <motion.path />
```

### Scroll-relevant props

```tsx
<motion.div
  initial={{ opacity: 0, y: 40 }}        // starting state
  animate={{ opacity: 1 }}                // target state (for on-mount)
  whileInView={{ opacity: 1, y: 0 }}      // target when scrolled into viewport
  viewport={{
    once: true,                           // animate only first time (default: false)
    amount: 0.3,                          // 0..1 or "all" — % visible to trigger
    margin: "0px 0px -100px 0px",         // like IntersectionObserver rootMargin
    root: scrollContainerRef,             // ref for custom scroll parent
  }}
  transition={{ duration: 0.6, ease: "easeOut" }}
  style={{ x, y, scale, rotate, opacity }}  // motion values go here
/>
```

### Style props that accept motion values

- Transforms: `x`, `y`, `z`, `scale`, `scaleX`, `scaleY`, `rotate`, `rotateX`, `rotateY`, `rotateZ`, `skewX`, `skewY`
- `opacity`, `filter`, `clipPath`, `backgroundColor`, `color`, `borderRadius`
- `originX`, `originY` (transform origin)
- Any CSS custom property (`--my-var`)

---

## `useScroll()` — scroll-linked animations

Returns `{ scrollX, scrollY, scrollXProgress, scrollYProgress }`, all `MotionValue`s.

### No arguments → tracks document scroll

```tsx
const { scrollYProgress } = useScroll()
// scrollYProgress: 0 at page top, 1 at page bottom
```

### With `target` → tracks a specific element's progress

```tsx
const ref = useRef(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end start"],  // see Offset grammar below
})
```

### With `container` → tracks scroll inside a scrollable element

```tsx
const containerRef = useRef(null)
const { scrollXProgress } = useScroll({
  container: containerRef,
  axis: "x",
})
```

### Options

| Option | Type | Description |
|---|---|---|
| `target` | `RefObject` | Element whose progress-through-viewport to track |
| `container` | `RefObject` | Scrollable element (defaults to window) |
| `axis` | `"x"` \| `"y"` | Which axis to track (defaults to `"y"`) |
| `offset` | `[string, string]` | Start and end points of the tracking range |
| `layoutEffect` | `boolean` | Use `useLayoutEffect` instead of `useEffect` |

### Offset grammar

Each offset point is `"<target-edge> <container-edge>"`. Edges can be:
- `start`, `center`, `end` — named positions
- `0`, `0.5`, `1` — or numeric (0 = start, 1 = end)
- `"100px"`, `"50%"` — or exact values

Common combinations:

| Offset | Meaning |
|---|---|
| `["start end", "end start"]` | Full traversal — enters bottom to exits top |
| `["start end", "start start"]` | Entry only — enters bottom until pinned at top |
| `["start start", "end end"]` | Full scroll through a tall container |
| `["start end", "center center"]` | Enters until centered |
| `["end end", "end start"]` | Exit phase only |

---

## `useTransform()` — map motion values

```tsx
const output = useTransform(input, inputRange, outputRange, options?)
```

### Simple linear map

```tsx
const y = useTransform(scrollYProgress, [0, 1], [0, 200])
// scrollYProgress = 0 → y = 0
// scrollYProgress = 1 → y = 200
```

### Multi-stop interpolation

```tsx
const opacity = useTransform(
  scrollYProgress,
  [0, 0.3, 0.7, 1],
  [0, 1, 1, 0]
)
// Fades in 0 → 0.3, stays visible 0.3 → 0.7, fades out 0.7 → 1
```

### Colors

```tsx
const bg = useTransform(scrollYProgress, [0, 0.5, 1], ["#f00", "#0f0", "#00f"])
```

### CSS strings (filters, transforms, clipPath)

```tsx
const filter = useTransform(scrollYProgress, [0, 1], ["blur(20px)", "blur(0px)"])
const clip = useTransform(
  scrollYProgress,
  [0, 1],
  ["inset(0% 50% 0% 50%)", "inset(0% 0% 0% 0%)"]
)
```

### With a function (for custom logic)

```tsx
const doubled = useTransform(() => scrollYProgress.get() * 2)
```

### Options

| Option | Type | Default | Description |
|---|---|---|---|
| `clamp` | `boolean` | `true` | Clamp output to range (disable for unbounded parallax) |
| `ease` | `EasingFunction` | linear | Easing between stops |
| `mixer` | function | auto | Custom value mixing |

---

## `useSpring()` — smooth a motion value

```tsx
const smooth = useSpring(scrollYProgress, {
  stiffness: 100,
  damping: 30,
  restDelta: 0.001,
})
```

### Preset feels

| Purpose | stiffness | damping |
|---|---|---|
| Gentle smoothing (progress bar) | 100 | 30 |
| Springy (playful) | 200 | 15 |
| Tight (responsive) | 400 | 40 |
| Very smooth (sluggish) | 50 | 40 |

---

## `useInView()` — boolean state when element is visible

```tsx
const ref = useRef(null)
const isInView = useInView(ref, options)
```

### Options

| Option | Type | Description |
|---|---|---|
| `once` | `boolean` | Only flip to `true` once (never back to `false`) |
| `amount` | `number \| "some" \| "all"` | How much must be visible (0..1) |
| `margin` | `string` | Like CSS `rootMargin`: `"0px -20px 0px 100px"` |
| `root` | `RefObject` | Custom scroll container |
| `initial` | `boolean` | Initial value before first check |

### Usage

```tsx
<div ref={ref}>
  {isInView ? "Visible" : "Hidden"}
</div>
```

---

## `useMotionValueEvent()` — react to motion value changes

```tsx
useMotionValueEvent(motionValue, eventName, callback)
```

Events: `"change"`, `"animationStart"`, `"animationComplete"`, `"animationCancel"`.

```tsx
const { scrollY } = useScroll()
useMotionValueEvent(scrollY, "change", (latest) => {
  console.log("scroll:", latest)
})
```

### Detect scroll direction

```tsx
useMotionValueEvent(scrollY, "change", (latest) => {
  const prev = scrollY.getPrevious() ?? 0
  const direction = latest > prev ? "down" : "up"
  // ...
})
```

---

## `useReducedMotion()` — respect OS-level motion preference

```tsx
const shouldReduceMotion = useReducedMotion()

<motion.div
  initial={shouldReduceMotion ? false : { opacity: 0, y: 40 }}
  whileInView={shouldReduceMotion ? {} : { opacity: 1, y: 0 }}
/>
```

---

## Motion value methods

A `MotionValue` (returned by `useScroll`, `useTransform`, `useSpring`) has:

| Method | Returns | Description |
|---|---|---|
| `.get()` | current value | Read the latest value synchronously |
| `.getPrevious()` | previous value | Read the value before the last change |
| `.set(v)` | void | Imperatively set the value |
| `.on(event, cb)` | unsubscribe | Subscribe to events |

---

## Transitions — common shapes

```tsx
// Tween (default)
transition={{ duration: 0.6, ease: "easeOut" }}

// Spring
transition={{ type: "spring", stiffness: 200, damping: 20 }}

// Per-property transitions
transition={{
  opacity: { duration: 0.3 },
  y: { type: "spring", stiffness: 100 },
}}

// Stagger (on parent with variants)
transition={{ staggerChildren: 0.1, delayChildren: 0.2 }}
```

### Common easings

`"linear"`, `"easeIn"`, `"easeOut"`, `"easeInOut"`, `"circIn"`, `"circOut"`, `"circInOut"`, `"backIn"`, `"backOut"`, `"anticipate"` — or a `[number, number, number, number]` cubic bezier.

---

## SSR / Next.js App Router

Every file using Motion scroll hooks needs `"use client"`:

```tsx
"use client"

import { motion, useScroll } from "motion/react"
```

Rule of thumb: isolate scroll logic into leaf components so the rest of the tree can stay as server components.

---

## Imports — what comes from where

All from `motion/react`:

```tsx
import {
  motion,                    // components: motion.div, motion.section, etc.
  AnimatePresence,           // unmount animations
  useScroll,                 // scroll motion values
  useInView,                 // boolean visibility state
  useTransform,              // map motion values
  useSpring,                 // smooth motion values
  useMotionValue,            // create a motion value manually
  useMotionValueEvent,       // subscribe to changes
  useVelocity,               // derive velocity from a motion value
  useReducedMotion,          // OS-level motion preference
  useAnimate,                // imperative animation API
} from "motion/react"
```
