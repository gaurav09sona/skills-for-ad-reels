---
name: motion-graphics
description: Router + decision map for generating motion graphics in this Remotion project. Trigger whenever the user wants to create an animation, motion graphic, animated chart, 3D scene, intro, lower-third, overlay, title card, explainer, or any video graphic for YouTube long-form or short-form/reels. Picks the right web-animation library (GSAP, D3, Three.js, Lottie, Framer Motion) for the use case, then hands off to the matching mg-* skill. Use this FIRST when the right tool is unclear.
---

# Motion Graphics Router

This project pairs **Remotion** (frame-deterministic React video) with web animation
libraries. The skill is knowing **which library fits which job**. Pick one, then read
the matching skill below for the prompting pattern and code template.

## Decision map — pick by use case

| You want to make… | Use | Skill |
|---|---|---|
| SaaS intro, launch video, slide-deck reveal, precise sequenced choreography | **GSAP** | `mg-gsap-timeline` |
| Animated chart, comparison, funnel, "data becomes the content" explainer, diagram | **D3** | `mg-d3-dataviz` |
| Product rotation, 3D object, environment fly-through, 3D explainer | **Three.js** | `mg-three-3d` |
| Lightweight icon/micro animation, social clip, app-onboarding bit, fast first-pass | **Lottie** | `mg-lottie` |
| UI demo / app-mockup feel, bouncy vertical short-form motion | **Framer Motion** | `mg-framer-ui` |
| Transparent overlay, title card, motion-path, render/export settings | (rendering) | `mg-rendering` |

GSAP vs Framer Motion (common confusion):
- **GSAP** → fixed timeline choreography ("A finishes, B starts 0.3s later, C overlaps B"). Best for rendered video.
- **Framer Motion** → reactive / physics / UI feel. Better for interactive demos; in rendered video, values must still be driven by the frame.

Vanilla Three.js vs React Three Fiber:
- **Vanilla three** → simple self-contained scenes. Claude generates it more reliably.
- **@react-three/fiber + drei** → when you need component composition / shared state across 3D elements.

## Universal workflow (applies to every library)

1. **Start simple.** One clean idea per composition (text typing in, one chart, one object). Lots of moving elements + fancy transitions gets messy fast.
2. **Iterate in the same session.** Best outputs are a simple skeleton refined 3–4 times in one conversation — quality compounds because the context carries.
3. **Everything is frame-deterministic.** All animated values come from `useCurrentFrame()` via Remotion's `spring()` / `interpolate()`. Never let a library run on its own clock during a render (no `d3.transition()`, no Framer `animate` timing, no `requestAnimationFrame` loops). See each skill for the right pattern.
4. **Render with the right settings.** Transparent overlays → see `mg-rendering`.

## Project layout

- `src/Root.tsx` — registered compositions (the catalog).
- `src/compositions/*.tsx` — one working example per library; copy one as a starting point.
- `src/lib/brand.ts` — colors, fonts, canvas sizes (landscape / vertical / square). Restyle everything from here.
- `out/` — rendered output.

## Run it

- `npm run dev` — open Remotion Studio to preview/scrub.
- `npm run render -- <CompId> out/clip.mp4` — render to mp4.
- `npm run render:transparent -- <CompId> out/overlay.mov` — transparent ProRes 4444.

## The official Remotion skills (recommended companion)

Install the Remotion team's 28 rule files for deeper component/transition/render
guidance: run `npx skills @remotion-dev/skills` in the project root. They cover
component patterns, transitions, animation primitives, audio, and render best
practices. The `mg-*` skills here add the **library-selection + prompting** layer
on top.
