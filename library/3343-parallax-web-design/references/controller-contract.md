# Parallax Controller Contract

Framework-neutral behavioral contract implemented by both starters:

- `templates/parallax-vanilla/parallax-splash.js` (`createParallaxController`)
- `templates/parallax-react/lib/controller.ts` (`createParallaxController`, wrapped by `useParallaxSequence`)

The two implementations do not share source, but they must exhibit equivalent
behavior and pass the same fixture-based Playwright tests (`e2e/`).

## Interface

```ts
interface ParallaxController {
  mount(container: HTMLElement): Promise<void>
  setProgress(progress: number): void   // 0..1, clamped
  resize(): void
  suspend(): void
  resume(): void
  destroy(): void
}
```

## Rendering modes

The controller selects the safest appropriate mode by progressive enhancement
and stamps it on the container as `data-mode`:

| Mode | When | Behavior |
|---|---|---|
| `canvas-sequence` | Motion allowed, manifest loads, 2D canvas available | Scroll-scrubbed frame sequence |
| `static` | Reduced motion, manifest/sequence failure, or no canvas | Poster + full semantic content, 100svh, no scroll listeners, no sequence downloads |
| (CSS layers) | Chosen at authoring time — see `templates/parallax-css-layers/` | Native scroll-driven CSS, not controller-managed |

## Behavioral rules

### Scheduling
1. Scroll handlers only update target progress — they never draw.
2. At most one `requestAnimationFrame` callback is pending at any time.
3. All canvas drawing happens inside `requestAnimationFrame`.
4. Drawing is skipped when the computed frame index has not changed.
5. Progress is clamped to `[0, 1]`.

### Canvas
6. Backing-store size changes only on layout changes (ResizeObserver,
   orientation, visualViewport) — never during ordinary scrolling.
7. Device-pixel ratio is capped (default 2, configurable via `dprCap`).

### Loading
8. Frames load through a directional sliding window (defaults: 12 ahead,
   4 behind, 4 concurrent fetches) into a bounded LRU cache
   (defaults: 96 MB decoded on mobile, 192 MB on desktop). All values are
   configurable. The full sequence is never preloaded eagerly.
9. Out-of-window fetches are aborted (AbortController). Retries are limited;
   frames that fail past the limit fall back to the nearest decoded frame.
10. Sustained failures downgrade to the profile's `fallbackProfile`; when no
    fallback remains, the controller enters `static` mode.
11. Evicted `ImageBitmap`s are `close()`d. `createImageBitmap` is used when
    supported, with an `HTMLImageElement` fallback.

### Lifecycle
12. Offscreen (IntersectionObserver) and hidden-tab states suspend both
    loading and rendering; resume re-renders the current frame without
    replaying skipped frames.
13. `destroy()` removes every listener/observer, aborts inflight requests,
    and releases all decoded resources.

### Reduced motion
14. `motionPreference`: `auto` (default) | `full` | `reduced`. In reduced
    mode the controller renders the poster, downloads no sequence frames,
    keeps the section at viewport height, registers no scroll listeners, and
    preserves text/CTAs and reading order. Media-query changes are handled
    live in both directions.

### Callbacks
15. `onReady(mode)`, `onError(err)`, `onProgress(decoded, windowSize)`,
    `onProfileSelected(name)`, `onModeChange(mode)` — all optional, no
    analytics or telemetry of any kind.

## Debug surface

Both implementations expose `getDebugState()` returning
`{ mode, profileName, progress, currentFrame, renderedFrame, pendingRaf, loader: {cachedFrames, cachedBytes, budgetBytes, inflight, failedFrames}, canvasSize, offscreen }`.
The vanilla auto-init stores controllers on `globalThis.__parallaxControllers`;
set `globalThis.__PARALLAX_NO_AUTOINIT__ = true` before module load to opt out.
