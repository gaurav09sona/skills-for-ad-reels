# Screenshot and export QA

Inspect the start, midpoint, and end-minus-one-frame of every scene.

## Blocking visual checks

- Nothing is clipped by the 2048 × 1536 canvas.
- No text overlaps another text or important shape.
- No keyword behaves like a subtitle or sentence.
- Text remains legible at normal video scale.
- The focal object is obvious within one second.
- The scene expresses the storyboard meaning without relying on narration text.
- Colors follow the selected theme tokens and pass the contrast gates in `themes.md`.
- The scene visibly follows its declared `visualCategory`.
- The outgoing scene is fully hidden before unrelated incoming objects appear.
- No object from a future scene is visible early.
- No unintended blank frame exists at scene boundaries.
- Scene transitions do not flash the background or show unstyled content.

## Motion checks

- Every scene starts and ends at its exact SRT boundary.
- `seek(ms)` returns the same frame every time.
- Motion supports meaning rather than decorating the screen.
- Entrances finish early enough for the scene to be understood.
- Repeated patterns use consistent directions, colors, and object identity.
- The final frame is stable and contains no half-completed movement.
- Interactive and game-like scenes reproduce the same input, score, and result at the same timestamp.
- 3D scenes preserve depth order; map and data scenes preserve truthful direction, position, and scale.
- Lieflat scenes preserve the selected template's data contract, Mono hierarchy, unit meaning, and deterministic order.

## Technical checks

- `animation.html` works without the website that inspired it.
- The runtime exposes `window.__SVG_BROLL__`.
- `durationMs` equals the final cue end.
- The canvas is 2048 × 1536.
- The export is 30 fps, H.264, `yuv420p`, and contains no audio stream.
- The HTML contains no `<audio>`, subtitle track, or GIF exporter.
- The root HTML `data-theme` matches `storyboard.output.theme`.
- Every top-level scene group includes matching `data-scene-id` and `data-category`.
- A scene with `templateRef` includes the same value in `data-template-ref`.

## QA report

Write `qa/qa-report.md` with:

```markdown
# QA result

- Storyboard validation: passed
- Animation contract: passed
- Scenes inspected: 10/10
- Blocking issues found: 2
- Blocking issues fixed: 2
- Remaining non-blocking notes: none
- Final result: passed
```

Do not write `passed` until the screenshots have actually been inspected.
