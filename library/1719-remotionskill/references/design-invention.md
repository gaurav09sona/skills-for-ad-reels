# Design invention — never hardcode layouts

**Read `unique-every-time.md` first** — supreme mandate. This file details spatial invention.

## The failure mode

Agents copy `LaunchFlythroughWorld.tsx` zone positions, copy blocks, and card orbits — then swap
accent colors. Every film looks like the same remotionskill template with different branding.
**That is hardcoding. It is a ship blocker.**

## The rule

**Steal camera physics. Invent spatial design.**

| Reuse (engine) | Invent fresh (every project) |
|----------------|------------------------------|
| `FlythroughViewport` | World topology (shape of the journey) |
| `useFlythrough` / `whipZoom` | Zone positions, sizes, Y-spacing |
| `CinematicVignette`, `FilmGrain` | Typography placement and angles |
| Music generation approach | Which UI frame (browser/phone/terminal/doc) |
| Corpus **motion** patterns | Color atmosphere, parallax layers |
| Site-faithful copy from URL | Decorative elements, proof widgets |

**Showcase files are reference implementations — read for technique, never paste layouts.**

## Mandatory: Spatial World Map

Before coding, draw a **unique** world in the creative brief. No two projects share the same map.

```md
## Spatial World Map — [Project]

Topology:     canyon descent | spiral climb | split-lane | orbital ring | zigzag ladder
World height: 4200px (varies per film — do not default 5200)
Open frame:   inside letter E | through gap in grid | macro on cursor | split-screen tear
Hook shape:   vertical stack | horizontal ribbon | orbital words | diagonal cascade
Product zone: 3D browser left-tilt | phone portrait center | full-bleed UI no chrome | doc+panel
Proof zone:   floating stat orbs | timeline rail | terminal output | map pins
Lockup:       corner mark | wide ticker | centered resolve (only if open was asymmetric)
Parallax:     2–4 invented layers with named content (not generic horizon lines)
```

**Gate:** If you cannot describe how this world differs from `LaunchFlythroughWorld` in 3+ ways,
the design is not invented yet.

## Topology menu — pick one per project

Rotate across projects. **Never repeat the last project's topology.**

| Topology | Camera journey | Visual character |
|----------|----------------|------------------|
| `canyon-descent` | Straight down narrow corridor, walls close in | Claustrophobic → release at product |
| `spiral-climb` | worldY + rotateY orbit around central axis | Premium, architectural |
| `split-lane` | Alternates left/right zones on zigzag path | Editorial, magazine |
| `orbital-ring` | Camera orbits a central product mock | Hero product as sun |
| `macro-to-wide` | Extreme macro texture → pull back reveals UI | Tactile, craft |
| `horizontal-sweep` | Mostly translateX with shallow Y | Cinematic widescreen |
| `stacked-cards` | Cards at staggered depths, camera weaves between | Playful SaaS |
| `brutalist-blocks` | Hard rectangular zones, sharp camera cuts | Institution, YC-style |
| `type-tunnel` | Words form walls; camera flies through corridor | Motion.so kinetic |
| `data-landscape` | Charts/metrics as terrain hills | Fintech, analytics |

## Zone invention checklist

Each zone must be **designed**, not templated:

```md
[ ] Zone Y positions are non-uniform (not 0, 650, 1450, 2200, 3200…)
[ ] At least one zone uses asymmetric layout (content ≠ center)
[ ] At least one zone has no typography (atmosphere/proof only)
[ ] UI frame type chosen for THIS brand (not default browser)
[ ] 3+ elements have unique rotate/translate (not copy-paste angles)
[ ] Parallax layers have project-specific content (not ACCENT horizon lines)
[ ] Whip zoom targets an invented focal point (not generic gallery cards)
[ ] Lockup composition differs from open (not same center stack)
```

## Cross-project memory

In `creative-brief.md`, record:

```md
## Design fingerprint (must differ from prior films)
- Topology used:
- Open device/frame:
- Hook layout:
- Product reveal shape:
- What we explicitly avoided copying:
```

When doing a **second film for same brand**, change topology + open + UI frame minimum.

## What agents must NOT do

```tsx
// WRONG — copying showcase structure
<div style={{top: 650}}>
  {["Creative", "direction", "for", "Remotion."].map(...)}
</div>
```

```tsx
// RIGHT — invented world from Spatial World Map
<div style={{top: zoneY.hook, left: layout.hookAnchor}}>
  {brief.heroLines.map((line, i) => (
    <HookPlane key={line} angle={layout.angles[i]} />
  ))}
</div>
```

Extract **constants from the brief**, not from showcase files.

## Ship blockers (design)

- Spatial layout matches showcase zone structure (same Y bands + same element types).
- Gallery card orbit / storyboard chip stack copied from `LaunchFlythroughWorld`.
- Second project uses identical `WORLD_H` and zone count without brief justification.
- Spatial World Map missing from creative brief.
- Layout Palette archetypes not assigned per zone.
- Agent pasted showcase TSX and changed colors only.

## Engine reference (only)

```txt
showcase/src/utils/flythrough.ts
showcase/src/components/film/FlythroughViewport.tsx
showcase/scripts/generate_music.py
```

Do **not** treat these as layout sources:

```txt
LaunchFlythroughWorld.tsx   — example only
ProductFlythroughWorld.tsx  — example only
YCFlythroughWorld.tsx       — example only
```
