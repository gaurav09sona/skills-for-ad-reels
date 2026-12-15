---
name: animejs
description: Versatile JavaScript animation engine for DOM, CSS, SVG, and JavaScript objects. Use for Anime.js timelines, staggered sequences, SVG drawing or morphing, keyframes, path motion, and framework-independent animation choreography. Prefer it for SVG-heavy or React-independent projects. Verify the installed Anime.js major version before coding because v3 and v4 use different APIs.
---

# Anime.js

Build coordinated web animations with Anime.js across DOM elements, CSS properties, SVG attributes, and JavaScript objects.

> This skill is adapted from the original open-source Anime.js skill. Credit to the original author and maintainers.

## Before You Implement

1. Inspect `package.json`, the lockfile, and existing imports to determine the installed Anime.js major version.
2. Follow the API style already used by the project.
3. Treat the examples below as Anime.js v3 syntax, including the default `anime` import, `anime.timeline()`, and `anime.stagger()`.
4. If the project uses Anime.js v4, consult its installed types or official documentation and translate the examples instead of mixing v3 and v4 APIs.
5. Confirm that animated code runs only in the browser when using SSR frameworks.

Do not upgrade Anime.js or add another animation library unless the user requests it.

## When to Use

Use Anime.js for:

- Timelines with overlapping or precisely ordered steps
- Staggered animation across lists and grids
- SVG path drawing, morphing, and motion paths
- Keyframe sequences
- CSS, SVG, and JavaScript-object animation
- Framework-independent choreography
- Spring, stepped, and cubic-bezier easing

For one simple hover, focus, or state transition, prefer CSS. For animation tightly coupled to React component state or layout, consider the animation system already used by the project.

## Core API

### Basic Animation

```javascript
import anime from 'animejs'

const animation = anime({
  targets: '.element',
  translateX: 250,
  rotate: '1turn',
  duration: 800,
  easing: 'easeInOutQuad'
})
```

Store the returned animation instance when playback control or cleanup is required.

### Targets

```javascript
// CSS selector
anime({ targets: '.box', opacity: 1 })

// Element or NodeList
anime({ targets: document.querySelector('.box'), opacity: 1 })
anime({ targets: document.querySelectorAll('.box'), opacity: 1 })

// Array of elements
anime({ targets: [element1, element2], opacity: 1 })

// JavaScript object
const state = { progress: 0 }
anime({ targets: state, progress: 100 })
```

Guard nullable selectors when passing individual elements:

```javascript
const element = document.querySelector('.box')

if (element) {
  anime({ targets: element, opacity: [0, 1] })
}
```

### Properties and Values

Use Anime.js transform properties individually:

```javascript
anime({
  targets: '.element',
  translateX: 250,
  translateY: '-2rem',
  rotate: '1turn',
  scale: [0.8, 1],
  opacity: [0, 1],
  backgroundColor: '#ffffff'
})
```

Provide units for dimensional CSS values when the unit is not safely inferred:

```javascript
anime({
  targets: '.element',
  width: ['10rem', '20rem'],
  borderRadius: ['0px', '16px']
})
```

Avoid animating the full `transform` string when individual transform properties will work.

### JavaScript Objects

```javascript
const counter = { value: 0 }

anime({
  targets: counter,
  value: 100,
  round: 1,
  update: () => {
    document.querySelector('.count').textContent = String(counter.value)
  }
})
```

Cache frequently accessed elements outside `update` callbacks.

## Timelines

Use timelines when steps must share defaults, overlap, or run in a defined order:

```javascript
const timeline = anime.timeline({
  duration: 750,
  easing: 'easeOutExpo'
})

timeline
  .add({
    targets: '.box-1',
    translateX: 250
  })
  .add({
    targets: '.box-2',
    translateX: 250
  }, '-=500')
  .add({
    targets: '.box-3',
    translateX: 250
  }, '+=200')
```

Position rules:

- Omit the position to start after the preceding step.
- Use `'-=500'` to overlap the preceding step by 500 ms.
- Use `'+=200'` to wait 200 ms after the preceding step.
- Use a number such as `1000` for an absolute timeline offset.

## Common Patterns

### Sequential Reveal

Set the initial state in CSS when content must not flash before JavaScript loads:

```css
.reveal-item {
  opacity: 0;
  transform: translateY(24px);
}
```

```javascript
anime({
  targets: '.reveal-item',
  translateY: [24, 0],
  opacity: [0, 1],
  delay: anime.stagger(100),
  duration: 600,
  easing: 'easeOutQuad'
})
```

### Grid Stagger

Ensure the declared grid dimensions match the rendered item layout:

```javascript
anime({
  targets: '.grid-item',
  scale: [0, 1],
  delay: anime.stagger(50, {
    grid: [14, 5],
    from: 'center',
    axis: 'x'
  }),
  easing: 'easeOutQuad'
})
```

`from` may be `'first'`, `'center'`, `'last'`, an index, or grid coordinates.

### Keyframes

```javascript
anime({
  targets: '.element',
  keyframes: [
    { translateX: 100 },
    { translateY: 100 },
    { translateX: 0 },
    { translateY: 0 }
  ],
  duration: 4000,
  easing: 'easeInOutQuad',
  loop: true
})
```

Specify per-keyframe durations when unequal timing matters.

## SVG Animation

### Line Drawing

The SVG path must have a visible stroke. A closed shape may also need `fill="none"`.

```javascript
anime({
  targets: '.drawing path',
  strokeDashoffset: [anime.setDashoffset, 0],
  duration: 2000,
  delay: anime.stagger(250),
  easing: 'easeInOutQuad'
})
```

### Path Morphing

Morphing paths should have compatible command types and point counts. Normalize them in an SVG editor when they differ.

```javascript
anime({
  targets: '#morphing-path',
  d: [
    { value: 'M10 80 Q 77.5 10, 145 80' },
    { value: 'M10 80 Q 77.5 150, 145 80' }
  ],
  duration: 2000,
  easing: 'easeInOutQuad',
  direction: 'alternate',
  loop: true
})
```

### Motion Path

```javascript
const path = anime.path('#motion-path')

anime({
  targets: '.moving-element',
  translateX: path('x'),
  translateY: path('y'),
  rotate: path('angle'),
  duration: 2000,
  easing: 'linear',
  loop: true
})
```

The motion path must exist before `anime.path()` runs.

## Scroll-Linked Animation

Prefer `IntersectionObserver` for a one-time reveal. Use manual seeking only when animation progress must track scrolling.

```javascript
const animation = anime({
  targets: '.scroll-element',
  translateY: [100, 0],
  opacity: [0, 1],
  duration: 1000,
  easing: 'linear',
  autoplay: false
})

function update() {
  const scrollRange =
    document.documentElement.scrollHeight - window.innerHeight

  const progress =
    scrollRange > 0
      ? Math.min(1, Math.max(0, window.scrollY / scrollRange))
      : 0

  animation.seek(animation.duration * progress)
}

window.addEventListener('scroll', update, { passive: true })
window.addEventListener('resize', update)
update()
```

Throttle expensive scroll work with `requestAnimationFrame` when necessary. Remove listeners during component cleanup.

## Framework Integration

### React

Scope targets to the component instead of using a document-wide selector:

```javascript
import { useEffect, useRef } from 'react'
import anime from 'animejs'

export function AnimatedList() {
  const rootRef = useRef(null)

  useEffect(() => {
    if (!rootRef.current) return

    const items = rootRef.current.querySelectorAll('[data-animate]')
    const animation = anime({
      targets: items,
      translateY: [24, 0],
      opacity: [0, 1],
      delay: anime.stagger(80),
      duration: 500,
      easing: 'easeOutQuad'
    })

    return () => {
      animation.pause()
      anime.remove(items)
    }
  }, [])

  return (
    <ul ref={rootRef}>
      <li data-animate>First</li>
      <li data-animate>Second</li>
      <li data-animate>Third</li>
    </ul>
  )
}
```

Use `useLayoutEffect` only when the initial visual state must be applied before paint. In SSR environments, import or execute Anime.js on the client if the installed version accesses browser globals during module evaluation.

### Vue

```javascript
export default {
  mounted() {
    this.animation = anime({
      targets: this.$el.querySelectorAll('[data-animate]'),
      translateX: [24, 0],
      opacity: [0, 1],
      delay: anime.stagger(80)
    })
  },

  beforeUnmount() {
    this.animation?.pause()
    anime.remove(this.$el.querySelectorAll('[data-animate]'))
  }
}
```

Use the equivalent teardown hook for the Vue version installed by the project.

## Playback Control

```javascript
const animation = anime({
  targets: '.element',
  translateX: 250,
  autoplay: false
})

animation.play()
animation.pause()
animation.restart()
animation.reverse()
animation.seek(500)
```

Pause animations and call `anime.remove(targets)` when elements unmount or are permanently removed.

## Easing

```javascript
anime({
  targets: '.element',
  translateX: 250,
  easing: 'spring(1, 80, 10, 0)'
})
```

```javascript
anime({
  targets: '.element',
  translateX: 250,
  duration: 1000,
  easing: 'steps(5)'
})
```

```javascript
anime({
  targets: '.element',
  translateX: 250,
  duration: 1000,
  easing: 'cubicBezier(.5, .05, .1, .3)'
})
```

Spring easing may determine its effective duration. Test playback instead of assuming a specified duration will behave like a time-based easing.

## Accessibility

Respect reduced-motion preferences. Do not make essential content depend on an animation finishing.

```javascript
const reduceMotion = window.matchMedia(
  '(prefers-reduced-motion: reduce)'
).matches

if (reduceMotion) {
  document.querySelectorAll('.reveal-item').forEach((element) => {
    element.style.opacity = '1'
    element.style.transform = 'none'
  })
} else {
  anime({
    targets: '.reveal-item',
    translateY: [24, 0],
    opacity: [0, 1],
    delay: anime.stagger(100),
    duration: 600,
    easing: 'easeOutQuad'
  })
}
```

Also:

- Avoid rapid flashing.
- Preserve keyboard focus and pointer usability during motion.
- Do not animate layout so aggressively that text becomes difficult to read.
- Provide a static final state when animation is disabled or JavaScript fails.

## Performance

Prefer `transform` and `opacity`:

```javascript
anime({
  targets: '.element',
  translateX: 250,
  scale: 1.1,
  opacity: 0.5
})
```

Avoid frequently animating layout properties such as `left`, `top`, `width`, and `height`. They can trigger layout and paint work.

Batch similar targets:

```javascript
anime({
  targets: '.multiple-elements',
  translateX: 250
})
```

Use `will-change` sparingly and remove it after long-lived or expensive animations:

```css
.animated-element {
  will-change: transform, opacity;
}
```

Do not leave `will-change` on a large number of elements indefinitely.

## Concrete Usage Example

Animate a dialog entrance, reveal its actions, support reduced motion, and clean up safely:

```javascript
import anime from 'animejs'

export function animateDialog(dialog) {
  if (!dialog) return () => {}

  const panel = dialog.querySelector('[data-dialog-panel]')
  const actions = dialog.querySelectorAll('[data-dialog-action]')

  if (!panel) return () => {}

  const targets = [panel, ...actions]
  const reduceMotion = window.matchMedia(
    '(prefers-reduced-motion: reduce)'
  ).matches

  if (reduceMotion) {
    targets.forEach((element) => {
      element.style.opacity = '1'
      element.style.transform = 'none'
    })

    return () => {}
  }

  const timeline = anime.timeline({
    easing: 'easeOutCubic'
  })

  timeline
    .add({
      targets: panel,
      opacity: [0, 1],
      translateY: [20, 0],
      scale: [0.98, 1],
      duration: 350
    })
    .add({
      targets: actions,
      opacity: [0, 1],
      translateY: [8, 0],
      delay: anime.stagger(60),
      duration: 220
    }, '-=120')

  return () => {
    timeline.pause()
    anime.remove(targets)
  }
}
```

Call the returned function when the dialog is destroyed or before starting a replacement entrance animation.

## Common Pitfalls

### Missing or Inconsistent Units

```javascript
// Ambiguous for dimensional CSS properties
anime({ targets: '.element', width: 200 })

// Explicit
anime({ targets: '.element', width: '200px' })
```

Numeric transform values such as `translateX: 200` are commonly treated as pixels in Anime.js v3, but explicit units improve clarity when mixing units.

### Animating from an Unknown State

Use `[from, to]` values or define the starting state in CSS:

```javascript
anime({
  targets: '.element',
  opacity: [0, 1],
  translateY: ['1rem', '0rem']
})
```

### Global Selectors in Components

Document-wide selectors can animate unrelated instances. Query from a component root or pass element references.

### Duplicate Animations

Repeated event handlers can start competing animations on the same target. Pause or remove the previous animation before starting another:

```javascript
anime.remove(element)
anime({
  targets: element,
  scale: [0.95, 1],
  duration: 250
})
```

### Hidden Elements

Anime.js cannot produce a visible transition from `display: none`. Set a renderable display state first, then animate opacity or transforms. Hide it after an exit animation completes.

### Incompatible SVG Paths

Paths with different structures can twist or jump during morphing. Normalize their commands and point counts before animation.

### Unbounded Loops

Avoid `loop: true` for offscreen or unmounted content. Pause loops when the document is hidden or the component is removed.

### Cleanup Omissions

Pausing stops playback, but `anime.remove(targets)` also detaches targets from active Anime.js instances. Use both where component lifecycles require complete cleanup.

### Version Mixing

Do not combine v3 default-import examples with v4 named APIs. Verify the installed major version first and use one consistent API throughout the implementation.

## Completion Checklist

Before finishing:

- Confirm the installed Anime.js version and import style.
- Scope targets to the intended component or section.
- Define deterministic initial and final states.
- Respect `prefers-reduced-motion`.
- Prefer transforms and opacity for frequent animation.
- Handle missing elements and zero scroll ranges.
- Clean up animations, observers, and event listeners.
- Test rapid re-entry, unmounting, resized layouts, and hidden tabs.
- Verify SVG paths and grid dimensions when those features are used.
- Keep essential content usable without animation.