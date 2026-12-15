---
name: visual-pedagogy
description: Decide whether prose, static figure, sequence, animation, parameterized experiment, or simulation best teaches a technical concept.
---

# Visual Pedagogy

## Decision Rules
- **Use Static Prose:** Definitions, linear arguments, trade-off tables.
- **Use Static `<Figure>` / SVG:** Spatial architecture, anatomy of a packet/frame, static comparisons.
- **Use `<Stepper>` / `<CodeWalkthrough>`:** Multi-step state transitions or code walkthroughs where order matters (e.g., B-tree split, WAL recovery).
- **Use `<Timeline>`:** Concurrent actors racing over time (e.g., distributed lock lease expiry + GC pause).
- **Use `<Demo>` + Simulation:** Parameterized behavior where manipulating variables reveals non-obvious invariants or failure thresholds.

## Anti-Patterns
- Never add animation or sliders merely for decoration.
- Never force a simple 2-state comparison into a heavy simulation dashboard.
