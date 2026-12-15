# Remotion showcase caliber

**Target:** pass the [Remotion showcase](https://www.remotion.dev/showcase) **quality bar** — not one shared template.

Load **`zero-hardcode.md`** first. Quality ≠ layout reuse.

## What showcase films have in common (quality — not layout)

| Trait | Showcase films | Our requirement |
|-------|----------------|-----------------|
| **Visual subject** | Animated numbers, charts, UI — not copy slides | Invent per brand in `beats[]` |
| **Motion density** | Something moves every beat | `brandMotion.ts` per personality |
| **Frame safety** | Full 1920×1080 — no crop | Yes |
| **Polish** | Film grain, vignette, score | Yes |
| **Uniqueness** | Memorable one-off design | **8+ diffFromShowcase**, score ≥ 92 |

## NOT mandatory structure

Do **not** default to:

```txt
ZoneSnap scroll → stat open → kinetic hook → product UI → stat grid lockup
```

That pattern is a legacy gallery example (`ShowcaseProductWorld`). Cloning it = ship blocker.

**Beat 04 is NOT always StatCardGrid.** Lockup is invented per `design-variation.json`.

## Mandatory before product film code

```txt
1. zero-hardcode.md + unique-every-time.md
2. brand-read.json (on-brand.md)
3. design-variation.json — engine: series-bespoke, 8+ diffFromShowcase, beats[]
4. film-sketch.md — ASCII beat map
5. Bespoke composition per brand (e.g. OuraRingFilm.tsx)
6. Pre-flight before render
```

```bash
cd showcase && node scripts/preflight-uniqueness.mjs projects/[name]
```

## Reference examples (study quality, don't clone layout)

| Film | What to steal | What NOT to clone |
|------|---------------|-------------------|
| AnimStats | Count-up energy, bar builds | Exact beat map |
| ShowcaseProductWorld (legacy) | Stat motion craft only | Entire zone-scroll template |
| OuraRingFilm | Ring sweep, hypnogram, Series cuts | Frame stops for next brand |

## Anti-patterns (fail showcase QA)

- Series of static text slides with fade-up
- Flythrough scale 4x+ (half-off-screen)
- Generic purple gradient / mesh / glass slop
- First render ships without frame QA
- Same beat structure as last project

## Ship checklist

- [ ] `brand-read.json` + `design-variation.json` + `film-sketch.md` exist
- [ ] Pre-flight passed (uniquenessScore ≥ 92)
- [ ] Beat 01 has **brand-appropriate** visual subject (not always stat grid)
- [ ] Proof beat uses **iconic brand UI** from brief
- [ ] Lockup invented — not StatCardGrid unless brief says so
- [ ] Test frames at beat boundaries from `beats[]`
- [ ] Music on render
- [ ] Row appended to `projects/DESIGN-LOG.md`

## Compare before ship

> Would this sit next to AnimStats on remotion.dev/showcase?

If it's just words → add visual subject.  
If it's template slop → delete layers, rebuild bespoke.  
If swap-accent test passes → reinvent topology.
