# remotionskill showcase

Award-bar Remotion compositions. Every film here ships to **videoskill.ideatr.dev/gallery**.

## Quick start

```bash
npm install
npm run dev          # Remotion Studio
./scripts/render-gallery.sh   # all gallery MP4s → ../website/gallery/
```

## Compositions

| ID | Frames | FPS | Architecture | Human polish |
|----|--------|-----|--------------|--------------|
| `LaunchTrailer` | 900 | 30 | `LaunchMotionWorld` + ZoneSnap | drift, grain, vignette, score |
| `LiveKitFilm` | 540 | 30 | `LiveKitFilm` bespoke Series | latency + room grid + SDK |
| `RorkFilm` | 540 | 30 | `RorkFilm` bespoke Series | phone prompt + screen fan |
| `AnaraFilm` | 540 | 30 | `AnaraFilm` bespoke Series | paper split + BibTeX |
| `SyncLabsFilm` | 540 | 30 | `SyncLabsFilm` bespoke Series | waveform timeline + dub grid |
| `YCCohortFilm` | 540 | 30 | `YCCohortFilm` bespoke Series | orange manifesto + founder graph |
| `OuraFilm` | 540 | 30 | `OuraRingFilm` bespoke Series | on-brand rings + hypnogram |

## Architecture

```
src/components/film/
  LaunchMotionWorld.tsx      # 30s launch — beat Motion.so
  ShowcaseProductWorld.tsx   # LEGACY — do not clone for new films
  ZoneSnapViewport.tsx       # safe camera (no 4x crop)
src/components/showcase/
  AnimatedCounter.tsx        # stat count-up + StatCardGrid
src/utils/
  humanMotion.ts             # drift, stagger, HUMAN_SPRING
  motion.ts                  # slam, flash, whip
```

## Quality bar

Before updating gallery MP4s, read:

- `../references/the-best.md`
- `../references/zero-hardcode.md`
- `../references/on-brand.md`
- `../references/showcase-worthy.md`
- `../references/human-craft.md`

Frame QA:

```bash
npx remotion still LaunchTrailer /tmp/qa.png --frame=420
npx remotion still LiveKitFilm /tmp/qa.png --frame=90
```

## New product film

1. **Audit live site** → `projects/[name]/brand-read.json`
2. **Invent layout** → `projects/[name]/design-variation.json` (engine: `series-bespoke`, beats[], score ≥ 92)
3. **Sketch beats** → `projects/[name]/film-sketch.md`
4. **Pre-flight** → `node scripts/preflight-uniqueness.mjs projects/[name]`
5. Build **bespoke** `src/compositions/[Brand]Film.tsx` — tokens from JSON, `brandMotion.ts`
6. Register in `src/Root.tsx`
7. Render → `../website/gallery/[name].mp4`
8. Append `projects/DESIGN-LOG.md`
9. Gates: `zero-hardcode.md` + `on-brand.md` + `really-good-bar.md`

**Never** clone `ShowcaseProductWorld` or reuse another film's beat map.

## Skill docs

Agent playbook: `../references/the-best.md`  
Install: `npx skills add github:arjunkshah/remotion-design-director -g -y`
