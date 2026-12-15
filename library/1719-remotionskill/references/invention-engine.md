# Invention engine — how films get built

The **engine is reusable. The art is not.**

## Stack

| Layer | File | Role |
|-------|------|------|
| Spin | `scripts/spin-roulette.mjs` | 12-axis deterministic roulette |
| Brief | `design-variation.json` | Zones, dimensions, score ≥92 |
| Sketch | `world-sketch.md` | ASCII topology before code |
| Red-team | `adversarial-review.md` | 5 challenges → PASS |
| Render | `InventedWorld.tsx` | Brief → zones → archetypes |
| Camera | `worldFromBrief.ts` | `buildCameraFromZones()` |
| Archetypes | `archetypeRegistry.tsx` | Composable layout primitives |
| Gate | `preflight-all.mjs` | Exit 0 or no render |
| Quality | `really-good-bar.md` | 18/22 checklist |

## InventedWorld pipeline

```txt
design-variation.json
       ↓
brief.zones[]  →  archetypeRegistry  →  zone sections at zone.y
       ↓
buildCameraFromZones()  →  FlythroughViewport keyframes
       ↓
render MP4
```

**No `LaunchFlythroughWorld`. No magic `top: 650`. No `WORLD_H = 5200`.**

## Gallery projects (invented briefs)

| Film | Project folder | Topology |
|------|----------------|----------|
| remotionskill | `projects/launch-trailer/` | cross-cut-rails |
| LiveKit | `projects/livekit/` | island-chain |
| Rork | `projects/rork/` | s-curve-descent |
| Anara | `projects/anara/` | horizontal-sweep |
| Sync Labs | `projects/sync-labs/` | data-landscape |
| YC Cohort | `projects/yc-summer-2027/` | brutalist-blocks |

Compositions load briefs via `projectBriefs.ts` — not hardcoded showcase worlds.

## Commands

```bash
# Spin roulette for new project
node scripts/spin-roulette.mjs acme-voice-ai-22s-teal projects/acme-launch

# Full director gate
node scripts/preflight-all.mjs projects/acme-launch

# Render
npx remotion render LiveKitFilm ../website/gallery/livekit.mp4 --timeout=180000
```

## Adding archetypes

1. Build primitive in `ProductLayoutScenes.tsx` or `archetypeRegistry.tsx`
2. Name it in `spatial-vocabulary.md`
3. Reference in `design-variation.json` zones
4. **Never** copy a full showcase world — compose primitives only

## Ship contract

```txt
roulette (12) → variation (≥92) → sketch → adversarial PASS
→ InventedWorld → preflight-all → really-good (18/22) → DESIGN-LOG append
```

Load with `director-oath.md` at session start.
