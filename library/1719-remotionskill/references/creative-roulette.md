# Creative roulette — forced invention

Load with `unique-every-time.md`. **Spin before design-variation.json.**  
Purpose: break agent defaults by forcing unlikely combinations that still fit the brief.

## How to spin

1. Hash the one-sentence brief → `variationSeed` (e.g. `acme-voice-ai-22s-teal`)
2. For each axis below, pick index = `hash(seed + axis) % options.length`
3. **Reject spin** if it matches last 2 projects in `DESIGN-LOG.md` — re-spin with `seed-v2`
4. Document final picks in `design-variation.json` under `roulette`

```json
"roulette": {
  "openFrame": "cursor-macro",
  "topology": "island-chain",
  "hookShape": "wave-path",
  "uiFrame": "tablet-landscape",
  "colorAtmosphere": "noise-grain-warm",
  "typePair": "grotesk-display + mono-data",
  "motionPersonality": "staccato-whips",
  "proofDevice": "live-chart-draw",
  "lockup": "split-logo-url",
  "soundCharacter": "minor-pad-brass-hit",
  "transitionLogic": "match-color-block",
  "negativeSpace": "left-two-thirds-empty"
}
```

**All 12 axes required.** No axis may be left "default" or blank.

## 12 axes (rotate every project)

### 1. Open frame
`inside-glyph` · `grid-gap` · `cursor-macro` · `split-tear` · `flash-white` · `negative-corner` · `extreme-crop-logo` · `ui-glitch-frame` · `record-dot` · `loading-spinner-macro`

### 2. Topology
`canyon` · `spiral` · `split-lane` · `orbital` · `macro-wide` · `horizontal-sweep` · `stacked-cards` · `brutalist` · `type-tunnel` · `data-landscape` · `island-chain` · `cross-cut-rails` · `elevator-shaft` · `s-curve-descent`

### 3. Hook shape
`vertical-scatter` · `horizontal-ribbon` · `orbital-ring` · `diagonal-cascade` · `column-offset` · `wave-path` · `stair-step` · `interleaved-lines` · `single-giant-word` · `counter-rotating-pair`

### 4. UI frame
`browser-tilt-left` · `browser-tilt-right` · `phone-portrait` · `phone-angled` · `tablet-landscape` · `full-bleed-ui` · `doc-panel-split` · `terminal-only` · `native-mac-chrome` · `floating-window-stack` · `no-chrome-raw-ui`

### 5. Color atmosphere
`flat-brand` · `mesh-gradient` · `film-grain-cool` · `noise-grain-warm` · `single-accent-discipline` · `duotone-ink` · `light-mode-bloom` · `high-contrast-noir` · `paper-offwhite` · `site-extracted-only`

### 6. Type pair
`serif-display+sans` · `grotesk-display+mono` · `mono-only-sparse` · `slab+geometric` · `site-font-only` · `condensed+sans-wide` · `kinetic-mono+script-accent`

### 7. Motion personality
`staccato-whips` · `slow-cinema-drifts` · `editorial-cuts` · `elastic-playful` · `brutalist-snaps` · `continuous-flow` · `stop-go-contrast`

### 8. Proof device
`stat-orbs` · `timeline-rail` · `terminal-log` · `map-pins` · `live-chart-draw` · `comparison-split` · `customer-quote-card` · `api-json-block` · `video-in-video` · `none-atmosphere-only`

### 9. Lockup
`corner-mark` · `bottom-ticker` · `asymmetric-cta` · `full-bleed-type` · `split-logo-url` · `minimal-dot` · `url-only-mono`

### 10. Sound character
`minor-pad-brass` · `major-arp-uplift` · `sparse-piano` · `hybrid-electronic` · `site-brand-tonal` · `phrase-heavy-no-perc-beeps`

### 11. Transition logic
`match-color-block` · `shared-element-type` · `whip-through-object` · `continuous-scroll` · `hard-cut-on-downbeat` · `camera-orbit-handoff`

### 12. Negative space
`left-two-thirds-empty` · `right-weighted` · `bottom-heavy` · `top-sky` · `center-void-ring` · `diagonal-empty-wedge`

## Forced combo examples (use when stuck)

| Brief vibe | Forced combo |
|------------|--------------|
| DevTools CLI | `terminal-only` + `elevator-shaft` + `mono-only` + `api-json-block` |
| Consumer app | `phone-angled` + `island-chain` + `elastic-playful` + `bottom-ticker` |
| Fintech | `data-landscape` + `live-chart-draw` + `duotone-ink` + `staccato-whips` |
| Institution | `brutalist` + `hard-cut-on-downbeat` + `flat-brand` + `corner-mark` |
| Design tool | `floating-window-stack` + `spiral` + `match-color-block` + `wave-path` |

## Ship gate

```md
[ ] All 12 roulette axes documented in design-variation.json
[ ] At least 6 axes differ from showcase defaults (browser-tilt, type-tunnel, vertical-scatter, etc.)
[ ] At least 4 axes differ from DESIGN-LOG last 2 rows
[ ] Creative brief explains WHY this combo serves the brand (3 sentences)
```

No explanation = not invented = no code.
