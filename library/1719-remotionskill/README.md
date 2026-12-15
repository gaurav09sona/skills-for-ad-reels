<p align="center">
  <img src="brand/logo.svg" alt="remotionskill" width="96" />
</p>

<h1 align="center">remotionskill</h1>

<p align="center">
  <strong>Every video showcase-worthy. Every frame human-directed.</strong><br>
  Beat Motion.so on launch. Beat AnimStats on product. Open Remotion source you can fork.
</p>

<p align="center">
  <a href="https://videoskill.ideatr.dev"><strong>Live gallery</strong></a> ·
  <a href="https://skills.sh/arjunkshah/remotion-design-director/remotionskill">skills.sh</a> ·
  <a href="https://github.com/arjunkshah/remotion-design-director">GitHub</a> ·
  <a href="https://gitlab.com/arjunkshah/remotion-design-director">GitLab</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT" />
  <img src="https://img.shields.io/badge/Remotion-4.x-black" alt="Remotion" />
  <img src="https://img.shields.io/badge/showcase--worthy-required-gold" alt="Showcase worthy" />
</p>

---

## What this is

**remotionskill** is an agent skill + open Remotion repo that makes every promo film good enough for [remotion.dev/showcase](https://www.remotion.dev/showcase) — and human enough that motion designers don't clock it as AI.

| Without | With remotionskill |
|---------|-------------------|
| Generic fade-up slideshow | Bespoke `Series` film per brand |
| 4x zoom crops, half off frame | Safe camera — hard cuts, in-frame QA |
| Words-only beats | Stat count-up, real UI, kinetic type |
| Mesh / glass slop | On-brand tokens from live site |
| Silent renders | Scored music on every gallery MP4 |
| Template recycling | Zero hardcode — every film invented |

Pair with **official Remotion skills** for APIs. This skill governs taste, architecture, and ship gates.

---

## Gallery — all showcase caliber

**[videoskill.ideatr.dev](https://videoskill.ideatr.dev)** — autoplay gallery, scored, frame-QA'd.

| Film | Duration | Bar | Architecture |
|------|----------|-----|--------------|
| Launch trailer | 30s | Motion.so 4-beat pipeline | `LaunchMotionWorld` |
| LiveKit | 18s | Latency slam + room grid + SDK | `LiveKitFilm` bespoke |
| Rork | 18s | Phone prompt + screen fan | `RorkFilm` bespoke |
| Anara | 18s | Paper split + BibTeX | `AnaraFilm` bespoke |
| Sync Labs | 18s | Waveform timeline + dub grid | `SyncLabsFilm` bespoke |
| YC Summer 2027 | 18s | Orange manifesto + founder graph | `YCCohortFilm` bespoke |
| Oura Ring | 18s | Score rings + hypnogram | `OuraRingFilm` bespoke |

<p align="center">
  <a href="https://videoskill.ideatr.dev"><strong>Watch the live gallery →</strong></a>
</p>

Full catalog: [`docs/GALLERY.md`](docs/GALLERY.md)

---

## Install the skill

```bash
npx skills add github:arjunkshah/remotion-design-director -g -y
```

```
Use remotionskill to direct an 18s product film. Load the-best.md first.
Write brand-read.json + design-variation.json. Build bespoke [Brand]Film.tsx. Music required.
```

---

## Quality bar (non-negotiable)

Load **`references/the-best.md`** first every session. Then:

| Pillar | File |
|--------|------|
| **Zero hardcode (every film)** | `references/zero-hardcode.md` |
| **On-brand (every real product)** | `references/on-brand.md` |
| Remotion collage bar | `references/showcase-worthy.md` |
| Human-directed motion | `references/human-craft.md` |
| 30s launch | `references/beat-motion.md` |
| 18s product | `references/showcase-caliber.md` |
| Instant fail tells | `references/anti-slop.md` |
| 30-second ship test | `references/really-good-bar.md` |

**Ship blockers:** half-off-frame crops · opacity slideshow · static beat >48f · no music · mesh/glass slop · words-only beat · launch opens on browser chrome · no frame QA at beat boundaries.

---

## Repository

```
SKILL.md                          # Agent skill — start here
references/
  the-best.md                     # Unified playbook (load first)
  showcase-worthy.md              # Remotion showcase bar
  human-craft.md                  # Directed-not-generated gate
  beat-motion.md                  # Motion.so launch structure
  showcase-caliber.md             # AnimStats product structure
showcase/
  src/components/film/            # Launch + product worlds
  src/utils/humanMotion.ts        # Drift, stagger, HUMAN_SPRING
  scripts/render-gallery.sh       # Render all gallery MP4s
  README.md                       # Composition docs
docs/GALLERY.md                   # Film catalog
website/                          # videoskill.ideatr.dev
brand/BRAND.md                    # Flat black brand system
```

---

## Develop locally

```bash
# Preview
cd showcase && npm install && npm run dev

# Render full gallery → website/gallery/
cd showcase && chmod +x scripts/render-gallery.sh && ./scripts/render-gallery.sh

# Frame QA at beat boundaries
npx remotion still LaunchTrailer /tmp/qa.png --frame=420
npx remotion still LiveKitFilm /tmp/qa.png --frame=90

# Deploy site (locked alias — never raw vercel --prod)
cd website && ./deploy-videoskill.sh
```

---

## Architectures — product films are bespoke

**Launch 30s (900f)** — remotionskill trailer only:

```tsx
<ZoneSnapViewport zones={LAUNCH_MOTION_ZONES} frameStops={[0, 150, 420, 720]}>
  <LaunchMotionWorld />
</ZoneSnapViewport>
```

**Product 18s (540f)** — new file per brand, `Series` hard cuts:

```tsx
<Series>
  <Series.Sequence durationInFrames={90}><BeatFromBrief /></Series.Sequence>
  ...
</Series>
```

Do **not** clone `ShowcaseProductWorld`. See `references/zero-hardcode.md`.

---

## License

MIT — see [LICENSE](LICENSE).
