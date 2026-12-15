---
name: remotionskill
description: >
  THE BEST Remotion launch skill. Beat Motion.so + Remotion showcase. ZoneSnap flythrough,
  AnimStats stat motion, site-faithful proof. Anti-slop. Open source. Pair with Remotion skills.
metadata:
  tags:
    - remotion
    - video
    - motion-design
    - launch-video
    - motion-so
    - creative-direction
    - animation
    - typography
    - sound-design
    - brand-system
---

# remotionskill

**THE BEST Remotion launch skill.** Beat Motion.so. Pass Remotion showcase. Never ship slop.

## Start here

Load **`references/the-best.md`** first — single playbook for the whole session.

Then load by film type:

| Film | Load |
|------|------|
| **Every film** | `zero-hardcode.md` — nothing hardcoded, totally unique |
| **Every real brand** | `on-brand.md` → write `brand-read.json` first |
| **Every video** | `showcase-worthy.md`, `human-craft.md`, `unique-every-time.md` |
| Launch / trailer | `beat-motion.md` |
| Product / gallery | `showcase-caliber.md`, `product-site-fidelity.md` |
| Always | `anti-slop.md`, `remotion-first.md` |

Install: `npx skills add github:arjunkshah/remotion-design-director -g -y`  
Proof: **https://videoskill.ideatr.dev**

## On-brand (mandatory for every real product)

**Before scene code:** write `projects/[name]/brand-read.json` per `references/on-brand.md`.

Extract from live site: **colors, typefaces, hero copy (verbatim), CTA style, iconic UI/media.**  
Pick **brand personality** → sets pacing, motion, sound:

| Personality | Pacing | Examples |
|-------------|--------|----------|
| playful | Super fast, bouncy | Duolingo, games |
| luxury | Slow, elegant holds | Watches, Aesop |
| instrument | Calm pulse, data rings | Oura, Whoop |
| devtools | Crisp medium-fast | Linear, Stripe |
| institution | Confident restraint | YC, finance |
| consumer | Rhythmic medium | Lifestyle apps |

Code: `showcase/src/utils/brandMotion.ts` · Utils: `getBrandMotion(personality)`

**Ship blocker:** fun brand cut like a watch ad, invented palette, or reusing gallery layout/beat map.

## Zero hardcode (mandatory — every film)

**Before scene code:** write `brand-read.json` + `design-variation.json` + `film-sketch.md` (product) or `world-sketch.md` (launch).

| Rule | Ship blocker |
|------|--------------|
| No magic numbers in JSX | Values must trace to JSON brief |
| No `ShowcaseProductWorld` / zone scroll | New `[Brand]Film.tsx` per product |
| No copied beat map | `beats[]` invented per brand in brief |
| No remotionskill palette on real brands | Extract from site only |
| `diffFromShowcase` ≥ 8, score ≥ 92 | Pre-flight exit 1 if fail |

```bash
cd showcase && node scripts/preflight-uniqueness.mjs projects/[name]
```

Load **`references/zero-hardcode.md`** — supreme mandate.

## Architectures — reference only, invent every time

**Launch 30s** — beat Motion.so craft, invent spatial design per brief.  
Reference: `LaunchMotionWorld.tsx` — study pacing, do not clone layout.

**Product 15–24s** — beat showcase quality, **radically different structure per brand**.  
Reference quality: stat motion OR kinetic subject in first 3s, real UI proof, music, human drift.  
Reference anti-pattern: `ShowcaseProductWorld.tsx` vertical zone scroll — **do not clone**.

**Bespoke example:** `OuraRingFilm.tsx` — Series cuts, radial pulse topology.

Load `unique-every-time.md` before every new film. `design-variation.json` required.

## Ship blockers (THE BEST)

0. No `brand-read.json` / `design-variation.json` / hardcoded gallery template
1. Half off frame / clipped content
2. Opacity slideshow between beats
3. Static beat >48f with no motion
4. No music on promo render
5. Mesh / glass / glow grid slop
6. Words-only beat (no stat, UI, video, or kinetic type)
7. Launch opens on browser chrome (hook must come first)
8. Shipped without frame QA at beat boundaries

Run **`really-good-bar.md`** 30-second test before delivery.

## Compact shadcn mode (only when user asks for shadcn)

When the user asks for shadcn, product UI, component videos, SaaS UI films, or a clean launch video,
default to compact shadcn composition:

- Type scale: small and product-real. Hero text in video should usually be 48-72px at 1080p, not
  100px+ unless it is the only subject. Website hero H1 should usually top out around 56px.
- Components: use recognizable shadcn primitives — Card, Button, Badge, Command, Tabs, Table,
  Dialog, Toast, Progress, Switch, Sidebar — with 8px radius, 1px borders, neutral tokens, and
  measured spacing.
- Layout: dense but calm. Prefer product surfaces, lists, settings panels, command palettes,
  tables, and status cards over giant marketing typography.
- Motion: frame-driven Remotion only. Small slides, tab changes, progress fills, row reveals,
  cursor/selection changes, and toast entrances. Avoid huge zooms, glow grids, glassmorphism,
  mesh gradients, and kinetic type unless the brief explicitly asks for spectacle.
- Output test: any random frame should look like a polished shadcn product screen that happens to
  be moving, not a generic startup ad.

## Default approach

```txt
One beat = one visual subject (stat / type / UI / video)
Motion = interpolate() + spring() sparingly
Structure = ZoneSnapViewport or Series — hard cuts, NOT opacity fades
Ship = frame QA → render with music → 30-second test (really-good-bar.md)
```

## Do not default to

- Flythrough at 4x+ scale (crops content)
- TransitionSeries opacity crossfades
- Cloning `ShowcaseProductWorld`, zone scroll, or stat-grid lockup
- Invented purple gradients / mesh / glass cards
- Magic numbers in JSX without JSON brief source

**Every film is bespoke.** Load `zero-hardcode.md` + `unique-every-time.md` — not optional.

```bash
cd showcase && npx remotion render LaunchTrailer out.mp4
```

## Optional depth (high-stakes client work)

- `director-playbook.md` · `creative-excellence.md` — 5-pass polish
- `pro-launch-corpus.md` · `corpus/motion-so.md` — steal sheets
- `design-invention.md` — deep spatial invention beyond brief minimum

## Legacy note

Older sections below reference flythrough 6x zoom, preflight score ≥92, and mandatory whip zooms.
**Ignore those for default work.** `the-best.md` is the current bar.

## Excellence mandate

**Quality is the product.** This skill is explicitly allowed to use more time, more passes, more
renders, and more tokens when the result becomes meaningfully better. Do not optimize for the
fastest acceptable output. Optimize for work a strong creative director would put in front of a
real client.

### Non-negotiables

- Run the full director playbook — see `references/director-playbook.md`.
- Complete **at least five implementation passes** (structure → motion/audio → polish → critique →
  obsessive fix) for any non-trivial video.
- Never ship after the first competent render.
- Load `references/creative-excellence.md` when scope is ambiguous or stakes are high.
- Treat opening frame, hero typography, final frame, and soundtrack as **hero deliverables** —
  they receive disproportionate revision time.

### What "best" means here

The video should feel like a **$10,000 studio deliverable** — human-directed, human-edited,
human-mixed — not an AI motion template. It should win a side-by-side comparison because of:

- specific story and copy that could only belong to this product;
- codebase-faithful brand execution;
- emotional arc with rests and peaks;
- music edited like a trailer, not looped wallpaper;
- sound elements that share one sonic world;
- animation with varied timing, holds, and editorial cuts — not uniform fade-ups;
- atmosphere and composition that feel art-directed;
- obsessive polish visible frame-by-frame.

**The AI test:** scrub 10 random frames and listen with eyes closed. If it could be any startup ad,
it is not done. Load `references/human-animation.md` and `references/premium-sound.md`.

## Required companion knowledge

Before implementing Remotion code:

- Use the official Remotion agent skills when available.
- Consult current Remotion documentation before relying on uncertain or version-sensitive APIs.
- Keep all `remotion` and `@remotion/*` package versions aligned.
- Use Remotion-native, frame-driven animation. Do not rely on browser-time CSS transitions or
  nondeterministic animation libraries.
- Use TypeScript unless the existing project clearly uses JavaScript.

This skill does not replace technical documentation. It governs the creative process and quality bar.

## Behavioral contract

### Do not begin by coding

Before writing scene code, perform the following:

1. Inspect the repository, existing compositions, assets, fonts, brand files, screenshots, copy,
   any product UI that already exists, and any existing brand theme (see Brand theme discovery).
2. Identify the objective, audience, platform, aspect ratio, duration, message, call to action, and
   brand personality.
3. Write a compact creative brief.
4. Select one visual direction and one motion language.
5. Create a timed beat sheet or storyboard — **default to Motion 4-beat structure** (load `references/motion-pipeline.md`).
6. **Study pro launch corpus** — pick **3+ Tier S/A** entries from `references/launch-video-database.md`; fill steal sheet from **deep analyses**.
7. **Assign a Layout Palette** — one named archetype per beat (load `references/layout-uniqueness.md`).
8. Define reusable design tokens and timing tokens.
9. Build one representative design frame before animating the entire video.
10. Map the emotional arc (load `references/emotional-arc.md`).
11. Draft and refine on-screen copy (load `references/copy-and-voice.md`).

If information is missing, make strong, tasteful assumptions and state them. Ask the user only when
a missing answer would materially change the concept, such as an unknown brand, required duration,
mandatory voiceover, or unavailable product assets.

### Never stop at “it renders”

A valid render is not the finish line. After implementation:

1. Render representative stills and a contact sheet.
2. Render a preview video.
3. Run all six review modes from `references/director-playbook.md`.
4. Score using the quality rubric with written evidence per category.
5. Fix every category below threshold — prioritize story, readability, hierarchy, audio.
6. Re-render and re-score.
7. Repeat until the elevated shipping threshold is met.
8. Run **pro blind test** (`references/pro-blind-test.md`) — fix until ≤1 failure.
9. Run one final obsessive pass on opening, ending, and weakest rubric category.

Document how many critique passes were completed in the delivery report.

### Preserve the user's project

- Reuse existing brand tokens and components where appropriate.
- Do not replace a strong existing design system with a generic one.
- Do not rewrite unrelated files.
- Do not delete assets unless clearly obsolete and safe to remove.
- Prefer targeted improvements over unnecessary architecture churn.

## Brand theme discovery

Before inventing a visual system, **search the codebase for an existing brand theme and adopt it by
default**. Only create a new palette, type system, or motion personality when the project has no
usable brand foundation, or when the user explicitly asks for a different direction.

### What to inspect

Search for and read, in order of authority:

1. **Explicit brand files** — `brand/`, `brandkit/`, style guides, logo packs, exported Figma tokens.
2. **Design token modules** — `tokens.ts`, `theme.ts`, `colors.ts`, `typography.ts`, `design-system.ts`,
   or similar under `src/design/`, `src/styles/`, `lib/`, or `theme/`.
3. **CSS and framework theme** — `globals.css`, `:root` variables, Tailwind `theme.extend`, shadcn
   theme config, Chakra/MUI theme objects, styled-components theme providers.
4. **Existing Remotion work** — prior compositions, shared `Frame` components, reused colors, fonts,
   spacing, and motion patterns already in the project.
5. **App UI** — real product screens, component libraries, marketing site styles, and screenshots that
   show the live brand.
6. **Static assets** — logos, wordmarks, icon sets, and approved imagery in `public/` or `assets/`.
7. **Audio identity** — existing music beds, sonic logos, VO samples, or sound libraries already in
   the repo.

### How to decide

- If a coherent theme exists, **use it**. Map discovered values into the video's design tokens.
- If multiple themes exist, prefer the one tied to the product surface being shown, then marketing,
  then the Remotion project itself.
- If the theme is partial, extend it conservatively. Fill gaps using the same hue family, type
  personality, radius, shadow logic, and density — do not import a unrelated aesthetic.
- If the user gives explicit brand direction, **that overrides** the codebase theme.
- If the user gives vague direction, combine their tone with the discovered theme rather than replacing it.
- State what was found, what was adopted, and what was invented in the creative brief.

### Brand adoption checklist

```md
Brand source:
- Primary colors:
- Secondary / accent colors:
- Background treatment:
- Display font:
- Body font:
- Corner radius / shape language:
- Existing components to reuse:
- Logo usage rules:
- Sonic assets found:
- Deviations from codebase theme (and why):
```

## Creative brief

Before implementation, produce a brief in this form:

```md
## Creative brief

- Objective:
- Audience:
- Core message:
- Desired viewer action:
- Platform:
- Aspect ratio:
- Duration:
- Tone:
- Brand traits:
- Brand source: (codebase / user-specified / hybrid)
- Available assets:
- Audio approach:
- Music direction:
- Visual direction:
- Motion language:
- Primary constraint:
- Assumptions:
```

Keep the brief short enough to guide decisions. It is not a strategy essay.

## Concept selection

Generate up to three concise concepts internally, then choose the strongest one. Do not blend several
unrelated styles into a single video.

A concept should define:

- the central visual idea;
- the narrative arc;
- the dominant composition style;
- the role of typography;
- the role of product footage, UI, illustration, data, or photography;
- the motion language;
- the emotional progression;
- the final memorable image.

Good concept examples:

- A product interface unfolds as a precise spatial system, with the camera moving through one
  continuous environment.
- A bold editorial typographic film progressively turns a problem statement into a simple promise.
- A data story begins with noise, organizes itself into a clear pattern, and ends on one decisive
  metric.
- A launch trailer treats the product as a hero object, revealing capabilities through controlled,
  cinematic close-ups.

Weak concept examples:

- “Use cool transitions.”
- “Add gradients, particles, and glass cards.”
- “Make every item bounce in.”
- “Use a different animation for each scene.”

## Story before styling

Every scene must advance the story. Remove scenes that repeat information or exist only to show an
effect.

Use one of these common structures:

### Product launch

1. Hook or tension
2. Product reveal
3. Core capability
4. Proof or differentiation
5. Payoff
6. Brand and call to action

### Explainer

1. Problem
2. Why current approaches fail
3. New model or mechanism
4. How it works
5. Outcome
6. Next step

### Social ad

1. Pattern interrupt in the first second
2. Immediate benefit
3. Fast proof
4. Product or brand reveal
5. Clear action

### Data story

1. Question
2. Context
3. Change over time
4. Important comparison
5. Insight
6. Implication

### Brand film

1. Emotional premise
2. Visual world
3. Escalation
4. Brand belief
5. Signature ending

For detailed timing templates, load `references/story-templates.md`.

## Beat sheet

Create a frame-accurate or time-accurate beat sheet before full implementation.

Example:

```md
| Time | Beat | Visual | Copy | Motion | Audio |
|---|---|---|---|---|---|
| 0.0–1.2s | Hook | Empty field interrupted by one bold word | “Work changed.” | Hard reveal, slight scale settle | Impact |
| 1.2–3.5s | Tension | Fragmented tasks accumulate | “Your tools did not.” | Controlled stacking | Rhythmic ticks |
| 3.5–6.0s | Reveal | Product UI resolves the fragments | Product name | Camera push and mask reveal | Music opens |
```

A beat is a meaningful unit of communication, not every individual animation.

## Visual direction

Choose one dominant direction:

- **Editorial minimal** — strong typography, disciplined grid, limited palette, precise motion.
- **Kinetic type** — language is the main visual material; timing and semantic emphasis drive motion.
- **Interface cinematic** — product UI is treated like a physical world with camera, depth, focus,
  and deliberate reveals.
- **Data-forward** — charts and numbers form the visual narrative; one insight dominates each scene.
- **Spatial graphic** — planes, cards, shapes, and type inhabit a coherent 2.5D or 3D space.
- **Illustrative** — custom vectors or characters explain ideas through metaphor.
- **Collage** — photography, texture, paper, cutouts, and typography create an editorial rhythm.
- **Cinematic brand** — fewer elements, strong lighting, slower reveals, premium pacing.
- **Playful system** — lively color and elastic motion, while retaining alignment and hierarchy.

Use a secondary influence only as an accent. For example, “editorial minimal with subtle spatial
depth,” not “editorial, glassmorphism, retro, cyberpunk, 3D, and collage.”

## Design system

Create design tokens before building many scenes.

At minimum define:

```ts
export const COLORS = {
  background: "#...",
  foreground: "#...",
  muted: "#...",
  accent: "#...",
  accentAlt: "#...",
};

export const TYPE = {
  display: "...",
  body: "...",
  mono: "...",
};

export const SPACE = {
  xs: 8,
  sm: 16,
  md: 32,
  lg: 64,
  xl: 96,
  frameX: 120,
  frameY: 96,
};

export const RADIUS = {
  sm: 12,
  md: 24,
  lg: 40,
};

export const SHADOW = {
  soft: "...",
  elevated: "...",
};

export const TIMING = {
  micro: 6,
  fast: 10,
  normal: 16,
  slow: 24,
  scene: 90,
};
```

Adapt values to the composition size and style. Do not use tokens merely to satisfy a pattern; use
them to enforce consistency.

## Composition and layout

### Layout ingenuity — every beat is a different shape

The #1 template tell is recycling the same three layouts: centered headline, centered browser mock,
centered logo. **Load `references/layout-uniqueness.md` before scene code.**

Rules:

- Write a **Layout Palette** in the creative brief — named archetype per beat.
- Minimum **5 distinct archetypes** in 15s+; **7** in 18s+ launch.
- Same centered `EmphasisBeat` stack **≤ 2 times** per video.
- Each new project changes open shape, UI frame (browser / phone / doc / timeline), metric
  presentation, and end treatment from the last video.
- Build **one component per archetype** — do not parameterize one layout into everything.

Archetype examples: `edge-manifesto`, `split-contrast`, `ui-inset-right`, `corner-chips`,
`terminal-chrome`, `mobile-device`, `doc-split`, `timeline-rail`, `rail-stats`, `diagonal-band`.

### Establish hierarchy

Each frame should have one primary focal point, one supporting layer, and optional tertiary detail.

Ask:

- What should the viewer see first?
- What should they understand second?
- What can disappear without harming the message?

If everything is emphasized, nothing is emphasized.

### Use a real grid

- Align elements to shared edges and baselines.
- Use consistent frame margins.
- Use deliberate columns.
- Keep spacing intervals from a small scale.
- Avoid arbitrary `top`, `left`, and `margin` values that do not relate to the system.
- Optical alignment may override mathematical centering when needed.

### Respect safe areas

Keep essential copy, logos, and controls away from platform crop zones and device UI overlays.
Vertical social videos need especially generous top and bottom protection.

### Avoid accidental emptiness

Negative space is useful only when it creates focus or tension. Empty space caused by undersized
elements or timid composition looks unfinished.

### Avoid accidental crowding

Do not fill every area. Group related information and leave meaningful separation between groups.

For detailed sizing and aspect-ratio guidance, load `references/design-system.md`.

## Typography

Typography is often the highest-leverage design decision.

### Rules

- Use no more than two font families unless the concept specifically requires more.
- Use a controlled set of weights.
- Load fonts explicitly and verify they render before measuring text.
- Use display type for display purposes and body type for reading.
- Prefer purposeful line breaks over automatic wrapping.
- Keep line lengths readable.
- Use tracking and line height intentionally.
- Use tabular numerals for changing metrics when available.
- Do not use tiny labels as decoration.
- Do not place long paragraphs in motion graphics.
- Do not animate every letter independently without a semantic reason.
- Do not use type effects that reduce legibility.

### Semantic motion

The movement of words should reinforce meaning:

- “expand” may widen or open;
- “fall” may descend;
- “fragment” may split;
- “connect” may converge;
- “fast” may accelerate;
- “quiet” may enter softly with more space.

Do not apply random per-word effects.

### Default type scale

For a 1920×1080 composition, a reasonable starting range is:

- Hero display: 120–220 px
- Section headline: 72–120 px
- Supporting copy: 36–56 px
- Labels: 24–32 px

These are starting points, not hard rules. Vertical video often needs larger text relative to width.

## Color

Use color to create hierarchy and meaning.

- Start with a small palette.
- Reserve the accent color for important moments.
- Check contrast on every frame.
- Avoid using several highly saturated colors at equal strength.
- Avoid random gradients.
- Avoid default purple-blue “AI” gradients unless the brand or concept truly calls for them.
- If using a gradient, define its role: atmosphere, depth, energy, or focus.
- Ensure charts and status colors remain distinguishable.
- Test frames in grayscale mentally or literally; hierarchy should not depend on color alone.

## Imagery and assets

Use the strongest available source material.

Priority order:

1. Real brand assets
2. Real product UI or screenshots
3. Custom vector graphics
4. Purposeful photography or footage
5. Carefully generated or sourced supporting imagery
6. Generic placeholders only during early layout work

Never ship with:

- random emoji as icons;
- inconsistent icon families;
- low-resolution screenshots;
- stretched images;
- visible placeholder text;
- generic fake product UI when the real interface exists;
- unlicensed assets;
- watermarked footage.

When a logo is provided, respect its clear space, proportions, and approved color treatment.

## Motion language

Motion must behave as one coherent system.

Define:

- dominant movement direction;
- preferred easing family;
- typical entrance duration;
- typical exit duration;
- stagger interval;
- depth behavior;
- camera behavior;
- whether motion is restrained, elastic, mechanical, organic, or cinematic.

Example:

```md
Motion language:
- Precise and editorial
- Mostly horizontal movement
- Fast 8–12 frame entrances
- 2–4 frame stagger
- Smooth deceleration
- No bounce
- Rare 3% scale overshoot for hero moments only
- Scene changes use shared-element continuity rather than full-screen transitions
```

### Motion principles

1. **Purpose** — motion should reveal, connect, explain, emphasize, or transition.
2. **Continuity** — preserve spatial relationships when moving between scenes.
3. **Hierarchy** — important elements move first or receive the strongest motion.
4. **Rhythm** — vary action and rest.
5. **Weight** — large objects should generally feel heavier than small objects.
6. **Anticipation** — use sparingly to prepare important actions.
7. **Follow-through** — settle complex motion cleanly.
8. **Restraint** — not every property should animate.
9. **Readability** — an element must remain on screen long enough to understand.
10. **Consistency** — similar actions should move similarly.

### Timing at 30 fps

Useful starting ranges:

- Micro feedback: 3–6 frames
- Small UI entrance: 6–12 frames
- Standard element entrance: 10–18 frames
- Hero reveal: 18–30 frames
- Scene transition: 12–24 frames
- Reading hold: depends on copy, usually at least 30–75 frames
- Stagger: 2–5 frames
- Deliberate cinematic move: 30–90 frames

Do not turn these into rigid formulas. The idea, audio, and visual weight should govern timing.

### Easing

- Prefer art-directed interpolation for precise motion.
- Use springs when physical settling, elasticity, or interactive UI behavior is appropriate.
- Do not use bounce simply to make a scene feel “animated.”
- Avoid the same easing on every property.
- Entrances often decelerate.
- Exits often accelerate.
- Camera moves should usually be smoother and slower than object-level motion.
- Clamp interpolations when values should not overshoot.

### Stagger

Stagger communicates hierarchy and grouping.

- Stagger related items in reading order.
- Keep intervals consistent.
- Do not stagger large lists so slowly that the video stalls.
- Do not stagger every letter unless the typography concept requires it.
- Consider grouped waves instead of one-by-one entrances.

For implementation patterns, load `references/remotion-patterns.md`.

## Transitions and editing

A transition is not decoration. It connects two ideas.

Prefer, in order:

1. Shared-element transformation
2. Match cut
3. Camera continuation
4. Mask or crop reveal motivated by scene content
5. Graphic wipe using an existing shape
6. Simple cut
7. Simple fade
8. Stylized transition only when the concept earns it

Do not place a conspicuous transition between every scene. Hard cuts are often more confident.

Maintain screen direction unless a deliberate reversal creates meaning.

Use visual callbacks. An element introduced early can transform into a later element, creating
cohesion and memorability.

## Camera and depth

Use camera movement only when the visual world supports it.

- Establish a coherent coordinate system.
- Keep perspective consistent.
- Separate foreground, midground, and background.
- Use parallax subtly.
- Use depth of field only when technically reliable and visually justified.
- Avoid constant zooming.
- Avoid combining camera motion with strong object motion unless the viewer can still track the focal point.
- End camera moves cleanly; drifting creates an unfinished feeling.

For interface videos, shallow perspective and controlled zoom can create depth without distorting the UI.

## Product and UI videos

When a real product exists:

1. Inspect the actual interface **and marketing site** (load `references/product-site-fidelity.md`).
2. Reuse or faithfully recreate its layout, typography, color, and components.
3. Identify the one workflow that proves the message.
4. Remove irrelevant interface chrome.
5. Direct attention with crop, focus, highlight, cursor, or camera movement.
6. Preserve realistic interaction timing.
7. Keep text readable.
8. Never fake capabilities the product does not have.

A product video should show cause and effect:

- user action;
- system response;
- resulting benefit.

Do not merely pan across static screenshots.

## Kinetic typography

- Start from the spoken or written cadence.
- Mark emphasis words.
- Create visual phrases, not a stream of isolated words.
- Keep line breaks semantic.
- Alternate density and openness.
- Use scale changes sparingly.
- Let important words hold.
- Keep enough context on screen for comprehension.
- Align motion with phonemes or beats when audio exists.
- Use text as shape only when legibility remains intact.

## Data visualization

Animate the insight, not merely the chart.

- Establish context before showing change.
- Use direct labels where possible.
- Highlight one comparison at a time.
- Keep axes stable unless a rescale is explicitly communicated.
- Avoid misleading ranges.
- Animate values and geometry together.
- Hold the final state long enough to read.
- Use number formatting consistently.
- Do not animate decorative chart elements more strongly than the data.
- Prefer simpler charts over impressive but unclear ones.

## Audio and sound design

Audio is not decoration added at the end. It is half the experience. A video with excellent visuals
and weak audio will feel amateur. Treat music, sound design, and mix with the same intention as
typography and motion.

### Standard

The soundtrack should feel **designed**, not **assembled from defaults**. The viewer should sense
mood, pacing, and quality — not notification sounds, cheap beeps, or stock "corporate upbeat" filler.

### Music direction

Choose music that supports the story arc and brand personality:

- **Emotional fit** — the track should match the video's tension, release, and ending. A launch film
  needs lift; a brand film may need space; a social ad may need immediate energy.
- **Structural fit** — prefer music with clear sections, builds, drops, or phrase changes that can
  anchor scene transitions.
- **Production quality** — use real instrumentation, texture, and mix depth. Avoid thin stock loops,
  generic ukulele corporate tracks, and obviously AI-generated muzak unless the concept intentionally
  calls for it.
- **Brand alignment** — if the codebase or brand kit includes music references, sonic logos, or prior
  campaign audio, start there. Match tempo, brightness, and genre to the existing identity.
- **Platform fit** — short social cuts often need faster entry; longer explainers can breathe.

Edit picture to music, not music to picture:

- Cut or transition on phrase boundaries, downbeats, or structural changes when possible.
- Let important visual beats land on musical accents — not every beat, only the meaningful ones.
- Use silence or stripped-back musical moments for emphasis.
- Do not let the track run longer than the story needs. End cleanly.

### Sound design

Sound effects should feel **cinematic and intentional**, not like a UI demo.

**Use sound design for:**

- hero reveals and product introductions;
- scene transitions with narrative weight;
- data locks, completions, and proof moments;
- subtle atmosphere and depth under quiet scenes;
- one or two memorable sonic signatures that match the brand.

**Prefer:**

- designed whooshes, tonal impacts, soft thuds, filtered risers, room tone, tasteful foley, and
  short stingers that share the music's key and mood;
- varied timbre — airy, warm, metallic, organic — chosen to match the visual world;
- restraint. One strong sound per beat is better than five weak ones.

**Do not default to:**

- notification beeps, message pops, keyboard clicks, or app UI sounds on every element;
- the same generic swoosh on every transition;
- cartoon boings, laser zaps, or game sounds unless the concept is explicitly playful;
- royalty-free "impact" packs used without editing or variation;
- placing a sound on every animated property.

If the project already contains sound assets, inspect them first. Reuse or adapt before sourcing new
material. Keep all audio licensed and production-safe.

### Voiceover

- Build the beat sheet from the final or near-final voiceover.
- Leave breathing room.
- Do not cover every silence with movement or sound.
- Match visual emphasis to spoken emphasis.
- Keep on-screen copy shorter than the narration unless the text is the primary content.
- Record or source VO that matches brand tone — not generic announcer voice by default.

### Mix and master mindset

- Keep voice intelligible above all else.
- Duck music smoothly beneath speech.
- Balance music, designed accents, and VO so nothing masks the message.
- Avoid clipping, harsh highs, and muddy low-end buildup.
- Check the beginning and ending for abrupt audio cuts.
- Use short fades and automation where needed.
- Test with headphones and on a laptop speaker.
- Watch once with eyes closed. If the audio alone feels cheap, thin, or annoying, revise before ship.

### Audio workflow

1. Define the sonic mood in the creative brief before implementation.
2. Reuse existing project audio when present.
3. Select or source music that fits brand, pacing, and duration.
4. Rough-cut visuals to the music structure.
5. Add designed accents only at narrative peaks.
6. Mix, then re-watch the full preview with sound as the primary focus.

## Captions

- Use captions when the platform, accessibility goal, or viewing context calls for them.
- Keep captions within safe zones.
- Use no more than two lines in most cases.
- Break lines by meaning, not arbitrary width.
- Maintain strong contrast.
- Avoid covering critical interface elements.
- Highlight words only when the highlighting supports comprehension.
- Keep caption motion calmer than hero typography.
- Verify synchronization at normal speed.

## Remotion implementation rules

### Determinism

All visual state must be derived from:

- frame;
- fps;
- props;
- deterministic data.

Do not use:

- `Date.now()` for visual timing;
- unseeded randomness;
- CSS transitions dependent on wall-clock time;
- requestAnimationFrame-driven animation;
- asynchronous state that is not properly delayed before render.

### Preferred primitives

Use current, documented Remotion patterns such as:

- `useCurrentFrame()`
- `useVideoConfig()`
- `interpolate()`
- `spring()` when physically appropriate
- `<Sequence>`
- `<Series>`
- `<AbsoluteFill>`
- `<Composition>`
- `staticFile()`
- current media components recommended by Remotion
- `@remotion/transitions` when a real transition is needed
- `calculateMetadata` for dynamic composition metadata when appropriate

Confirm current API names and package guidance before implementation.

### Architecture

A good project may use:

```txt
src/
  Root.tsx
  compositions/
    LaunchFilm/
      index.tsx
      scenes/
      components/
      data.ts
  design/
    tokens.ts
    typography.ts
  motion/
    easing.ts
    timing.ts
    transitions.tsx
  components/
    Frame.tsx
    TextReveal.tsx
    Metric.tsx
    DeviceMockup.tsx
  assets/
```

Do not over-engineer a ten-second video. Extract components when they improve consistency,
readability, reuse, or iteration speed.

### Scene boundaries

Each scene should:

- have a clear purpose;
- know its local timing;
- avoid depending unnecessarily on the entire composition frame;
- expose meaningful props;
- cleanly enter and exit;
- remain understandable in a representative still.

### Frame-local timing

When inside a sequence, use the frame local to that sequence or explicitly derive local time. Avoid
scattering global frame offsets throughout style declarations.

### Animation helpers

Create helpers for repeated timing and easing, but keep important motion readable in context. Avoid
hiding all animation logic behind abstract factories.

### Fonts

- Load fonts in a central module.
- Use local fonts when brand assets are provided.
- Verify every required weight.
- Wait for fonts before text measurement or render.
- Avoid layout shifts caused by fallback fonts.

### Images and video

- Use `staticFile()` for local public assets.
- Preserve aspect ratio.
- Use deliberate crop behavior.
- Preload or delay render when required by current APIs.
- Avoid decoding unnecessarily large assets for small display sizes.
- Confirm media duration and dimensions.
- Trim footage intentionally.

### Dynamic duration

Use dynamic metadata when duration depends on data, narration, captions, or media. Do not hardcode a
duration that cuts off content.

## Responsive composition variants

Do not scale a landscape layout uniformly into vertical.

For each required aspect ratio:

- recompose hierarchy;
- adjust type scale;
- change line breaks;
- revise camera framing;
- simplify dense layouts;
- move captions;
- respect platform-safe areas;
- reconsider scene duration if reading behavior changes.

A good vertical version may use the same story but a different composition.

## Default assumptions for vague requests

When the user gives little direction, use these defaults unless context suggests otherwise:

- 30 fps
- 1920×1080 for general product or brand video
- 1080×1920 for reels, shorts, or TikTok
- 12–18 seconds for a short promotional video (launch/trailer default: 15–18s, 8+ beats)
- music bed required for promos — designed, edited to story; not optional
- editorial-fast pacing with varied scene lengths — not uniform slow holds
- visual direction from discovered brand tokens (`brand/BRAND.md`, theme files)
- fonts and colors from codebase — do not invent random palettes
- a clear final call to action
- no generic AI gradients, floating orbs, or random glass cards

State these assumptions before implementation.

## Anti-AI craft standard

AI motion graphics are recognizable. Human studio work is recognizable too — for opposite reasons.
Before every critique pass, run the AI tell checklist in `references/human-animation.md`.

### Motion — never default to template behavior

- Do not give every element the same fade-up, spring, and duration.
- Do not animate on every beat — animate on **meaning**.
- Use hard cuts, holds, and shared-element transitions as primary tools.
- Split property timing so opacity, position, and scale do not share one curve.
- Let heavy elements move slower; let the frame rest after major beats.
- One overshoot moment per 15 seconds — usually zero.
- UI interactions must feel physically timed, not instant.

### Sound — never default to stock filler

- Write a sonic brief before choosing music (see `references/premium-sound.md`).
- Edit the track to the story — phrase cuts, arrangement contrast, clean resolve.
- Build a palette of 4–6 designed sounds, reused with variation.
- Tune impacts to the music's key. No notification beeps as a language.
- Use silence as a designed beat. Dynamic range is professionalism.

### The human test

Ask honestly:

- Would a senior motion designer at a top studio approve this timing?
- Would a music supervisor cringe at the track or SFX choices?
- Does muting the video still leave a coherent emotional path?
- Does closing your eyes reveal cheap stock audio?
- Could this screenshot be mistaken for a Canva template?

If yes to any, revise.

## Creative arsenal

The director has a full toolkit of animation styles, music archetypes, video formats, and craft
modules. **Select one primary approach per video** — do not blend unrelated styles.

Load from the arsenal when scoping:

| Need | Reference |
|---|---|
| Pick animation style | `references/animation-arsenal.md` |
| Pick music direction | `references/music-arsenal.md` |
| Pick format/duration | `references/video-formats.md` |
| Human motion craft | `references/human-animation.md` |
| Fast-paced promos | `references/fast-paced-output.md` |
| Layout uniqueness | `references/layout-uniqueness.md` |
| Product site fidelity | `references/product-site-fidelity.md` |
| **Remotion-first (start here)** | `references/remotion-first.md` |
| Invention engine (optional) | `references/invention-engine.md` |
| Director oath (optional) | `references/director-oath.md` |
| Anti-template manifesto | `references/anti-template-manifesto.md` |
| World sketch (ASCII) | `references/world-sketch.md` |
| Adversarial review | `references/adversarial-review.md` |
| Really good bar | `references/really-good-bar.md` |
| Creative roulette (12 axes) | `references/creative-roulette.md` |
| Spatial vocabulary | `references/spatial-vocabulary.md` |
| Unique every time (start here) | `references/unique-every-time.md` |
| Design invention | `references/design-invention.md` |
| Launch film playbook | `references/launch-film-playbook.md` |
| Launch video database | `references/launch-video-database.md` |
| Pro launch corpus | `references/pro-launch-corpus.md` |
| Motion pipeline (launch films) | `references/motion-pipeline.md` |
| Cracked director (elite bar) | `references/cracked-director.md` |
| Anti-slideshow (real films) | `references/anti-slideshow.md` |
| Launch brief template | `references/launch-brief-template.md` |
| Pro vs AI blind test | `references/pro-blind-test.md` |
| Premium sound craft | `references/premium-sound.md` |
| Full session flow | `references/director-playbook.md` |

Website catalog: see repository `website/` and `brand/BRAND.md`

### Quick archetype picker

| User says | Start with |
|---|---|
| launch / release / trailer | **`launch-film-playbook.md`** + flythrough world + cinematic score |
| demo / UI / product | Interface cinematic + tech pulse or minimal electronic |
| explainer / how it works | Explainer sequence + neo-classical or minimal electronic |
| TikTok / reel / short | Social snackable + percussive editorial |
| brand / manifesto | Brand film or editorial kinetic type + ambient/neo-classical |
| metrics / data / chart | Data story + minimal electronic |
| logo / sting / bumper | Logo sting + single tuned impact |

## Anti-patterns

Do not ship any of the following unless specifically justified by the concept:

- default purple-blue gradient backgrounds;
- floating blurred circles;
- glass cards added without brand relevance;
- every element fading upward;
- identical spring animation on all objects;
- constant zoom;
- endless particle fields;
- random sparkles;
- emoji used as final icons;
- several unrelated illustration styles;
- centered composition in every scene;
- same layout archetype repeated 3+ times in one video;
- browser mock + centered type as the only scene types;
- too many rounded cards;
- excessive drop shadows;
- tiny decorative text;
- long paragraphs;
- generic fake dashboards;
- meaningless charts;
- hard-to-read code screenshots;
- transitions between every scene;
- motion that never pauses;
- three or more competing focal points;
- inconsistent corner radii;
- inconsistent shadow direction;
- arbitrary color changes;
- large logos used as filler;
- stock phrases such as “Revolutionize your workflow” when stronger copy is available;
- a final frame that feels like a template rather than a conclusion;
- notification beeps, UI pops, or keyboard clicks as the main sound language;
- generic stock music that fights the brand or feels like hold music;
- a swoosh or impact on every transition;
- audio that only works with visuals and falls apart when listened to alone;
- every element using identical spring, duration, or fade-up entrance;
- animating on every musical 16th note;
- particle fields, floating orbs, or glass cards as a substitute for ideas;
- motion that never holds still;
- timing so uniform it feels algorithmic.

## Implementation workflow

### Pass 1: Discovery

Inspect:

- repository structure;
- current Remotion version;
- package manager;
- compositions;
- brand files and theme tokens (CSS variables, Tailwind theme, design token modules);
- fonts;
- screenshots and live product UI;
- copy;
- existing music, VO, and sound assets;
- video;
- existing UI components;
- output requirements.

Adopt the codebase brand theme unless the user specifies otherwise. Document the brand source in the
creative brief.

Produce the creative brief.

### Pass 2: Story

- Write the narrative in one sentence.
- Create the beat sheet.
- Remove redundant beats.
- Estimate reading time.
- Confirm the ending.

### Pass 3: Art direction

- Confirm the adopted brand theme from codebase discovery.
- Choose the visual direction within that theme unless the user overrode it.
- Define palette, typography, spacing, shape, texture, and imagery from discovered tokens where possible.
- Define atmosphere and light logic (load `references/atmosphere-and-light.md`).
- Define motion language.
- Define music and sound direction.
- Create one representative design frame.
- Inspect it at actual output size.

### Pass 4: Structural build

**Launch / trailer / promo:** load `references/launch-film-playbook.md` — build ONE flythrough
world with spatial zones. Skip TransitionSeries scene stacks.

**Other formats:** load `references/layout-uniqueness.md`.

- Register the composition.
- Implement zones in a single tall world (launch) or scene boundaries (other formats).
- Add layout without detailed animation.
- Confirm all content fits.
- Confirm total duration.

### Pass 5: Motion

Load `references/human-animation.md` and `references/launch-film-playbook.md` (launch films).

Load `references/fast-paced-output.md` for launch, trailer, or promo work.

**Launch films:**

- Implement `FlythroughViewport` with 8+ camera keyframes and 2+ whip zooms.
- Angled typography in scattered planes — not centered fade-up stacks.
- Browser mocks with 3D tilt; interior scroll linked to camera frames.
- **No** opacity crossfade between full-screen beats.
- **No** `TransitionSeries` as primary structure.
- Micro-drift on every frame via `useFlythrough`.

**Other formats:**

- Animate primary hierarchy — varied durations by weight.
- Hard cuts and shared-element transitions over default tweens.
- Split property timing (opacity, position, scale on different curves).
- `@remotion/transitions` only where multi-scene structure is appropriate (not launch films).

- Run the AI tell checklist before proceeding.

### Pass 6: Audio

Load `references/premium-sound.md` before this pass.

- Write the sonic brief.
- Reuse existing project music or sonic assets when available.
- Select music with arrangement change — not loop wallpaper.
- Map video beats to musical phrases; cut on downbeats.
- Build a 4–6 element sonic palette in the music's tonal world.
- Add designed accents only at narrative peaks — never per-element beeps.
- Use silence or stripped arrangement before hero reveals.
- Add voiceover if required.
- Mix with proper hierarchy: VO > SFX > music > atmosphere.
- Duck music smoothly under speech.
- Verify musical resolve at the end.
- Run eyes-closed and cheap-sound profile tests.

### Pass 7: Polish

- Refine easing.
- Fix line breaks.
- Correct optical alignment.
- Standardize spacing.
- Improve transitions.
- Add subtle texture or lighting only if useful.
- Hold important frames longer where needed.

### Pass 8: Quality control

- Render stills.
- Render preview.
- Inspect at full size.
- Inspect at phone size when relevant.
- Score the rubric.
- Fix every score below threshold.
- Render final output.

## Mandatory preview and critique loop

At minimum inspect:

- opening frame;
- first hook frame;
- each scene's settled frame;
- each transition midpoint;
- final frame.

Create a contact sheet when practical.

Watch the preview:

1. once with sound;
2. once muted;
3. once at reduced display size;
4. once while focusing only on text;
5. once while focusing only on motion continuity.

Do not rely only on scrubbing inside the editor.

## Quality rubric

Score each category from 1 to 5.

| Category | 1 | 3 | 5 |
|---|---|---|---|
| Story clarity | Confusing | Understandable | Immediate and compelling |
| Visual hierarchy | No focal point | Mostly clear | Effortless |
| Typography | Generic or weak | Competent | Distinctive and refined |
| Composition | Accidental | Balanced | Art-directed |
| Brand cohesion | Unrelated | Mostly aligned | Unmistakably on-brand |
| Motion quality | Random or rough | Functional | Purposeful and elegant |
| Pacing | Rushed or slow | Acceptable | Rhythmic and confident |
| Transitions | Distracting | Serviceable | Invisible or memorable for the right reason |
| Audio integration | Detached | Synchronized | Structurally integrated and emotionally convincing |
| Polish | Visible flaws | Minor issues | Ship-ready |
| Distinctiveness | Template-like | Some personality | Memorable and unmistakably human-directed |
| Human craft | AI-template tells | Mostly natural | Varied timing, rests, editorial cuts, no stock feel |
| Platform fit | Poorly adapted | Works | Native to the format |

Shipping threshold:

- no category below 4;
- average score at least 4.3;
- story clarity, hierarchy, typography, motion, pacing, polish, distinctiveness, human craft, and audio
  integration must each be at least 4;
- opening frame and final frame must each score at least 4 in composition and hierarchy.

If threshold is not met, run another revision pass. Do not lower the bar to ship faster.

Load `references/qa-rubric.md` for detailed failure modes and fixes.

## Self-critique questions

Before calling the work finished, answer:

- Can the core message be understood with sound off?
- Is the first second visually decisive?
- Does every scene earn its duration?
- Is there one clear focal point in each frame?
- Are any elements too small?
- Are line breaks intentional?
- Does motion reinforce meaning?
- Are there moments of rest?
- Does the video feel like one system?
- Is any effect present only because it was easy to code?
- Would removing an element improve the frame?
- Does the final frame feel conclusive?
- Does the result look specific to this product or brand?
- Does the audio feel designed and premium, or cheap and stock?
- Would the soundtrack work if you listened with your eyes closed?
- Does the motion have holds, variation, and editorial confidence — or uniform AI fade-ups?
- Would a $10k studio motion designer approve this timing and mix?
- Is the output better than the first competent implementation?

If any answer reveals a weakness, revise before final delivery.

## Delivery contract

When finished, report:

```md
## Delivered

- Concept:
- Composition:
- Format:
- Duration:
- Critique passes completed:
- Rubric average:
- Weakest category improved:
- Files created or changed:
- Assets used:
- Preview:
- Final render:
- Render command:
- Important assumptions:
- Known limitations:
```

Do not describe the result as “professional,” “cinematic,” or “designer-level” unless the actual
quality-control loop was completed.

## Reference loading

**Always load first:** `references/the-best.md`

Then by task:

- `references/beat-motion.md` — 30s launch, beat Motion.so
- `references/showcase-caliber.md` — 18s product, beat Remotion showcase
- `references/anti-slop.md` · `references/remotion-first.md` — taste + code
- `references/really-good-bar.md` — 30-second test before ship
- `references/music-arsenal.md` — 10 music archetypes, sound elements, energy arcs
- `references/video-formats.md` — durations, safe areas, beat budgets per format
- `references/human-animation.md` — anti-AI motion, timing, easing, holds, editorial cuts
- `references/fast-paced-output.md` — anti-slideshow pacing, emphasis hits, ship blockers
- `references/layout-uniqueness.md` — layout archetype catalog, Layout Palette, anti-template mandate
- `references/product-site-fidelity.md` — marketing site recreation for gallery and product films
- `references/motion-pipeline.md` — Motion.so workflow: Research → Plan → Build → Edit; 4-beat storyboard
- `references/pro-launch-corpus.md` — analyzed pro launch database + steal sheet workflow
- `references/pro-blind-test.md` — 12-point human vs AI ship gate
- `references/corpus/` — per-reference analyses (Linear, Stripe, Vercel, Arc, Apple, …)
- `references/premium-sound.md` — sonic brief, music editing, palette, mix, silence
- `references/director-playbook.md` — full session phases, gates, scene cards, review protocol
- `references/creative-excellence.md` — quality bar, revision depth, excellence veto
- `references/emotional-arc.md` — viewer feeling, density, sound-synced emotion
- `references/copy-and-voice.md` — on-screen copy, VO, captions
- `references/atmosphere-and-light.md` — depth, texture, grading, UI atmosphere
- `references/design-system.md` — layout, typography, color, aspect ratio, and visual systems
- `references/motion-language.md` — timing, easing, choreography, transitions, camera, and rhythm
- `references/story-templates.md` — duration-specific narrative and beat templates
- `references/remotion-patterns.md` — implementation architecture and animation patterns
- `references/qa-rubric.md` — visual QA, scoring, common failures, and revision strategies

Brand theme discovery and audio direction are defined in this file. Start with the director playbook
for non-trivial work.
