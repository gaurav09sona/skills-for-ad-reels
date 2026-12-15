# Plan Improvements (Audit Update - 2026-03-04)

## Audit Summary

Current implementation appears to have advanced far beyond board status:
- `index.html` already contains full hero, sales sections, glass panels, stats, welding markup, and CTA.
- `css/style.css` already contains design tokens, layout, glassmorphism, welding/CTA styles, and responsive rules.
- `js/app.js` already contains preloader, Lenis, frame binding, section animation system, marquee, counters, welding, and CTA scroll logic.
- `frames/` has 300 extracted WebP frames.

The board should no longer treat most B/C/D work as untouched.

## Critical Remaining Work (Blockers)

1. Fix welding section visibility gating.
- Why: `.scroll-section` starts hidden (`opacity: 0; pointer-events: none`), and JS exits early for `data-animation="none"` without adding/removing `.visible`.
- Impact: welding text and CTA can remain non-interactive or invisible.
- Board action: keep/reopen `D.6` and `D.7` until section visibility is explicitly controlled for `74-100%` scroll.

2. Fix canvas resize transform accumulation.
- Why: `resizeCanvas()` calls `ctx.scale(dpr, dpr)` on every resize without resetting transform.
- Impact: repeated resizes can distort rendering and frame positioning.
- Board action: reopen `D.2` for a transform reset (`setTransform`) before scaling.

3. Refine preloader to be non-blocking after fast first paint.
- Why: init currently waits for all frames before hiding loader and enabling experience.
- Impact: avoidable startup delay on slower devices/networks.
- Board action: keep `A.4` open until first usable render happens after phase-1 and remaining frames continue in background.

## High-Value Improvements Still Needed

4. Add frame manifest + poster + mobile frame variant.
- Why: hardcoded frame count/path is fragile; full-res 300-frame load is heavy on mobile.
- Change: generate `frames/manifest.json`, `poster.webp`, and `frames-mobile/`; select source by viewport/device capability.
- Board action: add `A.5 Generate manifest + poster + mobile frame set` (depends on `A.2`).

5. Add reduced-motion and no-JS resilience.
- Why: current experience is animation-dependent and motion-heavy.
- Change: `prefers-reduced-motion` path with static poster + always-visible copy/CTA, plus `<noscript>` fallback content.
- Board action: add `D.11 Reduced-motion + fallback logic` (depends on `D.2`).

6. Add glass fallback and contrast guardrails.
- Why: `backdrop-filter` is not universal and moving video can hurt readability.
- Change: fallback panel style when blur unsupported and enforce body-text contrast targets.
- Board action: add `C.8 backdrop-filter fallback + contrast guardrails` (depends on `C.3`).

7. Complete launch metadata and durable contact path.
- Why: title/description exist, but canonical/Open Graph/Twitter are missing.
- Change: add canonical + social tags and a non-animated fallback contact link in header/footer.
- Board action: add `B.8 Metadata + fallback contact path` (depends on `B.1`).

8. Add analytics for scroll-to-conversion funnel.
- Why: need proof users reach welding/CTA and click.
- Change: track 25/50/75% depth, welding start, CTA reveal, CTA click.
- Board action: add `D.12 Funnel analytics events` (depends on `D.7`).

## Suggested Board Reconciliation (Based on File Audit)

Mark as likely done:
- `A.1`, `A.2`, `A.3`
- `B.1` through `B.7`
- `C.1` through `C.7`
- `D.1`, `D.3`, `D.4`, `D.5`, `D.8`, `D.9`, `D.10`

Keep open or reopen:
- `A.4` (needs non-blocking completion criteria)
- `D.2` (resize transform bug)
- `D.6` and `D.7` (welding/CTA visibility gating)
- `E.1` through `E.5` (no observed progress yet)
