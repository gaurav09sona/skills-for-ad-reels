# Layout Uniqueness — anti-template mandate

Load **`references/design-invention.md`** for flythrough launch films — unique Spatial World Map
required. Load this reference **before** writing scene code on every video.

## The failure mode

Most AI-generated Remotion videos recycle **3 layouts**:

1. Centered headline + subline (`EmphasisBeat`)
2. Centered dashboard card (`UICard` / browser mock)
3. Centered logo lockup

Cut between them with transitions → looks like the same film with different copy. **Users recognize the template immediately.**

## The rule

**Every beat gets a distinct layout archetype.** No archetype may appear more than **once** per video unless the story explicitly calls for a callback (e.g. final logo echoes open — different treatment required).

Before coding, fill a **Layout Palette** in the creative brief:

```md
| Beat | Layout archetype | Why this shape |
|------|------------------|----------------|
| 01   | logo-impact      | cold open |
| 02   | edge-manifesto   | editorial hook — not center |
| 03   | split-contrast   | problem as comparison |
| 04   | ui-inset-right   | product proof |
| 05   | corner-chips     | features orbit negative space |
| 06   | terminal-chrome  | install / dev audience |
| 07   | rail-stats       | metrics in lower third |
| 08   | diagonal-band    | CTA on angled plane |
| 09   | lockup-minimal   | resolve |
```

Minimum **5 distinct archetypes** in a 15s+ piece. Minimum **7** in an 18s+ launch.

## Layout archetype catalog

Use this menu — **pick different entries each project**. Do not default to the top three every time.

| Archetype | Composition | Use when |
|-----------|-------------|----------|
| `logo-impact` | Center slam, flash | Cold open only |
| `edge-manifesto` | Type flush left, 60% empty right | Opinion, hook, manifesto |
| `edge-manifesto-right` | Type flush right | Variation — alternate projects |
| `split-contrast` | 50/50 vertical — bad vs good | Problem/solution |
| `split-feature` | 40/60 — copy left, UI right | Product proof |
| `ui-inset-right` | UI card right-third, copy left margin | SaaS demo |
| `ui-inset-left` | Mirror of above | Force variety |
| `ui-full-bleed` | Edge-to-edge product chrome | Immersive demo |
| `corner-chips` | Labels in four corners, empty center | Feature sprawl |
| `rail-stats` | Metrics in bottom horizontal rail | Data beat |
| `billboard-metric` | Single giant number center | One stat only — use once |
| `terminal-chrome` | CLI / agent window | Dev tools, install |
| `mobile-device` | Phone frame + prompt UI | Consumer app builders |
| `doc-split` | PDF left, AI panel right | Research / knowledge |
| `timeline-rail` | Horizontal scrubber + waveform | Video / media APIs |
| `diagonal-band` | Content on 12° rotated plane | Energy, CTA |
| `ticker-strip` | Bottom scrolling type | Momentum, credits |
| `grid-2x2` | Four cells animate in sequence | Multi-feature |
| `picture-in-picture` | Small UI over full-bleed type | Layered depth |
| `lockup-minimal` | Small logo + one line | End only |

## Per-project ingenuity checklist

Before render:

```md
[ ] Layout Palette written — every beat has a named archetype
[ ] No archetype used more than once (except motivated callback)
[ ] At least one asymmetric layout (edge, split, corner, inset)
[ ] At least one non-type layout (terminal, device, timeline, rail)
[ ] Centered headline stack appears ≤ 2 times in full video
[ ] UI mock shape differs from last video (browser vs phone vs doc vs timeline)
[ ] Spacing rhythm alternates: tight → airy → dense across beats
```

## Ship blockers (layout)

- Same centered `EmphasisBeat` layout **3+ times** in one video.
- Browser mock + centered type + browser mock as the only scene types.
- New video reuses prior project's beat order **and** layout order.
- Layout Palette missing from creative brief.

## Director workflow

1. **Infer brief** → list 8–12 beats.
2. **Assign archetypes** — force at least 5 unique before opening IDE.
3. **Sketch ASCII** — one line per beat showing where type/UI sits on frame.
4. **Build one component per archetype** — do not parameterize one layout into everything.
5. **Critique pass** — scrub timeline; if two adjacent beats feel like the same slide, change one archetype.

## Cross-video memory

When starting a **new** video for the same brand:

- Change **open** layout (if last was center logo, open edge-left).
- Change **UI frame** (browser → phone → split doc → timeline).
- Change **metric presentation** (billboard → rail → grid).
- Change **end** (center lockup → corner mark → ticker + logo).

The skill should feel like a different director each time — not a template engine.
