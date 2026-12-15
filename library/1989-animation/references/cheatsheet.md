# Motion Animation Cheatsheet

## Installation

```bash
npm install motion
```

## Basic Imports

```javascript
import { motion } from "motion/react";
import { AnimatePresence } from "motion/react";
import {
  useScroll,
  useTransform,
  useSpring,
  useMotionValue,
  useInView,
} from "motion/react";
```

---

## Animation Props

| Prop          | Description                           | Example                         |
| ------------- | ------------------------------------- | ------------------------------- |
| `initial`     | Starting state                        | `{ opacity: 0 }`                |
| `animate`     | Target state                          | `{ opacity: 1 }`                |
| `exit`        | Exit state (requires AnimatePresence) | `{ opacity: 0 }`                |
| `transition`  | Animation config                      | `{ duration: 0.5 }`             |
| `whileHover`  | Hover state                           | `{ scale: 1.1 }`                |
| `whileTap`    | Press state                           | `{ scale: 0.95 }`               |
| `whileFocus`  | Focus state                           | `{ borderColor: "#0099ff" }`    |
| `whileDrag`   | Dragging state                        | `{ scale: 1.1 }`                |
| `whileInView` | In viewport state                     | `{ opacity: 1 }`                |
| `variants`    | Named animation states                | `variants={{ visible: {...} }}` |

---

## Transition Types

### Tween (Time-based)

```javascript
transition={{
  duration: 0.5,
  ease: "easeInOut", // or [.17,.67,.83,.67]
  delay: 0.2,
  repeat: Infinity,
  repeatType: "reverse",
  repeatDelay: 1
}}
```

**Easing options:**

- `"linear"`, `"easeIn"`, `"easeOut"`, `"easeInOut"`
- `"circIn"`, `"circOut"`, `"circInOut"`
- `"backIn"`, `"backOut"`, `"backInOut"`
- `"anticipate"`

### Spring (Physics-based)

```javascript
transition={{
  type: "spring",
  stiffness: 100,  // Higher = faster
  damping: 10,     // Higher = less oscillation
  mass: 1,         // Higher = slower
  bounce: 0.25     // 0-1, or use with duration
}}
```

**Spring presets:**

- `{ bounce: 0 }` - No bounce
- `{ bounce: 0.25 }` - Natural (default)
- `{ bounce: 0.6 }` - Very bouncy

**Duration + Bounce:**

```javascript
{ duration: 0.8, bounce: 0.3 }
```

---

## Gestures

### Hover

```javascript
<motion.div whileHover={{ scale: 1.1 }} />
```

### Tap/Click

```javascript
<motion.button whileTap={{ scale: 0.95 }} onTap={() => console.log("Tapped")} />
```

### Drag

```javascript
<motion.div
  drag // or drag="x" / drag="y"
  dragConstraints={{ left: -100, right: 100, top: -100, bottom: 100 }}
  dragElastic={0.5} // 0-1, elasticity
  dragMomentum={true}
  onDragStart={(e, info) => {}}
  onDrag={(e, info) => {}}
  onDragEnd={(e, info) => {}}
/>
```

---

## Scroll Animations

### Scroll-Triggered (whileInView)

```javascript
<motion.div
  initial={{ opacity: 0 }}
  whileInView={{ opacity: 1 }}
  viewport={{
    once: true, // Trigger only once
    amount: 0.5, // "some", "all", or 0-1
    margin: "0px 0px -200px 0px",
    root: containerRef, // Custom scroll container
  }}
/>
```

### Scroll-Linked (useScroll)

```javascript
const { scrollY, scrollYProgress } = useScroll({
  target: ref, // Element to track
  offset: ["start end", "end start"], // When to start/end
});

// Use directly
<motion.div style={{ scaleX: scrollYProgress }} />;

// Or transform
const opacity = useTransform(scrollYProgress, [0, 1], [1, 0]);
```

---

## Layout Animations

### Basic

```javascript
<motion.div layout />
```

### Shared Element

```javascript
<motion.div layoutId="unique-id" />
```

### Layout Props

- `layout` - Animate size and position
- `layout="position"` - Position only
- `layout="size"` - Size only
- `layoutId` - Shared between components
- `layoutDependency` - Force recalc
- `layoutScroll` - Within scrollable container

---

## Exit Animations

```javascript
<AnimatePresence mode="wait">
  {isVisible && (
    <motion.div
      key="unique-key"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
    />
  )}
</AnimatePresence>
```

**AnimatePresence modes:**

- `"sync"` - All animate simultaneously (default)
- `"wait"` - Wait for exit before enter
- `"popLayout"` - Exiting elements don't affect layout

---

## Variants

```javascript
const variants = {
  hidden: {
    opacity: 0,
    y: 20,
  },
  visible: {
    opacity: 1,
    y: 0,
    transition: {
      when: "beforeChildren",
      staggerChildren: 0.1,
      delayChildren: 0.2,
    },
  },
};

<motion.ul variants={variants} initial="hidden" animate="visible">
  <motion.li variants={variants} />
</motion.ul>;
```

**Orchestration:**

- `when` - "beforeChildren", "afterChildren"
- `staggerChildren` - Delay between children
- `delayChildren` - Initial delay
- `staggerDirection` - 1 or -1

**Dynamic Variants:**

```javascript
const variants = {
  visible: (i) => ({
    opacity: 1,
    transition: { delay: i * 0.1 },
  }),
};

<motion.div custom={index} variants={variants} />;
```

---

## Hooks

### useMotionValue

```javascript
const x = useMotionValue(0);
x.set(100); // Update
x.get(); // Get value
x.getVelocity(); // Get velocity
```

### useTransform

```javascript
// Map ranges
const opacity = useTransform(x, [0, 100], [1, 0]);

// Custom function
const color = useTransform(x, (latest) =>
  latest > 50 ? "#ff0000" : "#0000ff",
);
```

### useSpring

```javascript
const x = useMotionValue(0);
const smoothX = useSpring(x, { stiffness: 100, damping: 20 });
```

### useScroll

```javascript
const { scrollX, scrollY, scrollXProgress, scrollYProgress } = useScroll();
```

### useInView

```javascript
const ref = useRef(null);
const isInView = useInView(ref, {
  once: true,
  amount: 0.5,
});
```

### useVelocity

```javascript
const x = useMotionValue(0);
const velocity = useVelocity(x);
```

### useReducedMotion

```javascript
const shouldReduceMotion = useReducedMotion();
```

---

## SVG Animations

### Path Drawing

```javascript
<motion.path
  initial={{ pathLength: 0 }}
  animate={{ pathLength: 1 }}
  transition={{ duration: 2 }}
/>
```

### Morphing

```javascript
<motion.path animate={{ d: "M10,10 L20,20 ..." }} />
```

### Attributes

```javascript
<motion.circle animate={{ cx: 50, cy: 50, r: 20 }} />
```

---

## Performance

### Do ✅

- Use `x`, `y`, `scale`, `rotate`, `opacity`
- Use transforms for layout changes
- Use `layout` prop for size/position
- Use MotionValues to avoid re-renders

### Don't ❌

- Animate `width`, `height`, `top`, `left`
- Animate inside heavy render loops
- Ignore reduced motion preferences

### Bundle Optimization

```javascript
import { LazyMotion, domAnimation } from "motion/react";

<LazyMotion features={domAnimation} strict>
  <App />
</LazyMotion>;
```

---

## Common Patterns

### Page Transition

```javascript
<AnimatePresence mode="wait">
  <motion.div
    key={pathname}
    initial={{ opacity: 0, x: -20 }}
    animate={{ opacity: 1, x: 0 }}
    exit={{ opacity: 0, x: 20 }}
  />
</AnimatePresence>
```

### Modal

```javascript
<AnimatePresence>
  {isOpen && (
    <>
      <motion.div /* backdrop */ />
      <motion.div /* content */ />
    </>
  )}
</AnimatePresence>
```

### Stagger List

```javascript
variants={{
  visible: {
    transition: { staggerChildren: 0.1 }
  }
}}
```

### Progress Bar

```javascript
const { scrollYProgress } = useScroll();
<motion.div style={{ scaleX: scrollYProgress }} />;
```

### Parallax

```javascript
const y = useTransform(scrollYProgress, [0, 1], [0, -500]);
<motion.div style={{ y }} />;
```

---

## Accessibility

```javascript
// Respect user preference
<MotionConfig reducedMotion="user">
  <App />
</MotionConfig>;

// Or per component
const shouldReduce = useReducedMotion();
```

---

## Quick Reference

**Basic animation:**

```javascript
<motion.div animate={{ x: 100 }} />
```

**With transition:**

```javascript
<motion.div animate={{ x: 100 }} transition={{ type: "spring" }} />
```

**Gesture:**

```javascript
<motion.button whileHover={{ scale: 1.1 }} />
```

**Scroll trigger:**

```javascript
<motion.div whileInView={{ opacity: 1 }} />
```

**Exit animation:**

```javascript
<AnimatePresence>
  {show && <motion.div exit={{ opacity: 0 }} />}
</AnimatePresence>
```

**Layout animation:**

```javascript
<motion.div layout />
```
