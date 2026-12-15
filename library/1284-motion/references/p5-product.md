# P5.js in Product Contexts — /motion

Read this before embedding any P5.js sketch into a product experience.

---

## Table of Contents
1. Product P5 vs. Generative Art P5
2. Instance mode — mandatory
3. Responsive canvas patterns
4. Performance management
5. Integration with UI frameworks
6. Common product patterns
7. Accessibility

---

## 1. Product P5 vs. Generative Art P5

Generative art P5 (covered by the algorithmic-art skill) is about exploration, surprise, and aesthetic expression. The sketch IS the experience.

Product P5 is different. The sketch serves the product. It enhances a moment, visualizes data, or adds interactive richness — but it is not the main event. The page works without it. The sketch must:

- Load fast (lazy-load the P5 library)
- Play well with surrounding DOM (no layout shifts, no event conflicts)
- Respect the product's design system (colors, typography rhythm, spacing)
- Degrade gracefully (static fallback if canvas fails)
- Not drain battery on mobile

---

## 2. Instance Mode — Mandatory

Never use P5's global mode in a product context. It pollutes the global namespace and conflicts with other scripts.

```javascript
// WRONG — global mode
function setup() { createCanvas(400, 400); }
function draw() { background(220); }

// RIGHT — instance mode
const sketch = (p) => {
  p.setup = () => {
    const canvas = p.createCanvas(400, 400);
    canvas.parent('sketch-container');
  };
  
  p.draw = () => {
    p.background(220);
  };
};

// Mount when ready, store reference for cleanup
const myP5 = new p5(sketch);

// Cleanup when done
myP5.remove();
```

---

## 3. Responsive Canvas

Product canvases must fit their containers, not dictate page layout.

```javascript
const sketch = (p) => {
  let container;
  
  p.setup = () => {
    container = document.getElementById('sketch-container');
    const { width, height } = container.getBoundingClientRect();
    const canvas = p.createCanvas(width, height);
    canvas.parent(container);
  };
  
  p.windowResized = () => {
    const { width, height } = container.getBoundingClientRect();
    p.resizeCanvas(width, height);
  };
};
```

For more precise control, use ResizeObserver instead of `windowResized`:

```javascript
const ro = new ResizeObserver(([entry]) => {
  const { width, height } = entry.contentRect;
  p5Instance.resizeCanvas(width, height);
});
ro.observe(container);
```

---

## 4. Performance Management

### Stop when invisible

```javascript
const observer = new IntersectionObserver(([entry]) => {
  if (entry.isIntersecting) {
    p5Instance.loop();
  } else {
    p5Instance.noLoop();
  }
}, { threshold: 0.1 });

observer.observe(container);
```

### Throttle when ambient

If the sketch is atmospheric (background animation, not interactive), you don't need 60fps:

```javascript
p.setup = () => {
  p.frameRate(30); // 30fps is enough for ambient motion
};
```

### Pause when idle

If the sketch responds to interaction but otherwise doesn't need to animate:

```javascript
let lastInteraction = 0;
const IDLE_TIMEOUT = 2000; // ms

p.mouseMoved = () => {
  lastInteraction = p.millis();
  if (!p.isLooping()) p.loop();
};

p.draw = () => {
  if (p.millis() - lastInteraction > IDLE_TIMEOUT) {
    p.noLoop();
    return;
  }
  // ... draw
};
```

---

## 5. Integration with UI Frameworks

### React

```jsx
import { useEffect, useRef } from 'react';

function SketchComponent({ color, intensity }) {
  const containerRef = useRef(null);
  const p5Ref = useRef(null);

  useEffect(() => {
    const sketch = (p) => {
      p.setup = () => {
        p.createCanvas(300, 300).parent(containerRef.current);
      };
      p.draw = () => {
        // Access props via closure — they're always current
        p.background(color);
      };
    };

    p5Ref.current = new p5(sketch);
    
    return () => {
      p5Ref.current?.remove();
    };
  }, []); // Mount once, props accessed via closure

  return <div ref={containerRef} />;
}
```

### Passing data to the sketch

Don't reinitialize the sketch when data changes. Use a shared reference:

```javascript
const dataRef = useRef(initialData);

useEffect(() => {
  dataRef.current = newData;
  // Sketch reads dataRef.current each frame — no restart needed
}, [newData]);
```

---

## 6. Common Product Patterns

### Cursor-reactive background
A canvas behind content that responds subtly to mouse position. Uses noise fields with cursor as an attractor.

**Purpose test**: Creates atmosphere and rewards attention. Justified when the brand identity calls for interactive richness.

### Data-driven particles
Particles whose count, speed, or color map to real data values. More expressive than a bar chart, more dynamic than a static infographic.

**Purpose test**: Communicates data in a way that static visualization cannot — showing change over time, distribution, or flow.

### Physics-based interaction
Draggable, throwable, or collidable elements that respond with realistic momentum and friction.

**Purpose test**: Makes interaction feel physical and playful. Justified in experiences where delight is a core value (onboarding, gamified interfaces, creative tools).

### Generative illustration
Unique visuals generated per user, session, or data input. Each person sees something slightly different.

**Purpose test**: Creates personalization and uniqueness. Justified when the experience benefits from feeling bespoke.

---

## 7. Accessibility

- **`prefers-reduced-motion`**: When active, either show a static frame (`noLoop()` after first draw) or hide the canvas entirely and show a static alternative.
- **No information in the sketch alone**: If the sketch visualizes data, provide the same data in an accessible format (table, text) elsewhere on the page.
- **No auto-playing sound**: P5's sound library should never auto-play. Require user interaction first.
- **Contrast**: If the sketch contains text or meaningful marks, ensure sufficient contrast against the background.

```javascript
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

p.setup = () => {
  p.createCanvas(400, 400).parent(container);
  if (reducedMotion) {
    // Draw one frame and stop
    p.noLoop();
  }
};
```
