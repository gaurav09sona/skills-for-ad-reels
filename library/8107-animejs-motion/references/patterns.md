# Anime.js Patterns

Use these TypeScript-first patterns as starting points and adapt them to the project's framework and installed Anime.js version. Prefer `.ts` and `.tsx` in TypeScript projects.

## Imports

```ts
import {
  animate,
  createTimeline,
  stagger,
  createScope,
  createDraggable,
  createSpring,
  onScroll,
  createDrawable,
  createMotionPath,
  morphTo,
} from 'animejs';
```

Import only what is used when the bundler supports modular imports.

## React Scoped Effect

```tsx
'use client';

import { useEffect, useRef } from 'react';
import { animate, createScope, stagger } from 'animejs';

export function MotionPanel(): JSX.Element {
  const rootRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const root = rootRef.current;
    if (!root) return;

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (reduceMotion) return;

    const scope = createScope({ root }).add(() => {
      animate('.motion-item', {
        y: [20, 0],
        opacity: [0, 1],
        delay: stagger(55),
        duration: 650,
        ease: 'outExpo',
      });
    });

    return () => scope.revert();
  }, []);

  return <div ref={rootRef}>{/* local .motion-item children */}</div>;
}
```

## Timeline Choreography

```ts
const tl = createTimeline({
  defaults: {
    duration: 700,
    ease: 'outExpo',
  },
});

tl.add('.headline', { y: [24, 0], opacity: [0, 1] })
  .add('.media', { scale: [0.96, 1], opacity: [0, 1] }, '-=420')
  .add('.action', { y: [10, 0], opacity: [0, 1] }, '-=300');
```

Use overlap positions to make motion feel connected instead of sequential and stiff.

## Staggered Grid

```ts
animate('.tile', {
  scale: stagger([0.92, 1], { grid: [4, 4], from: 'center' }),
  opacity: [0, 1],
  delay: stagger(35, { grid: [4, 4], from: 'center' }),
  duration: 580,
  ease: 'outBack',
});
```

For responsive grids, derive grid dimensions from the rendered layout or use simple list-based staggering.

## Scroll-Synced SVG Draw

```ts
animate(createDrawable('.draw-path'), {
  draw: ['0 0', '0 1', '1 1'],
  ease: 'inOutQuad',
  autoplay: onScroll({
    target: '.draw-section',
    sync: true,
  }),
});
```

Keep scroll-synced effects legible at mobile heights and verify they do not trap or hijack scrolling.

## Draggable Spring

```ts
createDraggable('.drag-chip', {
  releaseEase: createSpring({
    stiffness: 140,
    damping: 10,
  }),
});
```

Use draggable for direct manipulation. Provide obvious affordances and avoid attaching it to controls that need native click, input, or text-selection behavior.

## Cleanup Checklist

- Scope animation targets to a component root.
- Save created animation, timeline, draggable, or scope handles when cleanup is needed.
- Type handles with exported Anime.js types when available or `ReturnType<typeof createTimeline>` / `ReturnType<typeof animate>` when not.
- Revert or cancel on unmount.
- Remove any event listeners, media query listeners, or observers created outside Anime.js.
- Test reduced-motion behavior.
