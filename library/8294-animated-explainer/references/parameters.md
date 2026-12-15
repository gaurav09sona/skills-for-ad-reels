# Parameters and intake

Everything is driven by `film.config.json`. Never hard-code a choice that belongs in the config. When
the user changes a parameter, use the re-run matrix at the end.

## Intake

Ask all five in one message, each with a recommended default. Do not start research before answers.

1. **Topic** — a topic, or pick one of three proposed angles. Each angle must be surprising, true,
   and explainable in the chosen duration. Include a one-line hook and the counterintuitive fact.
2. **Format** — `explainer` (55–65 s, default 60) or `promo` (90–110 s, default 100).
3. **Image model** — an image or keyframe model with reference-image support and ≥ 2K output. If the
   environment has no image model, plan a vector-only build and say so.
4. **Voice** — ElevenLabs, Kokoro, or another installed TTS. Need voice id, language, pace.
5. **Production environment** — may the agent run Python, install packages, launch Chromium, call
   ffmpeg, and spend on paid APIs? Record as `permissions`.

Bundle these optional one-liners: audience, tone, style preset, palette override, text amount,
caption mode, music mood, aspect ratio, whether a reference video is attached.

Then set the four creative dials. Ask only if the user cares; otherwise use `medium` for all.

| Dial | Low | Medium | High |
| --- | --- | --- | --- |
| `creativity` | literal, clear | one strong motif | metaphor, match cuts, unexpected framing |
| `typography` | simple set type | full type system | type as hero |
| `animation` | calm fades | the style's motion language | full principles, camera choreography |
| `motion` | cuts, flat backgrounds | wipes, strokes, parallax | morphs, particles, 2.5D, kinetic builds |

Dials change craft, never facts, brand, or accessibility.

## Config schema

```json
{
  "project": "why-the-night-sky-is-dark",
  "mode": "explainer",
  "duration_s": 60,
  "fps": 60,
  "resolution": [1920, 1080],
  "topic": "Why is the night sky dark if the universe is infinite?",
  "angle": "Olbers' paradox is resolved by a finite-age universe and an expanding horizon",
  "audience": "curious general audience, no math required",
  "tone": ["curious", "intelligent", "warm", "slightly playful"],
  "style_preset": "deep-space",
  "creative_dials": {
    "creativity": "medium",
    "typography": "medium",
    "animation": "high",
    "motion": "high"
  },
  "palette": {
    "bg_deep": "#09134B",
    "bg_violet": "#180A59",
    "primary": "#243CDB",
    "secondary": "#6535A8",
    "energy": "#22D7DA",
    "energy_alt": "#33B9D7",
    "warm": "#FF851D",
    "accent": "#ED4BA4",
    "highlight": "#FFD244",
    "light": "#8CAAF7"
  },
  "density": "rich",
  "camera_energy": "cinematic",
  "transition_set": ["hard-cut", "whip-pan", "object-wipe", "color-wipe", "scale", "morph"],
  "timeline_lock": "vo-first",
  "characters": {
    "enabled": true,
    "count": 2,
    "family": "geometric-bird",
    "silhouette": "rounded",
    "roles": ["guide", "skeptic"],
    "reference_sheet": "art/style/characters/guide-sheet.png"
  },
  "style_anchor": "art/style/anchor.png",
  "typography": { "family": "Montserrat", "weights": [600, 800], "text_amount": "minimal" },
  "captions": "off",
  "voice": { "service": "elevenlabs", "voice_id": "", "language": "en", "wpm": 165 },
  "music": { "mood": "curious-adventurous", "source": "licensed", "lufs": -14 },
  "retention": { "enabled": true, "sample_s": 0.5, "max_dead_zone_s": 4 },
  "render": { "smoke_test": true, "parallel": 4, "crf": 17 },
  "budget_usd": 8,
  "engine": "canvas",
  "permissions": {
    "run_python": true,
    "install_packages": true,
    "browser": true,
    "render": true,
    "paid_api": false
  },
  "gates": { "script": false, "narration": false, "spend": false, "render": false }
}
```

Rules:

- `duration_s` drives the word budget and scene tiling. Never let scenes drift.
- `timeline_lock` = `vo-first` (default) or `no-voice`. `vo-first` makes the recorded read the master
  clock; scene durations are conformed to it. `script-first` is allowed only when no narration exists.
- `palette` keys are roles, not colors. A preset fills them; an override wins.
- `style_anchor` is one approved frame every later image generation references.
- `density` ∈ `clean | rich | maximal`. `rich` is the reference default.
- `camera_energy` ∈ `subtle | cinematic | high`; it scales travel distance, not edit count.
- `transition_set` is a menu. Use 2–4 types per film.
- `text_amount` ∈ `none | minimal | labels | titles`. `minimal` means titles only.
- `captions` ∈ `off | sidecar | burn-in`. Burn-in only when the distribution platform needs it.
- `retention.sample_s` is the audit step; 0.5 s catches fast collision paths that 1 s misses.
- `render.parallel` is simultaneous page workers; keep ≤ 4 on a laptop.
- `gates` flips to `true` only after explicit user approval, never inferred.

## Style presets

Presets fix palette relationships, texture, and an environment kit. They do not fix composition.

| Preset | Dominant world | Energy accent | Warm payoff | Environment kit |
| --- | --- | --- | --- | --- |
| `deep-space` | deep indigo, violet | cyan, light blue | orange, yellow | nebulae, orbits, planets, telescopes, star fields |
| `laboratory` | royal blue, purple | cyan | orange, pink | tanks, tubes, consoles, machines, glassware |
| `organic-micro` | deep teal, violet | cyan | pink, yellow | cells, membranes, cilia, vessels, floating particles |
| `warm-industry` | warm orange, dark violet | teal | yellow, pink | factories, gears, pipes, furnaces, scaffolds |
| `ancient-world` | deep indigo, ochre | turquoise | amber | stone, dust, torches, terrain, ruins |
| `paper-collage` | aged cream, ink | vermillion | gold | cut-paper borders, halftone dots, tape, print texture |
| `isometric-clean` | slate, off-white | blue | amber | 2.5D blocks, cutaway rooms, grids, extruded diagrams |
| `neon-tech` | near-black, navy | electric cyan, magenta | violet | glass panels, grids, data glow, UI chrome |
| `editorial-flat` | off-white, charcoal | red | mustard | print layout, rules, duotone shapes, paper grain |
| `storybook` | dusk blue, forest | mint | honey | soft hills, hand-built props, warm windows, fireflies |

Palette discipline: every scene names one dominant color. A transition may shift the dominant color
because the story changes mood, never because the shot changed.

## Re-run matrix

| Parameter changed | Re-run |
| --- | --- |
| `topic`, `angle`, `audience`, `tone` | research → script → plan → narration → art → animation → mix → render |
| `duration_s`, `mode` | script → plan → narration → animation timings → mix → render |
| `timeline_lock` | narration → timeline conform → animation → mix → render |
| `palette`, `style_preset`, `style_anchor` | art direction → asset regeneration → animation → render |
| `creative_dials.creativity` | concept + shot plan → assets → animation → render |
| `creative_dials.typography` | text column + title design → motion → render |
| `creative_dials.animation`, `motion` | motion plan → animation → render |
| `characters.*` | character sheet → sprite rig → animation → render |
| `density` | art direction → plates and props → animation → render |
| `camera_energy`, `transition_set` | shot-plan camera column → animation → render |
| `captions` | caption build → render |
| `voice.*`, `wpm`, script edits | narration → alignment → animation sync → mix → render |
| `music`, `lufs`, SFX | mix only → render |
| `fps`, `resolution` | render settings; storyboard timing unchanged |
| `retention` settings | audits only |
| `engine` | re-implement the timeline contract; keep plan and assets |

Rendering is always last. A parameter change never skips QC.
