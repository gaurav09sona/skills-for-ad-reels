# Framework integration

The same rule underlies every framework: create tweens/ScrollTriggers
after the DOM exists, scope selectors to the component root, and revert
everything on unmount so nothing runs on a detached node.

## React — prefer `useGSAP()`

```bash
npm install gsap @gsap/react
```

```javascript
import { useGSAP } from "@gsap/react";
import { useRef } from "react";

gsap.registerPlugin(useGSAP); // once, before first use

function Panel() {
  const containerRef = useRef(null);

  useGSAP(() => {
    gsap.to(".box", { x: 100 });
    gsap.from(".item", { opacity: 0, stagger: 0.1 });
  }, { scope: containerRef });

  return <div ref={containerRef}>{/* ... */}</div>;
}
```

- Pass **`scope`** so selectors like `.box` only match inside that root.
- Cleanup (reverting tweens and ScrollTriggers) is automatic on
  unmount — this is the main reason to prefer `useGSAP` over a bare
  `useEffect`.
- Use **`dependencies`** (2nd-arg config) when the animation should
  re-run on prop/state change, and `revertOnUpdate: true` if it should
  fully revert and rebuild each time.
- Wrap event-handler-created animations in **`contextSafe`** (returned
  from the hook) — animations created outside the hook's own execution
  (e.g. inside a click handler added during setup) aren't tracked by the
  context and won't be reverted automatically otherwise.
- Never call `gsap`/`ScrollTrigger` during SSR — keep all usage inside
  `useGSAP`/`useEffect`.

### Without `@gsap/react`

```javascript
useEffect(() => {
  const ctx = gsap.context(() => {
    gsap.to(".box", { x: 100 });
  }, containerRef);
  return () => ctx.revert(); // always
}, []);
```

## Vue 3

```javascript
import { onMounted, onUnmounted, ref } from "vue";

const container = ref(null);
let ctx;

onMounted(() => {
  ctx = gsap.context(() => {
    gsap.to(".box", { x: 100 });
  }, container.value);
});

onUnmounted(() => ctx?.revert());
```

Same shape in `<script setup>`. For Nuxt, register a reusable
composable that registers plugins once and lazy-loads rarely-used ones
(`SplitText`, `MorphSVG`, …) to keep bundle size down.

## Svelte

```javascript
import { onMount } from "svelte";

onMount(() => {
  const ctx = gsap.context(() => {
    gsap.to(".box", { x: 100 });
  }, container);
  return () => ctx.revert();
});
```

`onMount`'s returned function is the cleanup — same "create on mount,
revert on destroy" contract as Vue/React.

## Scoping selectors everywhere

Never run a bare `gsap.to(".box", ...)` inside a component without a
scope — it can match elements outside that component instance. Pass the
container as the second argument to `gsap.context()`, as `scope` to
`useGSAP()`, or use `gsap.utils.selector(scope)` to build a
scoped-query function manually.

## Do not

- Create tweens/ScrollTriggers before the component's DOM exists (e.g.
  in a synchronous top-level script, or React render body).
- Skip cleanup — a missing `ctx.revert()` (or `useGSAP`'s automatic
  equivalent) leaks tweens and updates on nodes that no longer exist.
- Run any GSAP or ScrollTrigger code during server-side rendering.
- Register plugins inside a component body that re-runs every render;
  register once at module/app level.
