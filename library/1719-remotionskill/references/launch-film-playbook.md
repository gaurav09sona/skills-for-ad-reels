# Launch film playbook — mandatory

Pair with **`references/unique-every-time.md`** (supreme) and `design-invention.md`.

## Gate zero: design-variation.json

**No Remotion code until** `projects/[name]/design-variation.json` exists with:
- 8+ variation dimensions filled (non-default)
- 8+ `diffFromShowcase` bullets
- 12 roulette axes
- `designDNA` + `adversarialReview.status: PASS`
- `uniquenessScore` ≥ **92** (self-scored via rubric in unique-every-time.md)

Also required before code: `world-sketch.md` (ASCII topology), `adversarial-review.md` (Status: PASS).

Template: `showcase/projects/_template/design-variation.json`

This doc overrides conflicting advice elsewhere in SKILL.md.

## What you are making

Not slides. Not a remix of the showcase template. **One invented spatial world. One traveling camera.**

```txt
SLIDESHOW (forbidden)          REAL FILM (required)
─────────────────────          ────────────────────
TransitionSeries stack         FlythroughViewport (engine only)
Copy showcase zone layouts     Invent Spatial World Map per brief
Opacity crossfade beats        Camera Y-travel + scale
Hi-hat click track             Chord pad + arp score
Same 5200px world every time   World height + topology vary per project
```

## Execution order — no skipping

| Step | Gate | Output |
|------|------|--------|
| 1. Research | Site visited | `research.md` — verbatim hero, palette, screenshots |
| 2. Corpus | 3+ Tier S/A | `steal-sheet.md` — **motion language**, not pixel layouts |
| 3. Design | Variation doc | `design-variation.json` + `world-sketch.md` |
| 3b. Red team | Adversarial | `adversarial-review.md` — Status: PASS |
| 4. Storyboard | Camera + zones | `storyboard.json` — unique zone map |
| 5. Music | Chord score | `public/music.mp3` — no metronomic hi-hats |
| 6. Build | New world file | `projects/[name]/World.tsx` — from `_template/`, zone.y only |
| 6b. Gate | Director preflight | `node scripts/preflight-all.mjs projects/[name]` — exit 0 |
| 7. Quality | Really good bar | `really-good-bar.md` — ≥18/22 |
| 8. Blind test | ≤1 failure | `blind-test.md` |
| 9. Ship | All blockers pass | `delivery-report.md` + append `DESIGN-LOG.md` |

## Design invention — mandatory

Load `references/design-invention.md`.

**Reuse camera engine. Invent everything visible.**

Before code:

1. Pick **topology** — not used last 2 projects.
2. Write **Spatial World Map** — unique Y positions, asymmetric zones, chosen UI frame.
3. Assign **Layout Palette** archetype per zone.
4. Record **design fingerprint** — 3+ ways this differs from showcase films.

**Ship blocker:** pasted showcase layouts with swapped colors.

## Storyboard — camera + invented zones

```json
{
  "brief": "22s launch for [Product]",
  "topology": "split-lane",
  "worldHeightPx": 4800,
  "designFingerprint": ["opens right-rail", "phone frame not browser", "ticker lockup"],
  "camera": {"zoomRange": "0.8x–6.5x", "whipMoments": ["0:04", "0:12", "0:18"], "minKeyframes": 8},
  "zones": [
    {"id": "01", "y": 0, "height": 420, "archetype": "edge-manifesto-right"},
    {"id": "02", "y": 520, "height": 900, "archetype": "diagonal-band"},
    {"id": "03", "y": 1680, "height": 1400, "archetype": "mobile-device"}
  ]
}
```

Zone Y values and archetypes **must be invented** — do not copy showcase defaults.

## Corpus — steal motion, not layouts

Load `references/launch-video-database.md`. Extract camera behavior, cut rhythm, sound — not positions.

## Code — engine only

```tsx
import {buildCameraFromZones, validateBrief, type WorldBrief} from "../../utils/worldFromBrief";
import brief from "../[client]/design-variation.json";

const errors = validateBrief(brief as WorldBrief);
if (errors.length) throw new Error(errors.join("; "));

const FLY = buildCameraFromZones(brief as WorldBrief, durationFrames);
```

### Per-project files

```txt
projects/[client]/
  creative-brief.md
  storyboard.json
  World.tsx              # unique — new every time
  [Client]Film.tsx
```

## Detectors before ship

**2+ YES = rebuild.** See `design-invention.md` for hardcoded-design questions.

## Engine files (technique only)

```txt
showcase/src/utils/flythrough.ts
showcase/src/components/film/FlythroughViewport.tsx
showcase/scripts/generate_music.py
```

Showcase worlds are **examples, not templates.**
