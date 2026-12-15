# Chrome CDP Tactile Plate Recipes (Canvas 2D & Editorial SVG)

Use headless Chrome/Edge via CDP (`Emulation.setDefaultBackgroundColorOverride` alpha `0`) to render crisp, tactile, non-plastic plates with deterministic paper tooth grain. Always wrap each plate's JS inside an IIFE `(function(){ ... })();` so `Page.setDocumentContent` never collides on global `const` declarations.

---

## 1. Deterministic Tactile Paper Grain Helper (`mulberry32`)
```javascript
function mulberry32(a){return function(){var t=a+=0x6D2B79F5;t=Math.imul(t^t>>>15,t|1);t^=t+Math.imul(t^t>>>7,t|61);return((t^t>>>14)>>>0)/4294967296;};}
function addPaperGrain(ctx, w, h, amt, seed){
  const id = ctx.getImageData(0, 0, w, h), d = id.data, R = mulberry32(seed||77);
  for(let i=0;i<d.length;i+=4){
    if(d[i+3]===0) continue;
    const n = (R() - 0.5) * amt;
    d[i]   = Math.max(0, Math.min(255, d[i]   + n));
    d[i+1] = Math.max(0, Math.min(255, d[i+1] + n));
    d[i+2] = Math.max(0, Math.min(255, d[i+2] + n));
  }
  ctx.putImageData(id, 0, 0);
}
```

## 2. Velvety 3D Risograph Lit Sphere (No 1px White Wire Outline!)
- Size `380 × 380`, `cx=190, cy=190, r=168`.
- **Linear terminator sweep** (`cx - r → cx + r`):
  - `0.00`: `#F5DEC4` (soft warm backlit left rim bounce — smooth gradient, zero crisp wire stroke)
  - `0.09`: `#E49876`
  - `0.26`: `#D66542` (rich coral core shadow crescent left of center)
  - `0.44`: `#DF7F4C`
  - `0.58`: `#F6DD9C` (dramatic sunlit terminator)
  - `0.78`: `#FAF1C6` → `1.00`: `#F5E8B4`
- Overlay soft radial specular bloom upper-right (`rgba(255,253,238,0.56)`), clip to circle, finish with `addPaperGrain(ctx, 380, 380, 15, 1622)`.

## 3. Opaque Velvety Curved Risograph Ribbon Trail
- Size `1100 × 640`, anchored directly at sphere center `[860, 260]` with exact flush radius `r = 168`.
- Sweep upper & lower cubic Beziers leftward and downward from `(sx, sy ± r)` and cap right side with `arc(sx, sy, r, +PI/2, -PI/2, true)`.
- Fill with bold near-opaque gradient (`0.00`: `rgba(244,194,52,0.00)` → `0.16`: `0.88` gold → `0.45`: `0.96` amber → `0.78`: `0.99` coral → `1.00`: `1.00` `#D8522C`) + `addPaperGrain(..., 14)`.
- **Compositing secret**: Duplicate into Zone 1 (`x < 547`, `Gaussian Blur 48px`, `op 74%`) behind frosted left glass and Zone 2 (`x = 547..1135`, sharp `0px`, `op 96%`) so the ribbon glides continuously behind translucent glass without a knife cutoff.

## 4. Exponential-Fade Vertical Light Pillar (No Hard Rectangular Cutoff!)
- Size `80 × 380`, anchored at bottom center `[40, 380]`, exact subject width (`32px`).
- Vertical alpha gradient bottom-to-top: `0.00` `0.42` → `0.28` `0.24` → `0.62` `0.08` → `0.88` `0.015` → `1.00` `0.00`.
- Apply `destination-in` horizontal feather mask (`0% → 100% → 100% → 0%`) so side edges dissolve softly. Composite in AE using `BlendingMode.SCREEN` + a `2-frame` lagged echo copy (`op 46%`).

## 5. Iridescent Soap-Bubble Glass Ring + Pinpoint 4-Point Needle Starburst
- **Ring (`220 × 220`, `r = 44`)**: Radial subtle iridescent fill (`rgba(235,196,245,0.26)` at `0.92`, `rgba(225,248,255,0.58)` at `1.00`), diagonal chromatic stroke (`pink-rose` bottom-left → `cyan` top-right, `1.6px`), pierced by a `-42°` fading comet light slash (`2.0px`).
- **Starburst (`160 × 160`)**: Tight pinpoint core (`r = 16px`, NEVER a giant blurry ball!) + razor-thin asymmetric 4-point needle diamond (`±48px × ±1.8px`, rotated `-0.08 rad`). In AE, use single light `addGlow(star, 80, 8, 0.22)` in `SCREEN` mode.

## 6. Anatomically Clean Anime Hand Holding Pencil (Zero Broken Shaft!)
- **Mandatory 5-step draw order** so the pencil passes unbroken through the webbing of the hand:
  1. Back fingers (`middle`, `ring`) filled `#FFFEFA` + `1.05px` charcoal ink `rgba(34,32,30,0.78)`.
  2. Forearm + palm + back of hand (horizontal alpha gradient fading smoothly to transparent on left forearm + soft blurred `8px` sunlit peach rim light along lower forearm) + **stroke back-of-hand outline BEFORE drawing the pencil**.
  3. Full unbroken 3-facet golden wooden pencil (`drawPencil`).
  4. Front thumb + front index fingertip `#FFFFFF` overlapping cleanly over the pencil barrel.
  5. Tapered `1.05px` front thumb & front index ink contour (`rgba(30,28,26,0.80)` fading to `0.00` toward wrist).
- Anchor strictly at graphite tip (`[1220, 790]`) so expression-locked desk lines attach with `0px` gap.

## 7. Soft Feathered Warm Sepia Cast Shadow (Never Flat Grey Polygons!)
- For sunlit wooden/desk scenes, apply `ctx.filter = 'blur(8px)'` with warm sepia-gold linear fade `rgba(138,102,66,0.56) → rgba(154,118,82,0.42) → rgba(195,165,130,0.00)`. Reserve hard charcoal-grain shadows strictly for high-contrast close-up white paper acts (paired with `addPencilEdge(..., 2.5, 7.2)`).

## 8. High-Contrast Editorial Serif Title & Pure-White Calligraphic End Mark
- Render thin italic editorial titles (`Baskerville Old Face / Didot / Bodoni MT`, `font-weight: 300`, `italic`, `52px`) + wide-tracked micro-eyebrow (`13px`, `letter-spacing: 9px`) in Chrome CDP (`900 × 280`) for razor-crisp subpixel hairlines.
- Render stacked brush-script brand marks (`400 × 300`, `Brush Script MT / Segoe Script`, bold italic, `-6°` tilt, `#FFFFFF` fill + `2.5px` stroke) and scale cleanly (`24%` → `~58×42px` on 1080p).

---

## 9. Exact 3D Recessed Architectural Arch Thickness (Zero Polygonal Notch!)
Never construct curved arch jambs by manually joining two offset arcs (causes triangular corner notches). Use **clip-and-shift**:
1. Clip canvas strictly to the outer arch opening (`moveTo(ax-r, floorY) → lineTo(ax-r, archY) → arc(ax, archY, r, PI, 0) → lineTo(ax+r, floorY)`).
2. Fill the entire clipped interior with the recessed terracotta/sandstone jamb gradient (`#D48C68 → #964E38`).
3. Inside the same clip, draw an identical arch shifted horizontally by wall thickness (`+27..56px`) and fill with the sky gradient + soft blurred clouds.
4. Outside the clip, fill the travertine front wall using `ctx.fill('evenodd')` with the outer arch cutout + subtle translucent limewash radial mottling + `addPaperGrain(11)`.

## 10. Opaque Multi-Lobed Backlit Cumulus Cloud Banks (No Translucent Bubbles!)
Drawing overlapping radial-gradient circles with alpha `0` edges creates glossy bubble overlaps. Instead, render each of **3 depth cloud ridges** via an offscreen canvas:
1. Fill a unified opaque white multi-circle + bottom-rect silhouette on `off`.
2. Set `ox.globalCompositeOperation = 'source-in'` and fill one unified sunlit-to-shadow vertical gradient (`#FFF6E4 → #F4BE9A → #9A749A`).
3. Set `ox.globalCompositeOperation = 'source-atop'`, `ox.filter = 'blur(14px)'`, and paint warm backlit golden crest rims (`rgba(255,252,236,0.85)`) along the top edge of each lobe.
4. Composite back-to-front onto the sky with graduated atmospheric blur (`5px` distant → `2px` mid → `1px` foreground).

## 11. James Turrell / Tadao Ando "Sky-Well Oculus Rotunda" (Looking Up!)
- Center `[960, 540]`: paint a luminous cerulean-to-peach starry twilight zenith sky inside `r = 335px` with diagonal soft backlit cloud wisps.
- Layer 3 concentric `evenodd` circular stone rings around the aperture: recessed golden-lit sandstone throat (`r = 335..388`), coffered travertine dome (`r = 388..1180`) with **16 radial engraved limestone ribs** (`rgba(130,88,68,0.22)`) and concentric bevel cornices (`r = 490, 650, 830`), plus a wide `blur(42px)` diagonal warm sun shaft.
- In AE, slowly rotate (`-3.5° → +4.5°`) and glide in (`100% → 118%`) while velvety coral, cerulean, and luminous pearl orbs ascend inward along 3D logarithmic spirals.

## 12. Shimmering Sunset Mirror Ocean (Zero Hard Halo Rings or Flat Trapezoids!)
- Extend the sky sun radial bloom generously (`r ≥ 880px`) with a **5-stop cubic alpha falloff** (`0.92 → 0.56 → 0.20 → 0.05 → 0.00`) so zero outer circle edge ever appears.
- Below waterline `wy = 660`, paint a soft atmospheric reflection base + **170 perspective-tapered horizontal specular wave ellipses** (`p = Math.pow(R(), 1.55)` denser near horizon, `spread = 60 + p * 280`, warm gold-cream alpha fading with depth) + 70 subtle cool wave ripples across the flanking cobalt water.

## 13. Clean Badge-Free Poetic YouTube Thumbnail (`1280 × 720`, PNG `< 2 MB`)
- **Typography**: Pure editorial italic serif (`Georgia Italic`, `62–82px`), short 4–5 word headline, thin `44×2.2px` terracotta/gold hairline + subtle italic eyebrow, **zero pill badges, zero boxes, zero arrows/gimmicks**.
- **Comet tails on still thumbnails**: Render **48–64 steps** along a quadratic Bezier with soft blur starting at `frac = 0.96` (`blur = (1-frac)*16 + 1.5px`) and low per-step alpha (`0.14–0.32`) so there are **zero circular onion-skin rings**.
- **Layout safety**: Maintain an `≥ 80px` horizontal breathing gutter between the longest headline line and the vertical frosted glass louver / hero orb.
