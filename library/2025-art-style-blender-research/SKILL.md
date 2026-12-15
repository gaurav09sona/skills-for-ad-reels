---
name: art-style-blender-research
description: "Routes art-style and Blender research questions to the right places — wiki knowledge base at /Users/bbroeking/projects/research, existing implementation skills (`blender-stylized-game-assets`, `threejs-stylized-game-bootstrap`, `evoke-online-game-feel`, `character-creator-design`, `reference-to-ui`), and external sources to ingest. Knows that the wiki is currently a greenfield on this topic, names the gap areas, and tells you which sources to pull when filling them. Use when working on art direction, visual style choice, reference gathering, color/lighting design, toon/cel shading research, painted-texture vs PBR decisions, animation principles, Blender pipeline questions, or comparing the look of one game to another. Do NOT use for hands-on asset modeling or three.js bootstrap (those are the implementation skills it routes to)."
metadata:
  tags: ["research", "art-style", "blender", "3d", "stylized", "knowledge-base", "routing"]
  version: "1.0.0"
---

# Game Art Style & Blender Research Router

This skill is a **routing layer** for art-style and Blender research, parallel to `game-ai-npc-research`. It tells you which existing skill, wiki article, or external source to reach for when a task touches art direction or 3D pipelines. The full research map lives at `/Users/bbroeking/projects/research/output/art-style-blender-research-map.md` — read it first if you have not.

## Setup (always run first if querying the KB)

```bash
cd /Users/bbroeking/projects/research && source .venv/bin/activate
```

All `kb` commands require the venv.

## Honest baseline: the KB is mostly empty, but seeded

The wiki has **first-pass articles for two gap areas** (hand-painted texture pipeline, reference style catalog covering Wind Waker / A Short Hike / RuneScape 3) and **nothing on the rest** (toon shading internals, color theory, animation principles, art bibles, rigging, PBR vs stylized, procedural texturing, mood boards). Most art-style tasks will still require ingesting external sources before `kb ask` becomes useful.

### What now exists (read these first)
- `wiki/art/techniques/hand-painted-texture-pipeline.md` — philosophy, three workflow options, toolchain, Blizzard art-direction principles, UV considerations, pitfalls
- `wiki/art/techniques/toon-shading.md` — canonical recipe, outline implementation comparison (inverted-hull vs Sobel post-process vs geometry-shader), GLSL ramp shader code, three.js MeshToonMaterial + ShaderMaterial patterns, Genshin/BotW additions
- `wiki/art/theory/color-and-lighting.md` — color script discipline (Pixar/Eggleston/Romano), limited-palette tactics, lighting as storytelling, Journey/Wind Waker case studies, moodboard→palette-lock→in-engine-test workflow
- `wiki/art/theory/silhouette-shape-language.md` — thumbnail test, three primary shapes (circle/square/triangle) and their associations, primary/secondary/tertiary shape hierarchy, Cuphead vocabulary, pitfalls
- `wiki/art/theory/animation-principles.md` — Disney's 12 principles applied to game animation, the 80/20 for stylized cozy games, game-specific principles beyond Disney's 12 (input responsiveness, animation cancellation, blend trees), checklist
- `wiki/art/pipeline/blender-threejs-pipeline.md` — pre-export checklist, GLB export settings (Draco/WebP), texture optimization, animation export, three.js GLTFLoader + DracoLoader, gltfjsx, common pitfalls
- `wiki/art/pipeline/procedural-generative.md` — when procedural beats hand-authored, Blender geometry nodes, Substance Designer, WFC for tilesets, hybrid workflows, runtime vs bake-to-static
- `wiki/art/styles/reference-catalog.md` — Wind Waker, A Short Hike, RuneScape 3 with comparison table
- `wiki/games/cel-shading.md` — cel shading technique overview
- `wiki/games/a-short-hike.md` — A Short Hike design + reception

### When to hand off to the orchestrator
For end-to-end art direction work (style choice → palette lock → silhouette → asset modeling → animation → engine integration), hand off to **`stylized-art-direction`** — the orchestrator skill that distills the principles from these articles and routes to the right downstream sub-skill at each stage. This research-router skill stays focused on lookups and ingestion.

## Subtopic → where to look first

### "How do I actually model / render / ship this style?"
This is implementation, not research. Hand off to the right skill:
- Blender modeling, GLB export, rigging, materials → **`blender-stylized-game-assets`**
- three.js scene setup, MeshToonMaterial, outlines, performance → **`threejs-stylized-game-bootstrap`**
- Character creator scope and patterns → **`character-creator-design`**
- UI/HUD visual design pipeline → **`reference-to-ui`**

### "What feeling should this style evoke?"
- → **`evoke-online-game-feel`** (cozy / nostalgic / 2000-2010 online game design philosophy)

### "What's the visual style of [reference game], and how do I reproduce it?"
- KB will not have this article yet. Ingest sources, then synthesize.
- See "How to fill the gap" below.

### "What art style should I pick for my game?"
- KB has nothing yet. Ask user about: target feeling (use `evoke-online-game-feel` levers), platform constraints (browser/three.js limits favor low-poly + toon), team size (hand-painted is solo-doable, PBR usually isn't), and reference games they like.
- Then propose 2-3 directions with tradeoffs. Do not invent style claims from training data and present them as KB-backed.

### "Compare style A vs style B / what are the techniques behind X?"
- KB won't have this. Suggest ingesting:
  - GDC vault talks for both games (search `gdcvault.com`)
  - *80 Level* breakdowns
  - Polycount threads
  - The games' own postmortems
- Then `kb compile` and `kb ask`.

## Decision tree: how to answer an art-style question

1. **Is this implementation work (modeling, shading, rendering, exporting)?**
   - Hand off to `blender-stylized-game-assets`, `threejs-stylized-game-bootstrap`, or `character-creator-design`. Do not redo their work.

2. **Is this a "what feeling am I going for" question?**
   - Hand off to `evoke-online-game-feel`.

3. **Is this research about a specific style, technique, or art-direction theory?**
   - Check if the wiki has anything yet (`kb search "<term>"` — likely returns nothing useful).
   - If empty: state that explicitly to the user, then either (a) suggest ingesting sources before answering, or (b) answer from general knowledge but flag the limitation.
   - If user wants depth: ingest 2-5 sources, `kb compile`, then `kb ask "<question>" -f markdown`.

4. **Did you produce something worth keeping?**
   - `kb file-output <path>` into a new `wiki/art/` folder (the proposed structure is in the research map).

## Top gaps and the first sources to ingest for each

When the task lands in a gap area, suggest these sources first.

| Gap | First sources |
|---|---|
| Reference style catalog (Wind Waker, Genshin, A Short Hike, RS3, etc.) | GDC vault postmortems, *80 Level* interviews, Art of [game] artbooks, Reddit r/IndieDev breakdowns |
| Toon / cel shading techniques | Roystan toon shader tutorial, Catlike Coding Unity series, three.js MeshToonMaterial source, Genshin tech art GDC |
| Hand-painted texture pipeline | Polycount wiki, *Hearthstone* art-direction GDC, Blizzard hand-paint tutorials |
| Color & lighting for stylized 3D | Disney/Pixar color script writeups, *Journey* lighting GDC, *Sky: Children of the Light* postmortem |
| Silhouette & shape language | Scott Robertson *How to Render*, Mike Mattesi *Force*, Marco Bucci / Trent Kaniuga YouTube |
| Animation principles | Johnston/Thomas *The Illusion of Life*, *11 Second Club* breakdowns, GDC animation talks |
| Blender → engine pipeline | Official Blender docs, threejs.org GLB guide, Sketchfab tutorials |

## How to fill the gap (workflow)

For each reference game or technique you want to learn:

1. `kb ingest url <postmortem-or-talk-URL>` — pull text into `raw/`
2. (Optional) Obsidian Web Clipper hotkey to also save reference images locally
3. `kb compile` — integrate into wiki
4. `kb ask "<synthesis question>" -f markdown` — generate a structured summary
5. `kb file-output <output-path>` — file back into `wiki/art/` (folder structure proposed in the research map)

Aim for 5-10 reference games seeded before expecting `kb ask` to give comparative answers worth trusting.

## When to ask the user for more context

Ask before doing heavy work, especially when:

- The task could go research-direction or implementation-direction (e.g. "help me with art for my game" — clarify before assuming).
- The user implies a style without naming a reference (e.g. "stylized" — ask for 2-3 reference games so the answer is grounded).
- About to ingest a large source list — confirm direction first.
- The user wants a "best" art style recommendation — clarify platform (browser/three.js favors low-poly + toon), team size, target feeling, and reference games before answering.

Don't ask for clarification on:
- Implementation handoffs (just point to the right skill).
- Obvious lookups (just check or admit the gap).

## Hygiene flags to surface when relevant

- The wiki has no `art/` folder yet — propose creating one (`wiki/art/styles/`, `wiki/art/techniques/`, `wiki/art/theory/`, `wiki/art/pipeline/`) when filing the first art-related output. Structure mirrors `wiki/games/`.
- Do not invent KB-backed claims about art styles. If the wiki is empty, say so.
