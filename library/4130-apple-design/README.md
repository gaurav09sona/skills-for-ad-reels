# apple-design

A complete, agent-readable specification of Apple's design language — typography, color, materials and Liquid Glass, shape, depth, iconography, components, layout, UI motion, and motion graphics.

Built as a **skill**: one router file, fifteen deep-dive docs, machine-readable tokens, and a 203-image reference library. Works locally, as a Git repo, or dropped into any agent's skills directory.

---

## Start here

**[`SKILL.md`](SKILL.md)** — the router. It contains the core mindset, the ten laws, an instant-answer table, and a routing table that points to the right doc for any task. An agent should load `SKILL.md` first and pull only the docs a given task needs.

## Structure

```
apple-design/
├── SKILL.md                              Router, core rules, working procedure
├── README.md                             This file
├── docs/                                 15 deep-dive specifications
│   ├── 01-philosophy.md                  Four human needs, eight named principles, restraint
│   ├── 02-typography.md                  SF Pro, full type scale, tracking/leading law
│   ├── 03-color.md                       System palette hex values, backgrounds, gradients
│   ├── 04-layout-spacing.md              8pt system, grids, margins, screen blueprints
│   ├── 05-shape-corners.md               Squircles, radius scale, concentric nesting
│   ├── 06-materials-liquid-glass.md      Material system, Liquid Glass recipe, vibrancy
│   ├── 07-shadows-lighting.md            Lighting model, shadow scale, layered shadows
│   ├── 08-iconography.md                 Glyph construction, rendering modes, app icons
│   ├── 09-components.md                  13 components, fully dimensioned
│   ├── 10-motion-core.md                 Springs, easing, ten motion principles, physics
│   ├── 11-motion-transitions.md          Every UI transition + microinteraction catalog
│   ├── 12-motion-graphics.md             ★ Film/broadcast motion graphics — 13 sections
│   ├── 13-platforms.md                   iOS, iPadOS, macOS, watchOS, visionOS, web, print
│   ├── 14-accessibility.md               Reduced motion/transparency/contrast, Dynamic Type
│   └── 15-anti-patterns.md               What Apple never does, with fixes
├── reference/
│   ├── TOKENS.md                         Every numeric token, human-readable
│   ├── tokens.json                       Machine-readable token set
│   ├── tokens.css                        Drop-in CSS custom properties + utility classes
│   ├── QUICK-ANSWERS.md                  Decision → answer lookup
│   ├── CHECKLIST.md                      Pre-ship verification
│   └── IMAGE-INDEX.md                    All 203 images, captioned
└── assets/                               203 reference images, 12 topic folders
    ├── 01-foundations/          (9)
    ├── 02-typography/          (10)
    ├── 03-color/                (9)
    ├── 04-materials-glass/     (19)
    ├── 05-shape-depth/          (8)
    ├── 06-iconography/          (9)
    ├── 07-components/          (17)
    ├── 08-platforms/           (17)
    ├── 09-motion-principles/   (19)   ┐
    ├── 10-motion-transitions/  (24)   │ 103 motion-specific
    ├── 11-motion-graphics/     (46)   │ references
    └── 12-motion-craft/        (15)   ┘
```

## Two motion disciplines

The spec deliberately separates them, because conflating them is the most common failure:

- **[`docs/10`](docs/10-motion-core.md) + [`docs/11`](docs/11-motion-transitions.md) — UI motion.** Reactive, interruptible, gesture-owned, spring-driven, 0.15–0.4s.
- **[`docs/12`](docs/12-motion-graphics.md) — Motion graphics.** Authored, linear, camera-owned, curve-driven, 0.4–2.0s per beat, cut to a tempo. Covers timing grids, kinetic typography, logo reveals, gradient/orb/particle/liquid systems, 3D product rendering and glass shading, camera language, animated data visualization, scene transitions, sound sync, styleframe process, and delivery specs.

## Using the tokens

```html
<link rel="stylesheet" href="reference/tokens.css">
```

```js
const tokens = await fetch('reference/tokens.json').then(r => r.json());
tokens.motion.spring.default;   // { damping: 1.0, response: 0.35 }
tokens.color.semantic.blue;     // { light: "#007AFF", dark: "#409CFF" }
```

`tokens.css` ships light/dark modes, `.liquid-glass`, `.material-regular`, `.card`, `.button-primary`, and correct `prefers-reduced-motion` / `prefers-reduced-transparency` / `prefers-contrast` handling.

## Conventions

- All measurements in **logical points (pt)**; 1pt = 1px at 1×.
- Every doc cross-links to related docs and to its image folder.
- Images are grouped by prefix (`liquid-glass-01`, `liquid-glass-02`, …) and captioned in [`reference/IMAGE-INDEX.md`](reference/IMAGE-INDEX.md).
- Docs are written to be read in isolation — an agent can load doc 12 alone and have everything it needs for a motion-graphics task.

---

Reference imagery is collected from public web sources for design study. Apple, iOS, macOS, watchOS, visionOS, SF Pro, SF Symbols, and Liquid Glass are trademarks of Apple Inc. This specification is an independent reference for design reasoning and is not affiliated with or endorsed by Apple.
