# Changelog

## 2026-07-15 — Invention engine: gallery films off hardcoded worlds

### Showcase
- **`InventedWorld.tsx`** — brief-driven flythrough from `design-variation.json`
- **`archetypeRegistry.tsx`** — composable zone primitives (macro-hit, site-browser-tilt, etc.)
- **`projectBriefs.ts`** — loads invented briefs per gallery film
- **6 invented project folders** — livekit, rork, anara, sync-labs, launch-trailer, yc-summer-2027
- **`spin-roulette.mjs`** — deterministic 12-axis roulette CLI
- Compositions migrated off `LaunchFlythroughWorld` / `ProductFlythroughWorld` / `YCFlythroughWorld`
- Gallery MP4s re-rendered from invented briefs

### Skill
- **`references/invention-engine.md`** — full pipeline documentation
- Preflight supports `engine: "invented"` (no per-project World.tsx required)

## 2026-07-15 — Director oath: sketch, red-team, elite quality bar

### Skill
- **`references/director-oath.md`** — agent contract, three-sentence gate, score ≥92
- **`references/anti-template-manifesto.md`** — session-start manifesto
- **`references/world-sketch.md`** — mandatory ASCII side + top-down before code
- **`references/adversarial-review.md`** — 5 red-team challenges, PASS required
- **`references/really-good-bar.md`** — elite checklist 18/22, separate from uniqueness
- **`preflight-all.mjs`** — full director gate (variation + sketch + adversarial + uniqueness scan)
- **`preflight-uniqueness.mjs`** — raised to ≥92, designDNA, hardcoded `top:` detection
- **SKILL.md** — director pipeline table, oath + manifesto at session start
- **launch-film-playbook** — world-sketch + adversarial + really-good steps integrated

### Showcase
- **`_template/world-sketch.md`** + **`adversarial-review.md`** scaffolds
- **`design-variation.json`** — designDNA + adversarialReview fields
- **`worldFromBrief.ts`** — validates designDNA + adversarial PASS

## 2026-07-15 — Unique every time: zero hardcoding mandate

### Skill
- **`references/unique-every-time.md`** — supreme rule, variation dimensions, banned constants, ≥92 rubric
- **`design-variation.json`** template — mandatory before World.tsx
- **`worldFromBrief.ts`** — brief-driven camera builder + showcase clone detector
- **`projects/DESIGN-LOG.md`** — cross-project memory, must differ ≥4 dimensions
- Showcase worlds marked DO NOT COPY

## 2026-07-15 — Design invention: unique layouts every time

### Skill
- **`references/design-invention.md`** — ban copying showcase layouts; invent Spatial World Map per project
- **`launch-film-playbook.md`** rewritten — engine-only reuse; new `World.tsx` per client
- Topology menu (canyon, spiral, split-lane, orbital, etc.) — rotate across projects
- Ship blockers: hardcoded showcase zones, missing design fingerprint

## 2026-07-15 — Skill overhaul: launch film playbook

### Skill
- **`references/launch-film-playbook.md`** — single authoritative doc for launch films; overrides contradictions
- Fixed SKILL.md contradictions (TransitionSeries vs flythrough, opacity fades, workflow passes)
- Updated anti-slideshow, motion-pipeline, cracked-director to reference FlythroughViewport
- Slideshow detector checklist (10 questions, 2+ YES = rebuild)
- Frontmatter description rewritten — no more "rich TransitionSeries"

## 2026-07-14 — Flythrough films + real music + launch corpus

### Skill
- **`references/launch-video-database.md`** — master index of Tier S/A launch films
- **Deep corpus** — Motion, Linear, Stripe, Vercel, Loom, Framer, Ramp steal sheets
- **SKILL.md** — flythrough camera mandatory, real chord-score music, ban hi-hat beeps
- Ship blockers: opacity crossfade beats, <2 whip zooms, metronomic procedural score

### Showcase
- **`FlythroughViewport` + `useFlythrough`** — spatial world, traveling camera, whip zooms
- `LaunchFlythroughWorld`, `ProductFlythroughWorld`, `YCFlythroughWorld` — no opacity slideshow
- **`generate_music.py` v2** — Am9→F→C→G pads, arpeggio plucks, sub bass (108 BPM, 45s)
- `BeatPulse` removed from launch compositions

### Media
- All gallery films re-rendered with flythrough v3 + new music
- Deployed to https://videoskill.ideatr.dev

## 2026-07-14 — Anti-slideshow: continuous camera films

### Skill
- **`references/anti-slideshow.md`** — real film doctrine: camera rig, single world, parallax, morph cuts
- Ship blockers: TransitionSeries slideshow structure, static camera, no depth layers
- Motion.so corpus updated with slideshow veto list

### Showcase
- **`CameraRig` + `LivingCanvas` + `DepthLayer`** — continuous 3D camera system
- `YCCinematicWorld` — YC film as single traveling timeline (no scene wipes)
- `ProductCinematicWorld` — all f.inc films rebuilt with same architecture
- Benchmark: Motion launch style (@_adishj / motion.so)

### Media
- Gallery films re-rendered with cinematic camera
- Launch trailer rebuilt as continuous camera film (~19s)

## 2026-07-14 — Cracked director + YC Summer 2027 launch

### Skill
- **Cracked director mode** — `references/cracked-director.md` (elite bar, 10 commandments, deliverable bundle)
- **Launch brief template** — `references/launch-brief-template.md` (mandatory before scene code)
- **YC corpus** — `references/corpus/y-combinator.md` (brutalist orange, 0px radius, apply flow)
- Ship blockers: missing storyboard/brief for cracked launches; real-brand without site audit

### Showcase
- **YCCohortFilm** — fictional YC Online Cohort Summer 2027 (~17s)
- `showcase/projects/yc-summer-2027/` — storyboard, creative brief, delivery report
- `components/yc/YCSitePages.tsx` — site-faithful brutalist YC UI

### Media
- `media/yc-summer-2027.mp4` — rendered launch film

## 2026-07-14 — Motion.so integration

### Skill
- **Motion corpus entry** — `references/corpus/motion-so.md` (pipeline, 4-beat storyboard, kinetic hook)
- **Motion pipeline** — `references/motion-pipeline.md` with Research/Plan gates + `storyboard.json` template
- Director playbook + SKILL.md: launch films default to Cold Open → Hook → Product Reveal → Lockup
- `corpus/index.json` updated with `motion-so` entry

### Showcase
- New `cinematic/MotionBeats.tsx` — `ColdOpenCinematic`, `KineticHook`, `BrandResearchFlash`, `PlanModeFlash`, `LogoLockupCinematic`, `StoryboardChip`
- `FincProductFilm` restructured to Motion 4-beat + research flash
- `LaunchTrailer` opens with Plan Mode storyboard + cinematic kinetic type

### Gallery / site
- All 5 films re-rendered with Motion beat structure
- Gallery cards show prompt-behind-video (motion.so pattern)
- Deployed to [videoskill.ideatr.dev](https://videoskill.ideatr.dev)

## 2026-07-14 — Pro launch corpus + blind test

### Skill
- **Pro launch corpus** — `references/pro-launch-corpus.md` + 10 analyzed entries (Linear, Stripe, Vercel, Arc, Apple, Notion, Figma, Raycast, Supabase, Retool)
- **Pro blind test** — 12-point human-vs-AI ship gate (`references/pro-blind-test.md`)
- Steal sheet template, `corpus/index.json` machine index
- Director playbook: corpus in Phase 1, blind test before ship

### Showcase
- Editorial craft: `BeatPulse`, human stagger, snap cuts (4f), skeleton loading, cursor hover→click
- `utils/editorial.ts` — human timing imperfection helpers

### Gallery
- Re-rendered with pro editorial motion; deployed to [videoskill.ideatr.dev](https://videoskill.ideatr.dev)

## 2026-07-13 — Layout ingenuity + showreel media

### Skill
- **Layout ingenuity mandate** — every beat gets a distinct archetype; Layout Palette required in creative brief
- New reference: `references/layout-uniqueness.md` (archetype catalog, ship blockers, cross-video memory)
- `SKILL.md` updated: LAYOUT dial, behavioral contract step, composition section, anti-patterns, pass gates
- `director-playbook.md` and `fast-paced-output.md` reference layout uniqueness

### Showcase
- Launch trailer rebuilt with 9 unique layouts (edge manifesto, split contrast, corner chips, rail stats, diagonal CTA, etc.)
- f.inc gallery films each use a distinct palette (mobile device, doc split, timeline rail, billboard metric, …)
- New components: `LayoutScenes.tsx`, `ProductLayoutScenes.tsx`

### Website
- Theme toggle: light ↔ dark only; default follows OS when no saved preference
- Gallery films re-rendered with music; deployed to [videoskill.ideatr.dev](https://videoskill.ideatr.dev)

### Repository
- `media/` — showreel MP4s + poster frames for README
- README overhaul with embedded video and gallery grid

## 2026-07-12 — remotionskill rebrand

- Rebrand from Remotion Design Director to **remotionskill**
- Flat black brand (Linear / Lovable style)
- Gallery carousel + scroll autoplay on site
- f.inc portfolio product films (LiveKit, Rork, Anara, Sync Labs)
- Mandatory music + fast-paced output references

## Earlier

- Director-grade excellence mandate, premium sound, human animation craft
- Creative arsenal references, QA rubric, director playbook
