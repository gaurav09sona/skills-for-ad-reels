# Pro launch corpus — reference database

Load this **before** art direction on any launch, trailer, or product film. Pair with
`pro-blind-test.md`, `human-animation.md`, and `product-site-fidelity.md`.

## Why this exists

AI launch videos fail a simple test: show someone two films side-by-side — they can usually spot
the AI one. Professional work wins because of **specific editorial decisions** learned from hundreds
of real launches — not from generic motion templates.

This corpus is that learning, structured for agents. **Study 2–3 entries matching your brief**
before writing scene code. Extract principles; never copy aesthetics wholesale.

## How to use

### 1. Pick references (mandatory)

```md
Brief: [product type, tone, duration]
Corpus matches:
- primary: corpus/linear.md — minimal devtools editorial
- secondary: corpus/stripe.md — UI proof + confidence
- contrast: corpus/apple-product.md — restraint benchmark
```

### 2. Fill a steal sheet

```md
## Steal sheet (from corpus)

Cut rhythm:     [e.g. hard cuts on downbeats; 8–12f transitions max on fast promos]
Open:           [e.g. product UI before logo; no 3s logo fade]
Type:           [e.g. phrase breaks; 2-line hero max on screen]
UI:             [e.g. real chrome; cursor; loading → content]
Motion variety: [e.g. slam / whip / cut / hold — never all fade-up]
Sound:          [e.g. music drops before hero reveal; no wallpaper loop]
Anti-patterns:  [what these refs never do]
```

### 3. Add to corpus over time

When you find an excellent launch film, append an entry using `corpus/ENTRY-TEMPLATE.md`.
Goal: 50+ analyzed entries across SaaS, devtools, consumer, hardware.

## Corpus index

| Entry | Category | What to steal |
|-------|----------|---------------|
| [linear.md](corpus/linear.md) | DevTools · minimal | Editorial restraint, blur-slide hero, flat black, hard cuts |
| [stripe.md](corpus/stripe.md) | Fintech · UI proof | Real product surfaces, confident pacing, no decoration |
| [vercel.md](corpus/vercel.md) | DevTools · ship | Terminal + UI intercut, developer authenticity |
| [notion.md](corpus/notion.md) | Productivity | Soft motion, UI-as-hero, phrase typography |
| [arc.md](corpus/arc.md) | Browser · craft | Taste-forward, asymmetric layout, micro-interaction |
| [figma-config.md](corpus/figma-config.md) | Design tool | Live product demo, crowd-scale without chaos |
| [raycast.md](corpus/raycast.md) | Mac utility | Native UI fidelity, keyboard-first rhythm |
| [apple-product.md](corpus/apple-product.md) | Hardware · benchmark | Hold discipline, one idea per beat, sound-led |
| [supabase.md](corpus/supabase.md) | DevTools · backend | Real SQL/dashboard, query → result proof |
| [retool.md](corpus/retool.md) | Enterprise · builder | Drag-drop builder, live preview, workflow ROI |
| [motion-so.md](corpus/motion-so.md) | AI motion · cinematic | **Research → Plan gates**, 4-beat storyboard, kinetic hook before UI |
| [y-combinator.md](corpus/y-combinator.md) | Accelerator · brutalist | Orange blocks, 0px radius, apply flow, founder copy voice |

**Launch films default to Motion's 4-beat structure.** Load `references/motion-pipeline.md` for the full workflow and `storyboard.json` template. **Cracked launches** load `cracked-director.md` + `launch-brief-template.md`.

Steal sheet template: [corpus/steal-sheet-template.md](corpus/steal-sheet-template.md)

Structured machine index: [corpus/index.json](corpus/index.json)

## Cross-corpus patterns (what pros always do)

### Editorial

- **Cuts land on music** — downbeats and phrase boundaries, not arbitrary frame counts.
- **Hard cuts > slow fades** on fast promos — fades only for mood shifts.
- **Duration variation** — beats are 0.8s, 1.1s, 0.6s — not every scene 1.0s.
- **Human stagger** — similar elements offset 2, 3, 4, 2 frames — not uniform 5f.
- **One breath** — even fast films have 12–18f settles on the hero phrase.

### Visual

- **Real product first** — UI, site, or device before abstract type cards.
- **Brand-native chrome** — actual nav, buttons, fonts from the live site.
- **Asymmetric composition** — optical balance, not center-stack default.
- **Loading → content** — skeleton, then data — mimics real software.
- **Cursor / input** — click, type, scroll — proves the product is real.

### Sound

- **Score drives the cut** — editor listens blind and marks beats before picture lock.
- **Arrangement change** — strip down before hero; build after — not one loop.
- **Silence is a tool** — one beat of near-silence before CTA lands harder.

### Anti-patterns (corpus never contains these)

- Centered headline fade-up × 5
- Purple gradient mesh hero
- Generic dashboard with fake metrics
- Identical 15-frame entrance on every element
- Stock swoosh transitions
- Silent promo
- Logo for 3 seconds then tagline for 3 seconds (slideshow)

## Ship gate

Before delivery, run `pro-blind-test.md`. If a viewer would guess AI, return to corpus steal sheet
and fix the top 3 tells.

## Growing the database

```bash
# Add a new reference
cp references/corpus/ENTRY-TEMPLATE.md references/corpus/your-ref.md
# Fill analysis, add row to corpus/index.json
```

Sources to study: product homepages, YouTube launch films, Config keynotes, App Store previews,
Twitter/X ship threads with video, Y Combinator demo days (edited well), Apple keynote segments.
