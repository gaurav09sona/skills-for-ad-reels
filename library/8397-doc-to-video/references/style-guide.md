# 2D Flat-Vector Cartoon SVG Style Guide

To achieve the charming, approachable flat-vector style of modern Vietnamese 2D explainer channels (like `@old.man.klub`):

## 1. Canvas & Stroke Discipline
- Always use `viewBox="0 0 420 420"` with `width="100%" height="100%"`.
- Use a consistent warm dark ink outline: `const INK = "#2C1E14"`.
- Primary silhouettes: `stroke={INK}`, `strokeWidth={6.5}` to `7.5`, `strokeLinecap="round"`, `strokeLinejoin="round"`.
- Inner detail lines (fur lines, steam curls, clothing folds, shine marks): `strokeWidth={3.5}` to `5`.
- Ground your subject with a soft oval ground shadow near the bottom:
  `<ellipse cx="210" cy="368" rx="115" ry="20" fill="rgba(0,0,0,0.16)" />`

## 2. Color & Shape Language
- Use **flat, warm fills** with at most 1 simple lighter highlight shape and 1 darker shadow band (avoid messy photorealistic SVG gradients).
- Give characters simple, expressive cartoon eyes (`<circle>` with tiny white highlight dot) and friendly curved mouths.
- Support `accentColor` and `variant` props from `IllustrationRenderProps` when an illustration is reused in `showcase-swatches` so the subject changes colors/states dynamically across the scene!

## 3. Alive Motion (Subtle & Smooth)
- Import `floatY`, `gentleTilt` from `../../src/lib/motion`.
- Add 1–2 gentle deterministic animations driven by `frame / fps`:
  - Floating bob (`floatY(frame, fps, 8, 2.5)`).
  - Steam/bubbles drifting upward using `(frame / fps)` modulo loop.
  - Gentle eye blink every ~3 seconds (`const blink = (frame % 90) > 84`).
  - Rotating sun rays or swaying leaves (`Math.sin(t * 2.2) * 5`).
- Never use `Math.random()` or CSS `@keyframes` inside Remotion SVGs — all animation must be a pure function of `frame` and `fps`!

## 4. Safe Zones & Readability
- Keep `narration` per scene concise so each subtitle cue stays within 1–2 lines (45–85 characters).
- On `9:16` videos, `InfoPill` and `SubtitleBox` sit cleanly in the upper sky third, while your illustration occupies the center-lower focal point above TikTok's bottom overlay. Avoid putting tiny critical text inside the SVG itself — use `InfoPill`, `StatCard`, or `StampBadge` instead!
