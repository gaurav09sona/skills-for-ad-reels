# AE / ffmpeg → Remotion mapping

How each technique in the style contract translates to this stack. The left column
is what the source videos (and the current ffmpeg card pipeline) do; the right is
the Remotion implementation in this skill.

## Direct mappings

| Contract technique (AE terms) | Remotion implementation | Where |
|---|---|---|
| Posterize Time → 12fps (§1) | quantize: `q12(frame, fps)` → use quantized frame for jitter/boil transforms | `motion.ts` |
| Texture strength via Curves, not opacity (§2) | luminance-mapped noise (multiply composite in canvas; SVG `feComponentTransfer` for curves) | `Surface.tsx`, `PaperizedImage.tsx` |
| Displacement-map type to texture (§2) | SVG `feTurbulence` + `feDisplacementMap` on text — native browser filters | (opt-in, see Voice notes) |
| Halftone / moiré at Overlay (§2) | canvas rotated dot screen; two screens at slightly different angles for moiré | `PaperizedImage.tsx` |
| Gate weave + exposure flicker (§3) | seeded ±1px position + tiny brightness wiggle, quantized to 12fps | `Finish.tsx` |
| Radial chromatic aberration (§3) | scale R/B channel copies from center (canvas pass on baked assets; full-frame CA is a post pass — see below) | `paperize.mjs` |
| Grain, one layer over everything (§3, §6b) | single seeded-noise overlay at the top of `VoxFrame`, never per-layer | `Finish.tsx` |
| Edge boil: Trim Paths + Roughen Edges + Turbulent Displace, seed=time*4 (§4) | SVG path draw-on via `pathLength`/`dashoffset`; wobble offsets re-seeded per quantized frame | `MarkerCircle.tsx` |
| Hard ease-out 12–20f elements (§5) | `voxEaseOut` = `Easing.bezier(0.16, 1, 0.3, 1)` + `interpolate` with clamp | `motion.ts` |
| Curve cut at velocity peak (§5b) | both scenes parented to one eased curve; cut frame computed at exact velocity peak — deterministic, easier than AE | `curveCut.ts` |
| Punch-in ease in+out with blur (§5c) | `punchEase` + CSS blur peaking at velocity peak | `motion.ts` |
| Two-plane counter-scaled parallax (§6b) | bg 100→102%, fg 100→105% linear — trivial interpolates | `Evidence.tsx` (drift), scene code |
| Cutout + paper border + soft shadow (§7c) | alpha-silhouette dilation (16-direction offset stamp) in paper colour + CSS drop-shadow | `PaperizedImage.tsx` |
| Highlighter swipe, Multiply, 8–12f (§7b) | absolutely-positioned bar, `mixBlendMode: multiply`, width interpolate | `HighlighterSwipe.tsx` |
| Focus pull / suppression (§7b) | dim/desaturate/blur wrapper on the document, target region untouched | scene code (pattern in SKILL.md) |
| Monospaced counters (§8) | `tabular-nums` + eased count-up | `VoxCounter.tsx` |
| Map animations | `world-atlas` + `topojson-client` + `d3-geo` — real country shapes, no plugins | scene code |

## What Remotion makes obsolete (from §13 ffmpeg gotchas)

| ffmpeg gotcha | In Remotion |
|---|---|
| `drawbox w=0` = full width flash | just don't render the bar below 2px — it's a React conditional |
| `blend` mishandling packed RGB | browser compositing; no format pinning needed |
| `perspective` has no alpha, smears edges | CSS 3D transforms preserve alpha natively |
| `perspective` has no `t` variable | everything is a function of `frame` |
| `zoompan d=` N² frames on stills | `interpolate(frame, ...)` on scale — no frame duplication concept |
| `crop` w/h init-only | all props animate per frame |
| shell `$` escaping in filter graphs | no shell; it's TypeScript |

Still relevant from §13 (carries over to any renderer):
- fps must match `DraftMeta.fps` exactly (set composition fps from it).
- SAR 1:1 (Remotion default; only breaks if you post-process carelessly).
- Clip length ≥ target span; overlay duration = span's duration.
- `addMediaResources` as its own call; `expand()` is semantic → use `words()` + `through()`.

## Known limits (be honest about these)

- **Full-frame radial CA over live composition**: cheap per-asset (baked), expensive
  per-frame full-comp in the browser. If the team wants it globally, do a post pass:
  `ffmpeg -i in.mp4 -vf "rgbashift=..."` variant or a dedicated Remotion `<CA>` canvas
  component at a small quality cost. Decide per video, don't default it on.
- **Semantic cutout** (isolating a subject from its background) is not pure code. Local `rembg` (offline model) or
  pre-cut assets. Matte quality is the whole job (§7c build finding).
- **Remotion renders in Chromium**: keep filters modest per frame; bake heavy image
  work with `scripts/paperize.mjs` when a scene uses many stylized stills.
