# Atmosphere and Light Reference

Flat motion graphics look like slides. Atmosphere makes frames feel **filmed**, **designed**, and
**spatial** — even in 2D.

## Layers of depth

Build frames with explicit depth layers:

```txt
Background atmosphere → midground structure → foreground subject → accent/light → grain (optional)
```

Each layer should have a role. If a layer does nothing, remove it.

## Background treatments

Choose one dominant atmosphere per video:

| Treatment | When to use | Caution |
|---|---|---|
| Solid brand color | Editorial minimal, UI focus | Can feel flat without texture |
| Soft gradient field | Launch, brand film | One direction only; no rainbow |
| Photographic blur | Product in context | Must be licensed and high-res |
| Paper / grain | Collage, editorial | Subtle; not dirty |
| Grid or blueprint | Developer, data | Low contrast |
| Vignette darkening | Cinematic end cards | Don't crush readability |

Never default to purple-blue radial gradients.

## Light logic

Even in flat design, imply a light source:

- highlights on one side of cards;
- consistent shadow direction;
- brighter focal area, darker periphery;
- glow only on hero element, not everything.

### Specular and glow

- One hero glow per scene maximum.
- Glow color should relate to brand accent.
- Avoid neon unless the brand is neon.

## Texture

Texture should be **felt, not seen**:

- film grain at 2–6% opacity;
- paper noise on editorial work;
- halftone on retro concepts;
- scanlines only for deliberate retro-tech.

Add texture after composition is correct. Texture does not fix bad layout.

## Color grading mindset

Think in **groups**, not individual hex values:

- **Base** — backgrounds, large fields
- **Structure** — cards, UI, containers
- **Content** — type, icons, data
- **Accent** — one action color
- **Atmosphere** — shadows, glows, gradients

Shift saturation and luminance together within a group. Do not randomize per element.

## UI atmosphere

For product videos:

- slight ambient shadow under windows;
- focus dimming on non-active UI;
- cursor or highlight as the brightest point;
- realistic screen glow, not HDR bloom everywhere.

## Motion + atmosphere

- Parallax only when layers exist;
- light sweeps only across hero moments;
- particles only if they reinforce metaphor (dust, data, speed);
- blur-in reveals for depth, not as a default on every element.

## Atmosphere QA

Inspect still frames:

- [ ] Background supports focus, not competes
- [ ] Shadow direction is consistent scene to scene
- [ ] Texture is subtle at 100% and acceptable compressed
- [ ] No accidental banding in gradients
- [ ] Grayscale check: hierarchy still works
- [ ] Phone view: atmosphere doesn't muddy type
