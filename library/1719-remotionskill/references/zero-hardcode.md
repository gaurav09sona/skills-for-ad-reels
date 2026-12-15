# Zero hardcode — totally unique every film

**Supreme mandate.** Load with `on-brand.md` and `unique-every-time.md` on every session.

Nothing in a film may come from memory, showcase paste, or remotionskill defaults.  
**Every number, color, beat, and layout choice must trace to `brand-read.json` or `design-variation.json`.**

---

## The rule

```txt
No magic numbers in JSX.
No shared composition as starting point.
No beat map copied from another film.
No remotionskill palette (#0D0F14, #D9CCAC) on real brands.
No "swap accent" on ShowcaseProductWorld or any gallery file.

If you cannot point to a JSON field for a value → it is hardcoded → fix before render.
```

---

## Two engines — both bespoke

| Engine | When | Code file | Brief drives |
|--------|------|-----------|--------------|
| **series-bespoke** | Product / gallery 15–24s | `[Brand]Film.tsx` | `beats[]`, frame stops, subjects |
| **flythrough-invented** | Launch / trailer 30s | `World.tsx` | `zones[]`, `worldHeightPx`, camera |

Pick engine in `design-variation.json`:

```json
{ "engine": "series-bespoke" }
```

**Never** import `ShowcaseProductWorld`, `LaunchMotionWorld`, or gallery compositions as parents.

---

## Mandatory project files (before any scene code)

```txt
projects/[name]/
  brand-read.json          ← colors, type, copy, personality (on-brand.md)
  design-variation.json    ← topology, beats/zones, diffFromShowcase (unique-every-time.md)
  film-sketch.md           ← ASCII beat map OR world-sketch.md for flythrough
```

**Missing any file → no code → no render.**

---

## What must NOT be hardcoded

| Category | Wrong | Right |
|----------|-------|-------|
| Colors | `#D9CCAC`, `#7C3AED`, invented accent | `brand-read.json` → `colors.*` |
| Type | Georgia center stack by default | Site-extracted family + weight |
| Copy | Agent paraphrase | Verbatim from `brand-read.json` copy |
| Beat durations | `100, 140, 160, 140` copied from Oura | `design-variation.json` beats + `brandMotion.ts` |
| Beat subjects | stat → hook → UI → stat grid | Invented per brand in `beats[]` |
| Zone Y | `650, 1450, 2200…` | `design-variation.json` zones only |
| World height | `5200` / `5000` | Unique value 3800–5600 in brief |
| Springs | Same config every film | `getBrandMotion(personality)` |
| Composition | Fork `ShowcaseProductWorld.tsx` | New file `[Brand]Film.tsx` |

---

## Banned product-film template (instant fail)

```txt
ZoneSnap vertical scroll
Beat 01: generic stat card grid open
Beat 02: scattered kinetic words (Creative / direction / for / Remotion)
Beat 03: tilted browser with placeholder UI
Beat 04: StatCardGrid three-up lockup
```

**3+ of these in one film → rebuild from scratch.**

---

## Banned launch-film constants

See `unique-every-time.md` banned list. Highlights:

```txt
WORLD_H = 5200 | 5000
zone top: 650, 1450, 2200, 3200, 4000, 4700
fontSize: 280 center serif open
gallery card orbit
horizon gradient stripes Array.from({length: 8})
```

---

## Code contract

**All layout and brand tokens flow from JSON at composition top:**

```tsx
import brand from "../projects/oura-ring/brand-read.json";
import brief from "../projects/oura-ring/design-variation.json";
import {getBrandMotion, beatDurationFor} from "../utils/brandMotion";

const C = brand.colors;
const motion = getBrandMotion(brand.personality as BrandPersonality);

// Beat lengths from brief — not copied from another film
const beatFrames = brief.beats.map((b, i) =>
  b.frames
    ? parseBeatRange(b.frames)
    : beatDurationFor(brand.personality as BrandPersonality, i)
);

export const OuraRingFilm = () => (
  <Series>
    {brief.beats.map((beat, i) => (
      <Series.Sequence key={beat.id} durationInFrames={beatFrames[i]}>
        <Beat subject={beat.subject} tokens={C} motion={motion} />
      </Series.Sequence>
    ))}
  </Series>
);
```

**Rules:**
- Constants block at top = **only** mappings from `brand-read.json`
- Beat map = **only** from `design-variation.json`
- Subcomponents receive props — no duplicate hex literals deep in file
- One composition file per brand — never parameterize a shared "ProductFilm"

---

## Uniqueness gate (every film)

Before render, document in `design-variation.json`:

| Field | Minimum |
|-------|---------|
| `diffFromShowcase` | **8** bullets — what differs from every gallery film |
| `designDNA.oneLineShape` | One sentence — spatial journey unique to this brand |
| `uniquenessScore` | **≥ 92** / 100 |
| `engine` | `series-bespoke` or `flythrough-invented` |

For flythrough: also **12 roulette axes** (see `creative-roulette.md`).

Append to `projects/DESIGN-LOG.md` — next project must differ on **≥ 4** columns.

---

## Pre-flight (mandatory)

```bash
cd showcase && node scripts/preflight-uniqueness.mjs projects/[name]
```

Product films (`engine: series-bespoke`): checks `brand-read.json`, `beats[]`, composition scan.  
Launch films (`engine: flythrough-invented`): checks `zones[]`, `World.tsx`, banned Y bands.

**Exit 1 = do not render.**

---

## Ship blockers (zero hardcode)

1. Composition imports from `ShowcaseProductWorld` or clones zone-scroll
2. `brand-read.json` or `design-variation.json` missing
3. Colors/fonts not traceable to brand-read
4. Beat structure matches last project or gallery default
5. `diffFromShowcase` < 8 or uniquenessScore < 92
6. Agent cannot answer: *"What makes this film's shape unique?"* in one sentence
7. Swap-accent test passes — could be any company with new hex

---

## Cross-reference

| Need | File |
|------|------|
| Brand tokens | `on-brand.md` |
| Layout invention | `unique-every-time.md` |
| Anti factory thinking | `anti-template-manifesto.md` |
| Product quality bar | `showcase-caliber.md` |
| Motion from personality | `showcase/src/utils/brandMotion.ts` |
| Design memory | `projects/DESIGN-LOG.md` |
