# Remotion showcase caliber

**Target:** pass the [Remotion showcase](https://www.remotion.dev/showcase) **quality bar** — not one shared template.

## What showcase films have in common (quality — not layout)

| Trait | Showcase films | Our requirement |
|-------|----------------|-----------------|
| **Visual subject** | Animated numbers, charts, UI — not copy slides | Invent per brand |
| **Motion density** | Something moves every beat | Vary motion language per film |
| **Frame safety** | Full 1920×1080 — no crop | Yes |
| **Polish** | Film grain, vignette, score | Yes |
| **Uniqueness** | Memorable one-off design | **8+ diffFromShowcase** in design-variation.json |

## NOT mandatory structure

Do **not** default to:

```txt
ZoneSnap scroll → stat open → kinetic hook → product UI → stat grid lockup
```

That pattern is a legacy gallery example (`ShowcaseProductWorld`). Cloning it = ship blocker.

## Mandatory before product film code

```txt
1. unique-every-time.md
2. design-variation.json with 8+ diffFromShowcase
3. Bespoke composition file per brand (e.g. OuraRingFilm.tsx)
4. Series hard cuts OR invented camera — not vertical zone stack by default
```

## Reference examples (study quality, don't clone layout)

| Film | What to steal | What NOT to clone |
|------|---------------|-------------------|
| AnimStats | Count-up energy, bar builds | Exact beat map |
| ShowcaseProductWorld (legacy) | Stat motion craft | Zone scroll template |
| OuraRingFilm | Radial pulse, ECG draw, Series cuts | — |

## Anti-patterns (fail showcase QA)

- Series of static text slides with fade-up
- Flythrough scale 4x+ (half-off-screen)
- No animated statistics in first 3 seconds
- Generic purple gradient / mesh / glass slop
- First render ships without frame QA

## Ship checklist

- [ ] Beat 01 has counting metric animation
- [ ] Beat 03 uses real product layout primitive
- [ ] Beat 04 shows 3 stat cards with bar motion
- [ ] Test frames 0, 90, 270, 420, 539
- [ ] Music on render
- [ ] MP4 in `website/gallery/`

## Compare before ship

> Would this sit next to AnimStats on remotion.dev/showcase?

If it's just words → add stat motion.  
If it's template slop → delete layers.  
If it crops → ZoneSnap only.
