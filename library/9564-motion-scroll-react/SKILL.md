---
name: motion-scroll-react
description: Build scroll-driven animations in React using the Motion library (motion/react, formerly Framer Motion). Use this skill whenever the user is working in a React, Next.js, Remix, or Vite+React project and wants any kind of scroll animation — fade-on-enter, reveal, parallax, progress bar, sticky sections, horizontal scroll, scroll-scrubbed animations, scroll-direction-aware headers, or scroll-linked color/filter/transform changes. Also use it when converting hand-rolled scroll handlers (IntersectionObserver, requestAnimationFrame, window.addEventListener('scroll')) to Motion, or when choosing between scroll-triggered vs. scroll-linked approaches for a given use case. Trigger this skill even when the user doesn't mention "Motion" by name — any React scroll animation request should activate it.
---

# Motion scroll animations for React

This skill covers building scroll-driven animations in React using the **Motion** library (`motion` on npm, imported from `motion/react`). Motion is the successor to Framer Motion — same core API, rebranded and independent of Framer.

The core job when using this skill is two-fold:

1. **Pick the right effect for the user's use case** — decide between scroll-triggered vs. scroll-linked, pick the API (`whileInView`, `useScroll`, `useInView`, etc.), and know which CSS properties stay GPU-accelerated.
2. **Write production-ready implementation** — real copy-paste code using Motion's current React API (`motion/react` import path, `motion.div` component, hooks with motion values).

## When this skill applies

Use this skill whenever the user's React project needs any of these:

- Elements that fade, slide, scale, or blur as they enter the viewport
- A scroll progress bar (top of page, chapter indicator, reading progress)
- Parallax backgrounds or multi-layer depth effects
- Pinned sections where content scrolls past a fixed element
- Horizontal scroll sections (vertical scroll → sideways motion)
- Scroll-scrubbed animations (scrubbing back and forth rewinds/replays)
- Sticky headers that hide on scroll-down and reveal on scroll-up
- Any property (color, filter, clipPath, rotate) bound to scroll position
- Image reveals driven by scroll (clip-path expanding)
- Text reveals, staggered cards, timeline dots with per-element progress
- SVG paths that draw themselves on scroll (lines, signatures, map routes)
- Split-text reveals (word-by-word or character-by-character)
- Scroll-scrubbed video playback (Apple-style cinematic product pages)
- Scroll-driven theme transitions (light → dark, palette shifts)
- Multi-section orchestrated pinning (longform storytelling pages)
- Converting existing vanilla JS scroll code (rAF + IntersectionObserver) to Motion

## The two fundamental types

Every scroll effect in Motion is one of two things. Always identify which one before writing code:

**Scroll-triggered** → animation fires _once_ when an element enters/leaves the viewport. Uses `whileInView` or `useInView`. Backed by a pooled `IntersectionObserver` (~0.5kb overhead).

**Scroll-linked** → animation progress is _continuously bound_ to scroll position. Uses `useScroll`. Backed by the browser's native `ScrollTimeline` API when possible (GPU-accelerated, runs off the main thread), with a JS fallback.

If the user says "fade in when visible," "animate on scroll," "lazy-load," or "reveal" — it's scroll-triggered.
If the user says "as I scroll," "follows the scrollbar," "parallax," "progress," "scrub," or "pin" — it's scroll-linked.

## Setup — what Claude should assume and verify

The package is `motion`. Import React APIs from `motion/react`. The latest version at time of writing is 12.37.0.

```bash
npm install motion
```

```tsx
import { motion, useScroll, useTransform, useSpring, useInView, useMotionValueEvent } from "motion/react"
```

**Important migration notes:**
- The old `framer-motion` package still works but is in maintenance mode. New projects use `motion`.
- The import path `motion/react` is required. Importing from `motion` alone gives the vanilla-JS API, not the React components.
- `motion.div`, `motion.section`, etc. all work — any HTML element has a `motion.*` equivalent.

## Decision framework — which API for which use case

Read `references/use-cases.md` for the full catalog of use cases mapped to the right Motion API, with code for each. That file is the main reference — consult it for any specific effect the user asks about.

Quick lookup:

| User says... | Use |
|---|---|
| "fade in on scroll", "reveal when visible", "animate when they see it" | `whileInView` on a `motion.*` component |
| "lazy-load", "start video when visible", "trigger when in viewport" | `useInView` hook (returns boolean) |
| "progress bar at the top", "reading indicator" | `useScroll` → `scaleX: scrollYProgress` |
| "parallax background", "layers moving at different speeds" | `useScroll` + `useTransform` with target ref |
| "horizontal scroll section", "sideways panels" | `useScroll` on tall container + sticky wide inner |
| "sticky header that hides on scroll down" | `useScroll` + `useMotionValueEvent` on `scrollY` |
| "color/blur/rotate changes as I scroll" | `useScroll` + `useTransform` on any CSS prop |
| "image reveals as I scroll past it" | `useScroll` with target ref + `useTransform` on `clipPath` |
| "springy smooth scroll animation" | Wrap the scroll motion value in `useSpring` |
| "scroll inside a carousel/scrollable div" | `useScroll({ container: ref })` |
| "draw an SVG line / signature / map route on scroll" | `useScroll` + `pathLength` on `motion.path` |
| "reveal text word by word / letter by letter as I scroll" | Split text into spans, per-span `useTransform` on opacity |
| "scrub a video with scroll" (Apple-style product page) | `useMotionValueEvent` on `scrollYProgress` → set `video.currentTime` |
| "theme / dark mode shifts as I scroll" | `useTransform` → CSS custom properties or class toggle |
| "multiple pinned storytelling sections" | Multiple `useScroll` instances, each targeting its own sticky container |

## Implementation patterns

### Pattern 1: Scroll-triggered reveal (most common)

The simplest scroll effect — an element animates once when it scrolls into view.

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

Key knobs:
- `viewport.once: true` — animate only the first time (standard for reveals; without this it'll re-animate every time it re-enters)
- `viewport.amount: 0.3` — 30% of element must be visible before triggering. Use `0.5` for "half visible," `"all"` to require full visibility.
- `viewport.margin: "0px 0px -100px 0px"` — trigger 100px before entering (useful for "anticipation")

### Pattern 2: Scroll progress bar

```tsx
const { scrollYProgress } = useScroll()

return (
  <motion.div
    style={{ scaleX: scrollYProgress, originX: 0 }}
    className="fixed top-0 left-0 right-0 h-1 bg-black z-50"
  />
)
```

`originX: 0` is required — without it the bar scales from the center.

### Pattern 3: Parallax with target-relative progress

```tsx
const ref = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end start"], // from "top hits viewport bottom" to "bottom hits viewport top"
})

const bgY = useTransform(scrollYProgress, [0, 1], ["-20%", "20%"])
const fgY = useTransform(scrollYProgress, [0, 1], ["-60%", "60%"])

return (
  <div ref={ref} className="relative h-screen overflow-hidden">
    <motion.div style={{ y: bgY }} className="absolute inset-0">
      {/* slow background layer */}
    </motion.div>
    <motion.div style={{ y: fgY }} className="relative z-10">
      {/* fast foreground layer */}
    </motion.div>
  </div>
)
```

The `offset` option is the key to element-relative parallax. See `references/use-cases.md` for the full offset grammar.

### Pattern 4: Horizontal scroll section

```tsx
const containerRef = useRef<HTMLDivElement>(null)
const { scrollYProgress } = useScroll({
  target: containerRef,
  offset: ["start start", "end end"],
})

const x = useTransform(scrollYProgress, [0, 1], ["0%", "-75%"])

return (
  <section ref={containerRef} className="relative h-[300vh]">
    <div className="sticky top-0 h-screen overflow-hidden flex items-center">
      <motion.div style={{ x }} className="flex gap-5">
        {items.map((item) => (
          <div key={item.id} className="shrink-0 w-[400px]">
            {item.content}
          </div>
        ))}
      </motion.div>
    </div>
  </section>
)
```

Rules:
- Outer container gets tall viewport height (`300vh`, `400vh`) — taller = slower horizontal scroll
- Inner wrapper is `position: sticky`, `height: 100vh`
- The flex row uses `x` from `useTransform` — don't animate `translateX` or `left`
- `-75%` means the row travels 75% of its own width leftward; tune based on how many panels fit

### Pattern 5: Scroll-direction-aware sticky header

```tsx
const { scrollY } = useScroll()
const [hidden, setHidden] = useState(false)

useMotionValueEvent(scrollY, "change", (latest) => {
  const prev = scrollY.getPrevious() ?? 0
  if (latest > prev && latest > 100) setHidden(true)   // scrolling down, past 100px
  else setHidden(false)                                 // scrolling up
})

return (
  <motion.header
    animate={{ y: hidden ? "-100%" : "0%" }}
    transition={{ duration: 0.3 }}
    className="fixed top-0 left-0 right-0 z-40"
  >
    {/* header content */}
  </motion.header>
)
```

## Converting hand-rolled scroll code to Motion

See `references/conversion-guide.md` for a full playbook. The short version:

| Hand-rolled pattern | Motion replacement |
|---|---|
| `IntersectionObserver` + class toggle | `whileInView` or `useInView` |
| `window.addEventListener('scroll', ...)` + rAF throttle | `useScroll` + `useTransform` |
| Manual `getBoundingClientRect()` progress calc | `useScroll({ target: ref, offset: [...] })` |
| `lerp()` between scroll positions | `useTransform(scrollY, [in1, in2], [out1, out2])` |
| Manual `requestAnimationFrame` smoothing | `useSpring(scrollYProgress, { stiffness, damping })` |
| `document.documentElement.scrollHeight` math | `scrollYProgress` (already 0..1) |

The conversion almost always results in 60–80% less code. A typical hand-rolled parallax is ~30 lines of rAF + math; Motion's version is 5–6 lines.

## Offsets — the grammar for scroll tracking ranges

`useScroll` with a `target` takes an `offset` array of two strings: `[startPoint, endPoint]`. Each point has the form `"<target-edge> <container-edge>"`:

- `"start end"` — top of target meets bottom of viewport (just entering)
- `"start start"` — top of target meets top of viewport
- `"end end"` — bottom of target meets bottom of viewport
- `"end start"` — bottom of target meets top of viewport (just exited)
- `"center center"` — target center meets container center

So `offset: ["start end", "end start"]` means "track from when the target first appears at the bottom, until it has fully exited at the top." That's the full-viewport-traversal range. For reveals, `["start end", "end end"]` is more common (tracks only the entry phase).

## Performance — what Motion gives you for free

Motion is the only library that upgrades scroll animations to the browser's native `ScrollTimeline` API when the animated property is GPU-accelerable. That means:

- **Always GPU-accelerated**: `transform` (x, y, scale, rotate), `opacity`, `filter`, `clipPath`
- **Main-thread only**: any other property (backgroundColor, width, height, custom CSS properties)

When writing scroll-linked animations, prefer the first group. If the user asks for something like "the section width grows on scroll," suggest `scaleX` instead of animating `width` — it's visually identical and runs on the compositor.

## Accessibility — always honor reduced motion

Motion provides `useReducedMotion`:

```tsx
import { useReducedMotion } from "motion/react"

const shouldReduceMotion = useReducedMotion()

<motion.div
  initial={shouldReduceMotion ? false : { opacity: 0, y: 40 }}
  whileInView={shouldReduceMotion ? {} : { opacity: 1, y: 0 }}
/>
```

Include this in any scroll animation that involves significant motion (parallax, horizontal scroll, pinned sections). Simple opacity fades are generally fine to leave on — they don't cause vestibular issues. Translation/rotation/scaling changes should always be conditional.

## Server-side rendering (Next.js App Router)

All components using `useScroll`, `useInView`, `useMotionValueEvent`, or `useReducedMotion` must be Client Components. Add `"use client"` at the top of the file, or isolate the scroll logic into a small client component imported into a server component.

```tsx
// app/components/ScrollProgress.tsx
"use client"

import { motion, useScroll } from "motion/react"

export function ScrollProgress() {
  const { scrollYProgress } = useScroll()
  return <motion.div style={{ scaleX: scrollYProgress, originX: 0 }} className="..." />
}
```

## Common mistakes to avoid

- **Animating `top`/`left` instead of `x`/`y`** — breaks GPU acceleration. Always use transforms.
- **Forgetting `originX: 0` on progress bars** — the bar will scale from the center.
- **Setting `viewport={{ once: true }}` but expecting re-animation** — these are mutually exclusive. Remove `once` if the animation should replay.
- **Wrapping the entire page in one `useScroll`** — use element-targeted `useScroll` with refs for per-section effects. The document-level scroll should only drive global effects (progress bar, back-to-top visibility).
- **Using `whileInView` for scrubbing** — `whileInView` is a binary trigger. For scrub, use `useScroll` + `useTransform`.
- **Skipping `"use client"` in Next.js App Router** — results in an opaque build error.
- **Not setting container height for sticky/horizontal sections** — the parent must be tall enough for the sticky element to have scroll distance.

## Reference files

- `references/use-cases.md` — Full catalog of 20+ scroll effect use cases with recommendations, code, and trade-offs. Consult this when deciding between approaches or when the user asks for a specific effect by name.
- `references/conversion-guide.md` — Step-by-step conversion patterns from hand-rolled scroll code (IntersectionObserver, rAF loops, scroll listeners) to Motion. Consult this when the user has existing vanilla JS scroll logic or asks "how do I simplify this?"
- `references/api-cheatsheet.md` — Concise reference of all scroll-related Motion APIs with signatures and key options. Consult this for quick syntax lookup.
