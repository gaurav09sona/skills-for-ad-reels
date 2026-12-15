# QC Checklist

## Technical

- Output exists.
- Duration matches plan.
- Resolution and fps match global style spec.
- Audio exists when expected.
- All referenced media exists.
- No unexpected black background.

## Visual

- Text is readable.
- Text has enough internal padding; labels and values do not collide with accent bars, icons, rails, pointers, or card edges.
- Presenter face and hands are not blocked.
- Captions do not cover focal content.
- Captions are sparse emphasis, not a transcript layer.
- Widgets have a reason and do not duplicate captions.
- The chosen layout fits the amount and shape of content. Side-by-side is rejected when top-down or sequential build would avoid crowding.
- Pointer lines, dots, rails, and other indicator details look like one polished component. No line endpoint should float, clip, or sit on top of unrelated content.
- Hyperframes overlays do not produce black backgrounds from missing alpha.
- No faded outgoing panel remains behind incoming result text unless the overlap is intentional and readable.
- Content frame feels intentional, not pasted.
- Transitions preserve continuity or clearly mark a new idea.
- Transitions do not flash to an unrelated opaque frame when a transparent handoff can preserve continuity.
- Custom transitions are checked at before/during/after frames. If the custom transition is worse than a cut or match move, remove it.
- Pointer, rail, dot, and accent systems must pass as a single component. If their geometry is not jointly tested, replace them with border, dim, focus zoom, or object scale.
- Generated clips do not break palette, typography, or pacing.

## Motion

- Builds happen in understandable order.
- No distracting effects.
- No long dead frames unless intentionally still.
- Presenter movement has a clear reason.
- Transition timing matches speech rhythm.

## Final Report

Use:

```text
Commands:
Findings:
Failures:
Residual risk:
```
