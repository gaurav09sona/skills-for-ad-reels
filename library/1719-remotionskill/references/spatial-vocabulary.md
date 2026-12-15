# Spatial vocabulary — invention primitives

Load when writing `design-variation.json` and `World.tsx`.  
**Pick primitives. Compose worlds. Never assemble from showcase parts.**

## Zones (spatial regions)

| Primitive | Description |
|-----------|-------------|
| `glyph-field` | Oversized letterforms as terrain |
| `ribbon-lane` | Horizontal type band camera sweeps across |
| `card-cascade` | Staggered depth cards at alternating X |
| `proof-rail` | Metrics/logos along a path |
| `ui-island` | Single floating UI chrome in void |
| `split-canvas` | Left copy / right live UI |
| `atmosphere-void` | No copy — texture, light, motion only |
| `counter-stack` | Numbers/labels climbing Y |
| `orbit-cluster` | Elements circle a focal product |
| `doc-well` | Deep scroll container camera dives into |

## Camera verbs

| Verb | Use |
|------|-----|
| `punch-in` | Scale 4–7x in ≤20 frames |
| `whip-to` | Fast travel between zones with scale spike |
| `drift-hold` | Slow Y travel with micro-rotate |
| `orbit-30` | rotateY arc around subject |
| `flatten` | rotateX → 0 for lockup resolve |
| `slide-x` | Horizontal discovery (widescreen brands) |
| `peek-over` | Camera rises above foreground obstruction |

## UI frames (pick one per film)

`browser-16-9-tilt` · `browser-full-bleed` · `iphone-15-portrait` · `iphone-angled-45` · `ipad-landscape` · `mac-window-traffic-lights` · `terminal-green` · `terminal-brand-tint` · `figma-canvas` · `notion-page` · `pdf-left-chat-right` · `timeline-editor` · `code-ide-split` · `no-frame-raw`

## Typography moves

| Move | Avoid |
|------|-------|
| `slam-single` | 3-line center fade-up |
| `stagger-ems` | Uniform 20f delays |
| `rotate-plane` | All text axis-aligned |
| `clip-reveal` | Opacity-only entrance |
| `scale-from-cursor` | Generic zoom fade |
| `type-as-mask` | Text hollow with video inside |

## Parallax layers (name your content)

Bad: `horizon line gradient`  
Good: `floating API endpoint cards`, `brand mesh from site CSS`, `particle dust matching accent`, `scanline overlay`, `geo grid from brand shape`

## Composition anchors

Place content on: `upper-left third` · `lower-right third` · `left edge bleed` · `right inset 120px` · `diagonal band 12°` · `circular void center` · `lower fifth rail`

**Never:** `center center` for 3+ beats.

## Motion accents (per zone, pick 2–4)

`light-sweep` · `grain-pulse` · `cursor-trail` · `click-ripple` · `scroll-linked-parallax` · `chart-draw-on` · `toggle-flip` · `badge-pop` · `path-stroke` · `depth-pulse`

## Quality bar — "really good" means

```txt
First 2 seconds: unexpected frame (not logo center fade)
Middle: product proof feels filmed not mocked
Camera: 2+ moments viewer says "whoa"
Type: one moment of real craft (scale, angle, or clip)
Sound: arrangement shift at least twice
End: CTA earned — not template lockup
```

## Compose your world

```md
World = topology + zones(primitives) + camera(verbs) + ui-frame + type(moves) + parallax(named layers)
```

Document the sentence in `creative-brief.md`. If it reads generic, respin roulette.
