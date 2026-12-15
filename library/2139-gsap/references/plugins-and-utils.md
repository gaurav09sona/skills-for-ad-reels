# Plugins and utils

Every GSAP plugin is free, including for commercial use — install
everything from the public `gsap` package (`npm install gsap`) and
import from `gsap/<PluginName>`. No auth token or private registry is
required for any plugin, including the formerly Club-only ones
(SplitText, MorphSVG, …).

Register each plugin once before use: `gsap.registerPlugin(Flip, Draggable, SplitText)`.

## DOM / layout

### Flip

Animate between two layout states (list reorder, expand/collapse) by
capturing state, changing the DOM, then animating from the old state to
the new one:

```javascript
gsap.registerPlugin(Flip);
const state = Flip.getState(".item");
// ...change DOM: reorder, add/remove, toggle classes...
Flip.from(state, { duration: 0.5, ease: "power2.inOut" });
```

### Draggable (+ InertiaPlugin)

```javascript
gsap.registerPlugin(Draggable, InertiaPlugin);
Draggable.create(".card", { type: "x,y", bounds: "#container", inertia: true });
```

`bounds` constrains drag to an element/selector/rect; `inertia: true`
adds throw/momentum via InertiaPlugin.

### Observer

Normalizes pointer/scroll/wheel input across devices for swipe or
gesture logic that isn't tied to scroll position the way ScrollTrigger
is:

```javascript
gsap.registerPlugin(Observer);
Observer.create({ target: "#area", onUp: () => {}, onDown: () => {}, tolerance: 10 });
```

## Scroll helpers

### ScrollToPlugin

Animate scroll position without a full ScrollTrigger:

```javascript
gsap.registerPlugin(ScrollToPlugin);
gsap.to(window, { duration: 1, scrollTo: { y: "#section", offsetY: 50 } });
```

### ScrollSmoother

A smooth-scroll wrapper requiring ScrollTrigger and a specific DOM
structure (`#smooth-wrapper` > `#smooth-content`). Reach for it when the
brief calls for momentum-style scroll, not native.

## Text

### SplitText

Splits text into chars/words/lines for per-unit animation:

```javascript
gsap.registerPlugin(SplitText);
const split = SplitText.create(".heading", { type: "words, chars" });
gsap.from(split.chars, { opacity: 0, y: 20, stagger: 0.03 });
```

Only split what you animate (skip `chars` if only animating `words`).
Use `autoSplit: true` with an `onSplit(self)` callback so re-splits
(font load, resize) re-run the animation on the newly split elements.

### ScrambleTextPlugin

```javascript
gsap.registerPlugin(ScrambleTextPlugin);
gsap.to(".text", { duration: 1, scrambleText: { text: "New message", chars: "01" } });
```

## SVG

### DrawSVGPlugin

Reveals/hides a stroke by animating the visible segment:

```javascript
gsap.registerPlugin(DrawSVGPlugin);
gsap.from("#path", { duration: 1, drawSVG: 0 }); // 0 → full stroke
```

Requires a visible `stroke`/`stroke-width` on the element.

### MorphSVGPlugin

Morphs one shape's `d` into another; start/end don't need matching
point counts:

```javascript
gsap.registerPlugin(MorphSVGPlugin);
gsap.to("#a", { duration: 1, morphSVG: "#b", ease: "power2.inOut" });
```

Use `shapeIndex` (or `shapeIndex: "log"` once, then paste the value) if
the morph looks twisted or inverted.

### MotionPathPlugin

Animate an element along an SVG path:

```javascript
gsap.registerPlugin(MotionPathPlugin);
gsap.to(".dot", { duration: 2, motionPath: { path: "#path", align: "#path", autoRotate: true } });
```

## Easing plugins

`CustomEase` (arbitrary cubic-bezier or SVG-path curves), `EasePack`
(extra named eases), `CustomWiggle`, `CustomBounce`. Use these when the
built-in named eases in `core.md` aren't enough — most UI motion doesn't
need them.

## Dev tools

`GSDevTools` — scrub/toggle/debug timelines during development. Never
ship it to production.

## `gsap.utils` — pure helper functions

No registration needed; all live on `gsap.utils`. Most accept the value
to transform as the **last** argument — omit it to get a reusable
function (exception: `random()`, which needs `true` as the last arg for
the function form).

| Helper | Purpose |
|---|---|
| `clamp(min, max, value?)` | Constrain to a range. |
| `mapRange(inMin, inMax, outMin, outMax, value?)` | Map one range to another (e.g. scroll progress → degrees). |
| `normalize(min, max, value?)` | Map a range to 0–1. |
| `interpolate(start, end, progress?)` | Lerp numbers, colors, or matching-key objects. |
| `random(min, max, snap?, returnFn?)` / `random(array, returnFn?)` | Random value or array pick; pass `true` last for a reusable function. |
| `snap(snapTo, value?)` | Snap to the nearest increment or nearest value in an array. |
| `shuffle(array)` | New array, randomized order. |
| `distribute(config)` | Returns a per-index value function for advanced staggers (`base`, `amount`/`each`, `from`, `grid`). |
| `getUnit(value)` / `unitize(value, unit)` | Read/append a CSS unit. |
| `splitColor(color, hsl?)` | Color string → `[r,g,b]`/`[h,s,l]` (+alpha). |
| `selector(scope)` | Scoped selector function — see `frameworks.md`. |
| `toArray(value, scope?)` | Normalize selector/NodeList/element to a real array. |
| `pipe(...fns)` | Compose transform functions. |
| `wrap(min, max, value?)` / `wrapYoyo(min, max, value?)` | Wrap a value into a cyclic range, with or without bounce. |

```javascript
let mapFn = gsap.utils.mapRange(0, 1, 0, 360);
mapFn(0.5); // 180 — reuse in a scroll or drag handler
```

## Do not

- Use a plugin before calling `gsap.registerPlugin()` for it.
- Ship `GSDevTools` or other dev-only plugins to production.
- Assume `mapRange`/`normalize` understand units — use `getUnit`/
  `unitize` when units matter.
