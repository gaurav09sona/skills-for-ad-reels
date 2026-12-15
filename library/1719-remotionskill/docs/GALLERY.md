# Gallery catalog

Every film in `website/gallery/` must pass **`references/showcase-worthy.md`**, **`references/zero-hardcode.md`**, and **`references/on-brand.md`** (real brands) before deploy.

Live: **[videoskill.ideatr.dev](https://videoskill.ideatr.dev)**

---

## Launch trailer

| Field | Value |
|-------|-------|
| Composition | `LaunchTrailer` |
| Duration | 30s / 900 frames @ 30fps |
| Output | `website/gallery/launch-trailer.mp4` |
| Source | `showcase/src/compositions/LaunchTrailer.tsx` |
| World | `LaunchMotionWorld.tsx` |
| Bar | Motion.so — Cold Open → Hook → Product → Lockup |

---

## Product films (18s each) — all bespoke

Each film has `brand-read.json`, `design-variation.json`, `film-sketch.md`, and its own `*Film.tsx`. **No shared zone-scroll template.**

| Company | Composition | Topology | Output |
|---------|-------------|----------|--------|
| LiveKit | `LiveKitFilm` | `sfu-edge-console` | `livekit.mp4` |
| Rork | `RorkFilm` | `prompt-phone-cascade` | `rork.mp4` |
| Anara | `AnaraFilm` | `paper-split-rail` | `anara.mp4` |
| Sync Labs | `SyncLabsFilm` | `waveform-sync-rail` | `sync-labs.mp4` |
| YC Summer 2027 | `YCCohortFilm` | `manifesto-orange-band` | `yc-summer-2027.mp4` |
| Oura Ring | `OuraRingFilm` | `app-instrument-panel` | `oura.mp4` |
| **BlanketXA** | `BlanketXAFilm` | `blockbuster-trailer-cards` | `blanketxa.mp4` (30s) |

See `showcase/projects/DESIGN-LOG.md` for cross-film uniqueness memory.

---

## Render all

```bash
cd showcase
./scripts/render-gallery.sh
```

## Pre-flight (before render)

```bash
cd showcase
node scripts/preflight-uniqueness.mjs projects/livekit
node scripts/preflight-uniqueness.mjs projects/oura-ring
# ... each project
```

## QA checklist (every update)

```bash
# Audio present
ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 website/gallery/livekit.mp4

# Beat boundary stills
npx remotion still LiveKitFilm /tmp/qa-90.png --frame=90
npx remotion still OuraFilm /tmp/qa-100.png --frame=100
```

Watch with sound. All YES on `really-good-bar.md` → deploy.

```bash
cd website && ./deploy-videoskill.sh
```

---

## Adding a new film

1. Write `projects/[name]/brand-read.json` + `design-variation.json` + `film-sketch.md`
2. Run pre-flight — must pass before code
3. Build `src/compositions/[Brand]Film.tsx` — bespoke `Series`, no gallery clone
4. Register in `src/Root.tsx`
5. Render → `website/gallery/[name].mp4`
6. Append `projects/DESIGN-LOG.md`
7. Update this file + `website/index.html`
