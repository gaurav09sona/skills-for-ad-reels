# 06 — Materials, Translucency & Liquid Glass

← [SKILL.md](../SKILL.md) · Images: [`assets/04-materials-glass/`](../assets/04-materials-glass/) (19 refs)

Reference sheets:
- [`liquid-glass-01…05`](../assets/04-materials-glass/) — iOS 26 Liquid Glass across home screen, icons, and chrome
- [`control-center-glass-01…05`](../assets/04-materials-glass/) — layered glass modules over live wallpaper; also shows the reduce-transparency fallback
- [`frosted-material-01…05`](../assets/04-materials-glass/) — frosted blur panels, edge treatment
- [`visionos-spatial-glass-01…04`](../assets/04-materials-glass/) — glass in a 3D spatial context

---

## 6.1 The material system

Materials create depth through layered translucency. Each material sits at a different perceived distance, and its properties communicate that distance.

| Material | Backdrop blur | Fill (light) | Fill (dark) | Border | Use |
|---|---|---|---|---|---|
| **Ultra-thin** | 20–30px | White 15–20% | Black 15–20% | 0.5pt white @ 40% | Tab bars, nav bars, toolbars — chrome that should nearly vanish |
| **Thin** | 30–40px | White 40–50% | Black 40–50% | 0.5pt white @ 60% | Search bars, sidebar elements, medium-priority chrome |
| **Regular** | 40–60px | White 65–75% | Black 65–75% | 0.5–1pt white @ 60% / 30% | Bottom sheets, popovers, floating panels, modals |
| **Thick** | 60–80px | White 80–90% | Black 80–90% | 0.5pt white @ 70% | Full-screen sheets, large modals, legibility-critical surfaces |
| **Chrome** | 30–40px + saturate 150–180% | White 50–60% | Black 50–60% | 0.5pt white @ 50% | System bars — the saturation boost makes colors behind feel richer through the glass |

### Material weight = hierarchy
- **Heavier material** (more blur, more opacity) = more important, more separated from background.
- **Lighter material** = less important, more integrated.
- **Never stack a lighter material on top of a heavier one.** It reads as inverted and confusing.

| Element | Material |
|---|---|
| Major overlay / sheet | Thick |
| Standard floating toolbar | Thin |
| Subtle hint overlay | Ultra-thin |

## 6.2 Liquid Glass (iOS 26+ / macOS Tahoe+)

Apple's current material language goes beyond flat blur. Six properties define it:

### 1. Dynamic refraction
The surface doesn't just blur the background — it **lenses** it. Content behind appears slightly magnified and warped near the borders, as through a real glass slab with thickness. The distortion is strongest at the curved corners.

### 2. Specular highlight
A bright thin highlight runs along the **top edge** (and slightly down the leading edge), as if catching light from above. 1–2pt thick, white at 80–90% opacity, fading out toward the corners.

### 3. Edge lightening
The glass is brighter and denser at its perimeter and more transparent toward its center. This is the single most identifiable Liquid Glass cue — a uniform fill reads as a flat overlay, not a physical object.

### 4. Color bleed
The material picks up color from whatever is behind it. It does **not** neutralize the background's hue — it lets it tint through. A glass panel over a warm photo should read slightly warm.

### 5. Depth shadow
A soft shadow beneath — wider, softer, and subtler than a traditional drop shadow. See [07 — Shadows](07-shadows-lighting.md).

### 6. Progressive layering
When Liquid Glass surfaces stack (sheet over sheet), **each additional layer adds ~20% more blur and ~20% more background fill opacity.** Three layers deep and the base content should be nearly unreadable — which is correct, it is three rooms away.

## 6.3 Constructing Liquid Glass without native support

Recipe for any medium — CSS, After Effects, Figma, a 3D renderer:

1. Take the background (content, image, color) behind the element.
2. **Blur** it significantly — 40–80px equivalent at 1× scale.
3. **Desaturate** slightly — 85–90% saturation.
4. **Overlay** a white (light mode) or black (dark mode) fill at 60–75% opacity.
5. **Top-edge highlight** — 1–2pt line, white at 80–90%, fading toward the corners.
6. **Radial fill gradient** — slightly higher fill opacity at the perimeter than at the center (edge lightening). A ~8–12% opacity delta is enough.
7. **Corner distortion** — increase blur and add a subtle scale/warp at the rounded corners to simulate the lens.
8. **Soft shadow** beneath.
9. **Let color bleed through** — never flatten the backdrop to neutral gray.

### CSS approximation
```css
.liquid-glass {
  /* 2 + 3 */
  backdrop-filter: blur(48px) saturate(180%) brightness(1.05);
  -webkit-backdrop-filter: blur(48px) saturate(180%) brightness(1.05);

  /* 4 + 6 — radial gradient gives the edge-lightening */
  background-image: radial-gradient(
    120% 120% at 50% 40%,
    rgba(255,255,255,0.58) 0%,
    rgba(255,255,255,0.72) 100%
  );

  /* 5 — specular top edge */
  border-top: 1px solid rgba(255,255,255,0.85);
  border-left: 0.5px solid rgba(255,255,255,0.45);
  border-right: 0.5px solid rgba(255,255,255,0.28);
  border-bottom: 0.5px solid rgba(255,255,255,0.18);

  border-radius: 24px;

  /* 9 — two-layer shadow */
  box-shadow:
    0 1px 3px rgba(0,0,0,0.08),
    0 12px 32px rgba(0,0,0,0.12);
}

@media (prefers-color-scheme: dark) {
  .liquid-glass {
    background-image: radial-gradient(
      120% 120% at 50% 40%,
      rgba(28,28,30,0.62) 0%,
      rgba(28,28,30,0.78) 100%
    );
    border-top-color: rgba(255,255,255,0.28);
    border-left-color: rgba(255,255,255,0.14);
    border-right-color: rgba(255,255,255,0.08);
    border-bottom-color: rgba(255,255,255,0.05);
  }
}

@media (prefers-reduced-transparency: reduce) {
  .liquid-glass {
    backdrop-filter: none;
    background: #FFFFFF;          /* #1C1C1E in dark */
    border: 1px solid rgba(0,0,0,0.12);
  }
}
```

### In motion graphics / 3D
Use a real refractive shader rather than faking it: IOR ~1.45, thickness 2–6mm scaled to the panel, roughness 0.05–0.15, and a visible HDRI environment so the specular highlight has something to reflect. Flat blur in a 3D context reads as cheap. See [12 — Motion Graphics](12-motion-graphics.md) §7 and [`assets/11-motion-graphics/3d-product-render-*`](../assets/11-motion-graphics/).

## 6.4 Vibrancy — content on translucent surfaces

Text and icons over glass must stay legible as the backdrop changes.

| Rule | Detail |
|---|---|
| **Never** use flat gray or reduced-opacity text on glass | It becomes illegible the instant the backdrop shifts |
| Use the foreground color at **full opacity** | Legibility comes from weight, not from picking a dimmer color |
| Bump weight one step | Body Regular → Medium; Headline Semibold → Bold |
| Add +0.005em tracking | Backdrop noise costs readability; extra tracking buys it back |
| Keep the glass neutral | Color lives on solid backing surfaces. Do not tint the glass with brand color and then put text on it. |

If a piece of text still fails contrast over the worst-case backdrop, the answer is a more opaque material — not darker text.

## 6.5 When *not* to use material

- On elements with nothing meaningful behind them. Glass over a flat solid color is just a tinted rectangle with a performance cost.
- On small elements where the blur radius exceeds the element size — the effect is invisible and expensive.
- On more than ~2–3 simultaneous large surfaces. Blur is the most expensive thing on screen; heavy stacking drops frames, and dropped frames break the illusion far worse than a solid fill would.
- When `prefers-reduced-transparency` is set. Fall back to a near-solid surface with a defined border. See [14 — Accessibility](14-accessibility.md).

---

**Prev:** [05 — Shape & Corners](05-shape-corners.md) · **Next:** [07 — Shadows & Lighting](07-shadows-lighting.md)
