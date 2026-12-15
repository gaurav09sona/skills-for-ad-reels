# Unique every time — zero hardcoding

**Supreme mandate.** Load before any film code. Overrides all examples and showcase files.  
Pair with **`zero-hardcode.md`** and **`on-brand.md`**.

## Zero tolerance

```txt
Every film = a new design invented from the brief.
Product films = new [Brand]Film.tsx + beats[] in design-variation.json.
Launch films = new World.tsx + zones[] in design-variation.json.
Copying showcase layouts (even with new colors) = instant ship blocker.
Reusing zone Y bands, beat order, or UI frame defaults = instant ship blocker.
```

## Product films (series-bespoke)

```txt
engine: "series-bespoke"
Required: brand-read.json + design-variation.json + film-sketch.md
Code: showcase/src/compositions/[Brand]Film.tsx — one file per brand
Banned: ShowcaseProductWorld, ZoneSnapViewport, StatCardGrid lockup
```

Beat map lives in `design-variation.json` → `beats[]`. **Never copy frame stops from another film.**

There is no "good enough remix." If a designer recognizes the remotionskill template, fail.

## Read order

1. `unique-every-time.md` (this file)
2. `creative-roulette.md` — spin 12 axes
3. `spatial-vocabulary.md` — invention primitives
4. `design-invention.md`
5. `launch-film-playbook.md`

## Mandatory deliverable: `design-variation.json`

Create in `projects/[name]/` **before** `World.tsx`. Gate: no code without this file.

```json
{
  "project": "acme-launch",
  "topology": "split-lane",
  "variationSeed": "acme-voice-ai-teal-22s",
  "dimensions": {
    "worldHeightPx": 4370,
    "zoneCount": 5,
    "openFrame": "macro-cursor-click",
    "hookShape": "horizontal-ribbon-right",
    "uiFrame": "phone-portrait-3d",
    "productReveal": "whip-from-left-lane",
    "lockupStyle": "bottom-ticker",
    "parallaxLayers": ["mesh-gradient", "floating-metrics", "scan-line"],
    "typeTreatment": "mono-slam-plus-serif-accent",
    "cameraOpenScale": 5.8,
    "whipFrames": [52, 198, 312]
  },
  "diffFromShowcase": [
    "Opens on cursor macro not giant center serif",
    "Hook is horizontal ribbon not scattered vertical words",
    "Product in phone not tilted browser",
    "Zones at Y 0/480/1290/2680/3900 not showcase bands",
    "Lockup is ticker not centered logo"
  ],
  "bannedPatternsAvoided": [
    "no-5200-world-height",
    "no-storyboard-chip-stack",
    "no-gallery-card-orbit",
    "no-horizon-line-parallax"
  ],
  "uniquenessScore": 92,
  "roulette": {
    "openFrame": "cursor-macro",
    "topology": "split-lane",
    "hookShape": "horizontal-ribbon-right",
    "uiFrame": "phone-portrait-3d",
    "colorAtmosphere": "mesh-gradient",
    "typePair": "serif-display+sans",
    "motionPersonality": "staccato-whips",
    "proofDevice": "live-chart-draw",
    "lockup": "bottom-ticker",
    "soundCharacter": "hybrid-electronic",
    "transitionLogic": "whip-through-object",
    "negativeSpace": "left-two-thirds-empty"
  }
}
```

**Minimum 8 items in `diffFromShowcase`.** Minimum **12 roulette axes**. **`uniquenessScore` ≥ 92.**

## Pre-flight commands (mandatory before render)

```bash
cd showcase && node scripts/preflight-all.mjs projects/[name]
```

Director gate checks: variation JSON, world-sketch, adversarial review, uniqueness scan.

**Exit 1 = do not render.**

## Variation dimensions — pick fresh every project

For each dimension, **write the chosen value**. Cross out any value used in your last 2 projects.

| Dimension | Options (pick one — rotate) |
|-----------|----------------------------|
| Topology | canyon, spiral, split-lane, orbital, macro-wide, horizontal-sweep, stacked-cards, brutalist, type-tunnel, data-landscape, **cross-cut-rails**, **island-chain** |
| World height | 3800–5600px — **never default 5000/5200** |
| Open frame | inside-glyph, grid-gap, cursor-macro, split-tear, flash-frame, **negative-space-corner**, **extreme-crop-logo** |
| Hook shape | vertical-scatter, horizontal-ribbon, orbital-ring, diagonal-cascade, **column-offset**, **wave-path** |
| UI frame | browser-tilt-left, browser-tilt-right, phone-center, phone-angled, full-bleed-no-chrome, doc-panel-split, terminal-only, **native-mac-chrome**, **tablet-landscape** |
| Product reveal | whip-into-ui, scroll-reveal, click-then-expand, morph-from-type, **split-screen-merge**, **zoom-through-hole** |
| Proof beat | stat-orbs, timeline-rail, terminal-log, map-pins, **live-chart-draw**, **comparison-split** |
| Lockup | corner-mark, bottom-ticker, asymmetric-cta, **full-bleed-type-only**, **split-logo-url** |
| Parallax | invented layers only — **never** generic horizontal gradient lines |
| Type | serif+sans pair chosen per brand — placement **never** default center stack |

## Banned constants (showcase clone detector)

**Never use these unless brief explicitly documents why:**

```txt
WORLD_H = 5200 | 5000
zone Y: 0, 650, 1450, 2200, 3200, 4000, 4700
kinetic words: ["Creative", "direction", "for", "Remotion."]
storyboard chips: "01 Cold Open", "02 The Hook", …
gallery card orbit at top 3200
horizon lines: Array.from({length: 8}) gradient stripes
open: fontSize 280 center serif "remotionskill"
terminal block at top 4000 with skills install command
```

If your `World.tsx` contains **3+ banned patterns**, rebuild from `design-variation.json`.

## Uniqueness rubric — score before ship

Score each 0–10. **Total must be ≥ 92/100.**

| Criterion | 10 = |
|-----------|------|
| Topology fresh | Never used in last 2 projects; fits brief |
| Open frame surprise | First 2s unlike any prior remotionskill film |
| Zone layout asymmetric | ≥2 zones break center axis |
| UI frame on-brand | Chosen for product type, not default browser |
| Camera path bespoke | Keyframes derived from zone map, not showcase frames |
| Typography placement | Angled/scattered/invented — not 3× center fade-up |
| Parallax original | Project-specific layers with meaning |
| Lockup differs from open | Composition reversal or new shape |
| Sound matches design | Phrase cuts align to invented beats |
| Blind test | ≤1 failure on pro-blind-test |

Record score in `design-variation.json` and `delivery-report.md`.

## Code contract — brief-driven only

**All layout numbers live in `design-variation.json` or `storyboard.json`.**  
**World.tsx reads from brief — zero magic numbers in JSX.**

```tsx
import {buildCameraFromZones, type WorldBrief} from "../../utils/worldFromBrief";
import brief from "../acme-launch/design-variation.json";

const FLY = buildCameraFromZones(brief);
const Z = brief.zones; // y, archetype, content refs

export const AcmeWorld = () => (
  <div style={{height: brief.dimensions.worldHeightPx}}>
    <HookZone y={Z[0].y} layout={Z[0]} />
    ...
  </div>
);
```

Use `showcase/src/utils/worldFromBrief.ts` — **do not import showcase World components.**

## Director ritual (mandatory)

1. **Visit site** — screenshot, palette, verbatim copy.
2. **Pick 3 corpus refs** — steal motion, not pixels.
3. **Fill variation dimensions** — 8+ non-default choices.
4. **Write Spatial World Map** ASCII sketch in brief.
5. **Write `design-variation.json`** — 5+ diffFromShowcase bullets.
6. **Spin creative roulette** — 12 axes in `creative-roulette.md`.
7. **Write `design-variation.json`** — 8+ diffFromShowcase bullets.
8. **Score uniqueness** — if <90, respin roulette.
9. **Build `World.tsx` from `_template/World.tsx`** — no showcase paste.
10. **Run preflight** — `node scripts/preflight-all.mjs projects/[name]`.
11. **Render with sound** — blind test — ship.

## Ship blockers (unique every time)

- `design-variation.json` missing or uniquenessScore < **90**.
- Fewer than **8** `diffFromShowcase` bullets.
- Fewer than **12** roulette axes documented.
- Pre-flight script exits non-zero.
- `World.tsx` imports or copies from `LaunchFlythroughWorld` / `ProductFlythroughWorld`.
- Banned constant detector finds 3+ matches.
- Topology same as previous project in same repo folder.
- Agent cannot explain in one sentence what makes this world's **shape** unique.

## Cross-video memory

Maintain `projects/DESIGN-LOG.md` (append only):

```md
| Project | Topology | Open | UI frame | World H |
|---------|----------|------|----------|---------|
| acme    | split-lane | cursor-macro | phone | 4370 |
```

**Next project must differ on ≥4 columns.**

## Showcase files = museum, not mall

```txt
LaunchFlythroughWorld.tsx    — technique reference ONLY
ProductFlythroughWorld.tsx   — technique reference ONLY
YCFlythroughWorld.tsx        — technique reference ONLY
```

Read once for camera engine patterns. **Never fork as starting point.**
