# Animation Skill - API Quick Reference

## Core Components

### `<motion />`

The core Motion component. Wraps any HTML/SVG element.

```jsx
<motion.div />
<motion.button />
<motion.svg />
```

### `<AnimatePresence>`

Enables exit animations for components being removed.

```jsx
<AnimatePresence mode="wait">
  {show && <motion.div exit={{ opacity: 0 }} />}
</AnimatePresence>
```

**Props:**

- `mode`: "sync" | "wait" | "popLayout"
- `initial`: boolean (default: true)
- `onExitComplete`: () => void

---

## Animation Props

### Declarative Animation

- `initial`: Initial state
- `animate`: Target state
- `exit`: Exit state (requires AnimatePresence)
- `transition`: Animation configuration
- `variants`: Named animation states

### Gesture Props

- `whileHover`: Hover state
- `whileTap`: Press/tap state
- `whileFocus`: Focus state
- `whileDrag`: Dragging state
- `whileInView`: In viewport state

### Gesture Event Handlers

- `onHoverStart`, `onHoverEnd`
- `onTap`, `onTapStart`, `onTapCancel`
- `onDrag`, `onDragStart`, `onDragEnd`
- `onPanStart`, `onPan`, `onPanEnd`

### Animation Lifecycle

- `onUpdate`: (latest) => void
- `onAnimationStart`: (definition) => void
- `onAnimationComplete`: (definition) => void

---

## Hooks

### Motion Values

```jsx
const x = useMotionValue(0);
```

**Methods:** `.get()`, `.set()`, `.getVelocity()`, `.stop()`, `.on()`

### Transforms

```jsx
const opacity = useTransform(x, [0, 100], [1, 0]);
```

**Options:** `{ clamp: true/false, ease, mixer }`

### Spring

```jsx
const smoothX = useSpring(x, { stiffness: 100, damping: 20 });
```

### Scroll

```jsx
const { scrollX, scrollY, scrollXProgress, scrollYProgress } = useScroll({
  target: ref,
  offset: ["start end", "end start"],
  container: containerRef,
  axis: "y",
});
```

### Viewport

```jsx
const isInView = useInView(ref, {
  once: true,
  amount: 0.5,
  margin: "0px",
  root: containerRef,
});
```

### Other Hooks

- `useVelocity(motionValue)`: Track velocity
- `useTime()`: Perpetual time value
- `useMotionTemplate`: Combine motion values into strings
- `useMotionValueEvent(value, event, handler)`: Listen to motion value events
- `useReducedMotion()`: Detect reduced motion preference
- `useAnimationFrame(callback)`: requestAnimationFrame hook
- `useAnimate()`: Manual animation controls
- `useDragControls()`: Manual drag initiation

---

## Transition Configuration

### Tween Options

```jsx
{
  type: "tween", // default
  duration: 0.3,
  ease: "easeInOut",
  times: [0, 0.5, 1],
  delay: 0,
  repeat: Infinity,
  repeatType: "reverse" | "loop" | "mirror",
  repeatDelay: 0
}
```

### Spring Options

```jsx
{
  type: "spring",
  stiffness: 100,
  damping: 10,
  mass: 1,
  bounce: 0.25,
  duration: 0.8,
  velocity: 0,
  restSpeed: 0.001,
  restDelta: 0.001
}
```

### Inertia Options

```jsx
{
  type: "inertia",
  velocity: 100,
  min: 0,
  max: 100,
  power: 0.8,
  timeConstant: 700,
  bounceStiffness: 500,
  bounceDamping: 10,
  restDelta: 1
}
```

### Orchestration Options

```jsx
{
  when: "beforeChildren" | "afterChildren",
  staggerChildren: 0.1,
  delayChildren: 0.2,
  staggerDirection: 1 | -1
}
```

---

## Variants

### Basic Variants

```jsx
const variants = {
  hidden: { opacity: 0 },
  visible: { opacity: 1 }
}

<motion.div variants={variants} initial="hidden" animate="visible" />
```

### With Orchestration

```jsx
const variants = {
  visible: {
    opacity: 1,
    transition: {
      when: "beforeChildren",
      staggerChildren: 0.1,
    },
  },
};
```

### Dynamic Variants

```jsx
const variants = {
  visible: (custom) => ({
    opacity: 1,
    x: custom * 100
  })
}

<motion.div variants={variants} custom={2} />
```

---

## Drag Configuration

```jsx
<motion.div
  drag={true | "x" | "y"}
  dragConstraints={{
    left: -100,
    right: 100,
    top: -100,
    bottom: 100,
  }}
  // Or use ref
  dragConstraints={containerRef}
  dragElastic={0.5} // 0-1 or { left, right, top, bottom }
  dragMomentum={true}
  dragTransition={{
    bounceStiffness: 600,
    bounceDamping: 10,
    power: 0.8,
  }}
  dragPropagation={false}
  dragListener={true}
  onDragStart={(event, info) => {}}
  onDrag={(event, info) => {}}
  onDragEnd={(event, info) => {}}
/>
```

### Drag Info Object

```typescript
{
  point: { x: number, y: number },
  delta: { x: number, y: number },
  offset: { x: number, y: number },
  velocity: { x: number, y: number }
}
```

---

## Layout Animation Props

```jsx
<motion.div
  layout={true | "position" | "size"}
  layoutId="unique-id"
  layoutDependency={dependency}
  layoutScroll={false}
  layoutRoot={false}
  onLayoutAnimationStart={() => {}}
  onLayoutAnimationComplete={() => {}}
/>
```

### LayoutGroup

```jsx
import { LayoutGroup } from "motion/react";

<LayoutGroup id="group-id">
  <motion.div layoutId="shared" />
  <motion.div layoutId="shared" />
</LayoutGroup>;
```

---

## Premium Components

### AnimateNumber

```jsx
import { AnimateNumber } from "motion/react";

<AnimateNumber
  value={count}
  format={(value) => value.toFixed(2)}
  transition={{ duration: 0.5 }}
/>;
```

### Carousel

```jsx
import { Carousel } from "motion/react";

<Carousel.Root loop>
  <Carousel.Viewport>
    <Carousel.Item>Item 1</Carousel.Item>
    <Carousel.Item>Item 2</Carousel.Item>
  </Carousel.Viewport>
  <Carousel.Previous />
  <Carousel.Next />
  <Carousel.Pagination />
</Carousel.Root>;
```

### Cursor

```jsx
import { Cursor } from "motion/react";

<Cursor className="custom-cursor" />;
```

### Ticker

```jsx
import { Ticker } from "motion/react";

<Ticker speed={50} direction="left">
  <div>Scrolling content</div>
</Ticker>;
```

### Typewriter

```jsx
import { Typewriter } from "motion/react";

<Typewriter
  text="Hello, world!"
  speed={50}
  cursor={true}
  onComplete={() => {}}
/>;
```

### Reorder

```jsx
import { Reorder } from "motion/react";

<Reorder.Group values={items} onReorder={setItems} axis="y">
  {items.map((item) => (
    <Reorder.Item key={item} value={item}>
      {item}
    </Reorder.Item>
  ))}
</Reorder.Group>;
```

---

## Configuration Components

### MotionConfig

```jsx
import { MotionConfig } from "motion/react"

<MotionConfig
  transition={{ duration: 0.3 }}
  reducedMotion="user" | "always" | "never"
  nonce="csp-nonce"
>
  <App />
</MotionConfig>
```

### LazyMotion

```jsx
import { LazyMotion, domAnimation } from "motion/react";

<LazyMotion features={domAnimation} strict>
  <App />
</LazyMotion>;
```

**Feature bundles:**

- `domAnimation`: ~30kb (gestures, drag, layout)
- `domMax`: ~60kb (all features)
- Custom: `() => import('./features')`

---

## Viewport Options

```jsx
viewport={{
  once: true,           // Trigger only once
  root: ref,            // Custom scroll container
  margin: "0px 0px -200px 0px", // Offset
  amount: "some" | "all" | 0.5   // Visibility threshold
}}
```

---

## Style Prop with MotionValues

```jsx
const x = useMotionValue(0)
const rotate = useTransform(x, [0, 100], [0, 360])

<motion.div
  style={{
    x,
    rotate,
    backgroundColor: "#ff0000",
    // Independent transforms
    translateX: 100,
    scale: 1.5,
    rotateZ: 45,
    originX: 0.5,
    originY: 0.5
  }}
/>
```

---

## Transform Properties

**Supported transforms (as direct props):**

- `x`, `y`, `z`
- `translateX`, `translateY`, `translateZ`
- `scale`, `scaleX`, `scaleY`
- `rotate`, `rotateX`, `rotateY`, `rotateZ`
- `skew`, `skewX`, `skewY`
- `originX`, `originY`, `originZ` (transform origin)
- `perspective`, `perspectiveOrigin`

**Value types:**

- Numbers (px)
- Strings: "100px", "50%", "10vh", "2rem"
- MotionValues

---

## SVG-Specific Props

```jsx
<motion.path
  // Path attributes
  d="M10,10 L20,20"
  pathLength={1}
  pathOffset={0}
  pathSpacing={0}
  // Positioning
  cx={50}
  cy={50}
  r={20}
  x={10}
  y={10}
  // Transforms
  attrX={10} // Use for SVG positioning
  attrY={10}
  attrScale={1.5}
/>
```

---

## Event Handler Signatures

```typescript
// Gesture events
onTap: (event, info: TapInfo) => void
onHoverStart: (event, info: HoverInfo) => void
onHoverEnd: (event, info: HoverInfo) => void

// Drag events
onDrag: (event, info: PanInfo) => void
onDragStart: (event, info: PanInfo) => void
onDragEnd: (event, info: PanInfo) => void

// Pan events
onPan: (event, info: PanInfo) => void
onPanStart: (event, info: PanInfo) => void
onPanEnd: (event, info: PanInfo) => void

// Animation events
onUpdate: (latest: { [key: string]: string | number }) => void
onAnimationStart: (definition: AnimationDefinition) => void
onAnimationComplete: (definition: AnimationDefinition) => void
onLayoutAnimationStart: () => void
onLayoutAnimationComplete: () => void
```

---

This API reference covers all major features of Motion for React. For detailed documentation, visit https://motion.dev/docs/react
