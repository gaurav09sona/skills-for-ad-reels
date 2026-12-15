# On-brand — always

**Every film for a real product must look, sound, and move like that brand.**  
Not remotionskill defaults. Not swapped accent on a template.

Load **`on-brand.md`** on every session that mentions a company, product, or URL.  
Pair with `product-site-fidelity.md`, `unique-every-time.md`, `human-craft.md`.

---

## Ship blockers

- Colors/fonts invented instead of extracted from live site or app
- Hero copy written by agent instead of verbatim from marketing site
- **Fun brand** cut like a luxury watch film (or vice versa)
- Same motion personality on Oura and Duolingo
- Generic dark dashboard + one accent hex
- Film passes "palette swap" test — could be any company
- **Hardcoded beat map** copied from gallery or last project
- **ShowcaseProductWorld** or zone scroll reused with new colors

---

## Zero hardcode tie-in

All tokens in code trace to `brand-read.json`.  
All structure traces to `design-variation.json` `beats[]` or `zones[]`.  
See **`zero-hardcode.md`**.

---

## Mandatory workflow (before any scene code)

```txt
1. Open live site (and app/marketing if product has one)
2. Write projects/[name]/brand-read.json
3. Pick brand personality → sets pacing, motion, sound, type
4. Write design-variation.json (layout invention — separate from brand)
5. Map tokens into composition constants — single source of truth
6. Ship gate: brand-read checklist (below)
```

**No `brand-read.json` → no render.**

---

## Brand read template

Create `projects/[name]/brand-read.json`:

```json
{
  "name": "Oura",
  "url": "https://ouraring.com",
  "appReference": "Oura app instrument panel",
  "personality": "instrument",
  "voice": "Calm, precise, wellness — not clinical, not hype",
  "copy": {
    "hero": ["Subtle.", "Power."],
    "heroSub": "The world's smallest smart ring is here.",
    "cta": "Explore",
    "ctaSecondary": "Shop"
  },
  "colors": {
    "canvas": "#0B0B0F",
    "surface": "#16161C",
    "text": "#FFFFFF",
    "textSecondary": "#9A9AA5",
    "accents": {
      "readiness": "#4FD1C5",
      "sleep": "#7C6FF0",
      "activity": "#F5A623"
    },
    "note": "Tri-domain — color means health pillar, not decoration"
  },
  "typography": {
    "display": "Inter",
    "body": "Inter",
    "mono": null,
    "displayWeight": 700,
    "bodyWeight": 400,
    "heroSizePx": 108,
    "feel": "Geometric sans, score-as-hero, quiet labels"
  },
  "media": {
    "imagery": "product macro, ring on finger, dark canvas",
    "uiStyle": "score rings, contributor bars, hypnogram bands",
    "avoid": "ECG monitor, gold luxury, serif editorial"
  },
  "motion": {
    "personality": "instrument",
    "avgBeatSec": 3.5,
    "cutStyle": "hard-cut-series",
    "energy": "low-medium",
    "holdStyle": "organic-pulse"
  },
  "sound": {
    "character": "sparse-piano-minor-pad",
    "bpmRange": [72, 88],
    "no": "aggressive drops, metronomic hi-hats"
  }
}
```

Template file: `projects/_template/brand-read.json`

---

## Brand personality → film style

Pick **one** primary personality. Subtone OK (e.g. `consumer` + `playful`).

| Personality | Examples | Pacing | Cuts | Motion | Type | Sound |
|-------------|----------|--------|------|--------|------|-------|
| **playful** | Duolingo, Notion campaigns, mobile games | Fast — 2–3s beats | Hard, staccato | Bouncy springs, overshoot OK | Rounded sans, big friendly headlines | Upbeat, 110–128 BPM, phrase stabs |
| **luxury** | Rolex, Aesop, premium watches | Slow — 5–8s holds | Few, long dissolves or static | Minimal drift, no slam | Thin/light serif or refined sans, wide tracking | Sparse piano, strings, room tone |
| **instrument** | Oura, Whoop, health dashboards | Medium-slow — 3–4s | Hard but gentle | Sin pulse, ring sweeps, data builds | Inter/system, **number is hero** | 72–90 BPM, warm pad, no percussion spam |
| **devtools** | Linear, Stripe, Vercel | Medium-fast — 2.5–4s | Hard cuts | Crisp snaps, code typing, cursor | Sans + mono for code | Electronic hybrid, tight edits |
| **institution** | YC, universities, finance | Medium — 3–5s | Confident hard cuts | Weighted type, minimal decoration | Bold sans or institutional serif | Brass/subtle pulse, restrained |
| **consumer** | Airbnb, Spotify, lifestyle apps | Medium — 3–4s | Rhythmic to music | UI state changes, photo parallax | Brand sans from site | Pop/house aligned to brand campaigns |
| **editorial** | Anara, research, media | Medium — 3–5s | Match line reads | Text-led, scroll, doc surfaces | Serif display + sans body | Acoustic/minimal |

### Pacing dials (frames @ 30fps)

| Personality | Min beat | Max beat | Events / 18s |
|-------------|----------|----------|------------|
| playful | 45f (1.5s) | 90f (3s) | 30+ |
| luxury | 120f (4s) | 240f (8s) | 8–12 |
| instrument | 90f (3s) | 150f (5s) | 12–18 |
| devtools | 60f (2s) | 120f (4s) | 20–28 |
| institution | 90f (3s) | 180f (6s) | 12–16 |
| consumer | 75f (2.5s) | 135f (4.5s) | 18–24 |

**Wrong pairing = off-brand.** Duolingo at 8s holds feels dead. Rolex at 1.5s cuts feels cheap.

---

## Extract tokens (how)

### Colors
1. Open site in browser → inspect hero, buttons, app screenshots
2. Record **roles**: canvas, surface, text, accent(s) — not just one hex
3. Multi-accent brands (Oura): document semantic map — each hue = meaning
4. Never default to purple/gold/remotionskill cream

### Typography
1. DevTools → computed font on H1, body, buttons
2. Note weight (400/600/700), letter-spacing, case
3. Load via Google Fonts link in Remotion if needed
4. **Do not** use Georgia/serif unless site uses serif

### Copy
1. Hero H1/H2 **verbatim** — copy-paste, don't paraphrase
2. CTA button label exact
3. App UI labels from product (Readiness, Today, etc.)

### Media / UI style
1. What is the hero **subject**? Product photo, app UI, data viz, type only?
2. What UI components are iconic? (Oura rings, Linear issues, Stripe charts)
3. What does the brand **never** do? (Oura: no hospital ECG; Rolex: no bounce springs)

---

## Code discipline

```tsx
// projects/oura-ring/brand-read.json → composition constants
const BRAND = {
  canvas: "#0B0B0F",
  readiness: "#4FD1C5",
  sleep: "#7C6FF0",
  sans: 'Inter, -apple-system, sans-serif',
} as const;

// Motion from personality — showcase/src/utils/brandMotion.ts
import {getBrandMotion} from "../utils/brandMotion";
const motion = getBrandMotion("instrument");
spring({ frame, fps, config: motion.spring });
```

**Single source:** `brand-read.json` → constants at top of bespoke composition.  
Never scatter hex codes invented mid-file.

---

## Brand-read ship checklist

Before render, all YES:

- [ ] `brand-read.json` committed in `projects/[name]/`
- [ ] Hero copy matches live site (verbatim)
- [ ] Colors match site/app (5+ roles documented)
- [ ] Typeface matches site (family + weight)
- [ ] Personality chosen → pacing table applied
- [ ] Motion energy matches personality (no bounce on luxury)
- [ ] Music character matches personality
- [ ] Iconic UI/media from brand shown (not generic chart)
- [ ] Swap test fails — cannot pass as different company

---

## Examples

| Brand | Personality | Film approach |
|-------|-------------|---------------|
| **Oura** | instrument | Series cuts, score rings, hypnogram, Inter, tri-domain hues |
| **Rolex** (hypothetical) | luxury | Long holds, product macro, thin serif, no stat grids |
| **Duolingo** (hypothetical) | playful | Fast Series, mascot/color pops, bouncy UI, 24s dense |
| **Linear** | devtools | Issue UI, keyboard shortcuts, crisp cuts, mono accents |
| **YC** | institution | Orange/black, bold manifesto type, confident restraint |

---

## Cross-reference

| Need | File |
|------|------|
| Zero hardcode mandate | `zero-hardcode.md` |
| Site layout fidelity | `product-site-fidelity.md` |
| Layout invention | `unique-every-time.md` |
| Pacing + music detail | `fast-paced-output.md`, `premium-sound.md` |
| Anti generic UI | `anti-slop.md` |
| Code utils | `showcase/src/utils/brandMotion.ts` |
