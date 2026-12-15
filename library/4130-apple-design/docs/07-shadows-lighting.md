# 07 — Shadows & Lighting

← [SKILL.md](../SKILL.md) · Images: [`assets/05-shape-depth/elevation-shadow-*`](../assets/05-shape-depth/)

---

## 7.1 The lighting model

**One consistent light source: overhead, slightly in front.** Everything follows from this.

- **Top edges** of elevated surfaces catch light — slightly brighter, or a hairline white highlight.
- **Bottom edges** are in shadow — slightly darker, casting downward.
- **No side-lit shadows.** Shadows fall primarily downward and slightly outward.
- X-offset is 0, or at most 0–2pt for subtle asymmetry. Apple essentially never uses horizontal shadow offsets.

## 7.2 Shadow scale

| Elevation | Y-offset | Blur | Spread | Opacity (black) | Use |
|---|---|---|---|---|---|
| Hairline | 0.5pt | 1pt | 0 | 6% | Separating a flat card from its background |
| Low | 1–2pt | 3–6pt | 0 | 8–10% | Small floating elements, list items with slight lift |
| **Medium** | **3–5pt** | **8–16pt** | **−1 to 0pt** | **10–14%** | **Standard cards, popovers, tooltips** |
| High | 6–10pt | 20–32pt | −2pt | 12–16% | Bottom sheets, modals, floating toolbars |
| Maximum | 12–20pt | 40–60pt | −4pt | 16–20% | Full-screen sheets, top notification banners |

Negative spread pulls the shadow in slightly so it doesn't halo beyond the element's silhouette — it reads as contact, not glow.

## 7.3 Shadow color

**Never pure `#000000` at high opacity.**

| Mode | Approach |
|---|---|
| Light | Black at 10–16% opacity, or a very slightly warm dark tone |
| Dark | Black at 20–30% — shadows must be darker to register against dark backgrounds — or a cool blue-dark tone matching the background temperature |

**Rule:** a shadow must never be darker or more opaque than the element casting it.

## 7.4 Layered shadows (for realism)

A single shadow reads flat. Prominent surfaces get two:

```css
box-shadow:
  0 2px 4px rgba(0,0,0,0.08),    /* contact shadow — tight, close */
  0 10px 28px rgba(0,0,0,0.10);  /* ambient occlusion — wide, diffuse */
```

- **Contact shadow:** Y 1–2pt, blur 4pt, 8% — grounds the object.
- **Ambient shadow:** Y 8–12pt, blur 24–32pt, 10% — implies the room.

Together they produce a convincing "object floating above a surface." Either alone does not.

## 7.5 Inner shadows and insets

- **Inner shadow, top inset** — Y −1pt, blur 2pt, dark at 8%. Makes a surface feel recessed or cut into its parent. Use for input fields, segmented-control backgrounds, recessed wells.
- **Inner highlight, bottom inset** — white at 10–15% along the bottom inner edge, simulating light bouncing up. Use sparingly; it is easy to overdo.

## 7.6 When not to shadow

| Don't shadow | Why |
|---|---|
| Text | Ever. A text shadow is a legibility patch for a contrast failure — fix the contrast. |
| Images inside a container | The container carries the depth, not its contents |
| Separators and hairlines | They are lines, not objects |
| Elements already separated by material/blur | The material *is* the depth cue. A `backdrop-filter` toolbar needs at most a very subtle edge shadow, not a heavy drop shadow. |
| Flat in-flow content | Depth without elevation is noise |

Also avoid: harsh high-contrast shadows, multiple conflicting light directions in one view, and shadows on elements that never move or float.

## 7.7 Depth model summary

Depth is communicated by four coordinated signals. They must agree:

| Signal | Deeper (background) | Closer (foreground) |
|---|---|---|
| Shadow | None / hairline | Large, soft, offset down |
| Material | Opaque | Translucent with blur |
| Radius | Smaller (0–12pt) | Larger (16–28pt) |
| Scale | 0.96 when pushed back behind a modal | 1.0 |

When a sheet rises, the content behind it should scale to ~0.96, shift up ~20pt, and dim under a 30–40% scrim. That is the depth model animating — see [11 — Motion Transitions](11-motion-transitions.md) §3.

## 7.8 Lighting in motion graphics

In a rendered or animated context the same model applies, but the light becomes a real object:

- **Key light** overhead and slightly front, large soft source (a big area light or softbox HDRI). Hard shadows are un-Apple.
- **Fill** at 15–25% of key intensity, opposite side, to keep shadow interiors readable rather than black.
- **Rim/edge light** to separate a product from the background — this is what produces the signature bright edge on Apple hardware shots.
- **Shadow softness scales with elevation.** As an object rises in an animation, its shadow must simultaneously grow larger, softer, and *lighter* in opacity. A shadow that only grows in size reads as a sticker.
- **Animate the shadow with the object, on the same curve.** A shadow lagging its object by even 2 frames reads as detached.

See [12 — Motion Graphics](12-motion-graphics.md) §7 and [`assets/11-motion-graphics/3d-product-render-*`](../assets/11-motion-graphics/).

---

**Prev:** [06 — Materials](06-materials-liquid-glass.md) · **Next:** [08 — Iconography](08-iconography.md)
