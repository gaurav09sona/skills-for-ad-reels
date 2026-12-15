# Motion-style production pipeline

Load with `corpus/motion-so.md` and `director-playbook.md`. This is the **studio workflow**
remotionskill enforces — adapted from motion.so's Prompt → Research → Plan → Build → Edit.

## Why

Motion wins blind tests because they **never render before planning**. Neither should we.

## The five steps

### 1. Prompt (one sentence)

```md
Create a 30s launch video for [Product] — [tone], [one visual idea].
```

Entire creative intent in one line. Expand only in Research/Plan — not in scene code improvisation.

### 2. Research (mandatory gate)

Before storyboard:

```md
## Research
Site URL:
Palette extracted: [#hex × 5]
Display font / body font:
Hero headline (verbatim):
Primary CTA (verbatim):
Social / X voice:
Reference videos (2):
Screenshots captured: yes/no
```

Load `product-site-fidelity.md`. **No invented brand.**

### 3. Plan (mandatory gate)

Timecoded storyboard **before** Remotion. Default 30s structure from Motion:

```md
| # | Beat            | In–Out   | Visual              | Copy              | Motion        | Audio     |
|---|-----------------|----------|---------------------|-------------------|---------------|-----------|
| 01| Cold Open       | 0:00–0:05| cinematic dark      | —                 | flash + slam  | downbeat  |
| 02| The Hook        | 0:05–0:14| kinetic full-bleed  | hero line         | type kinetic  | phrase    |
| 03| Product Reveal  | 0:14–0:24| site in browser     | UI proof          | scroll + click| build     |
| 04| Logo Lockup     | 0:24–0:30| CTA resolve         | domain + CTA      | lockup        | outro hit |
```

Save as `storyboard.json` in project (see template below).

**Gate:** No `Composition` code until storyboard approved.

### 4. Build

**Launch films:** one `FlythroughWorld` — all beats as Y-zones in a single spatial layout.
Load `references/launch-film-playbook.md`. **Do not** implement beats as separate
`TransitionSeries` scenes.

- Zones 01–02: giant type + kinetic hook (angled planes, camera flies through)
- Zone 03: tilted browser + site-faithful UI scroll
- Zone 04: CTA lockup

Camera keyframes + music aligned to storyboard timecodes.

### 5. Edit

Iterate elements — timing trims, copy swaps, one beat at a time. Run `pro-blind-test.md`.

## storyboard.json template

```json
{
  "brief": "One sentence prompt",
  "durationSec": 30,
  "research": {
    "siteUrl": "https://example.com",
    "palette": ["#0D0F14", "#575860", "#F0EFEC"],
    "heroCopy": ["Line one", "Line two"]
  },
  "beats": [
    {
      "id": "01",
      "name": "Cold Open",
      "startSec": 0,
      "endSec": 5,
      "archetype": "cinematic-cold-open",
      "copy": "",
      "notes": "Atmosphere only"
    },
    {
      "id": "02",
      "name": "The Hook",
      "startSec": 5,
      "endSec": 14,
      "archetype": "kinetic-hook",
      "copy": "Hero line verbatim from site",
      "notes": "Serif display + kinetic sans"
    },
    {
      "id": "03",
      "name": "Product Reveal",
      "startSec": 14,
      "endSec": 24,
      "archetype": "site-browser-reveal",
      "copy": "",
      "notes": "Browser + scroll + app surface"
    },
    {
      "id": "04",
      "name": "Logo Lockup",
      "startSec": 24,
      "endSec": 30,
      "archetype": "logo-lockup",
      "copy": "CTA + domain",
      "notes": "Resolve opening tension"
    }
  ]
}
```

## Ship blockers

- Skipped Research or Plan step
- No beat 02 (Hook) — browser-first open
- Storyboard timecodes don't match render duration ±0.5s
- Palette not extracted from live site

## Showcase reference

`LaunchFlythroughWorld.tsx`, `ProductFlythroughWorld.tsx`, `YCFlythroughWorld.tsx` — flythrough
architecture. `LaunchTrailer.tsx` wires compositions.
