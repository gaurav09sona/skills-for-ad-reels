# 🎨 Editorial Luxury UI/UX Design System & Tokens Manual

To guarantee a world-class first impression that wows users immediately, websites built using the `cinematic-scroll-journey` protocol must eschew generic AI web designs (such as plain white cards, default Bootstrap/Tailwind standard colors, and basic boxy forms) in favor of **refined editorial aesthetic token architectures**.

---

## 1. Harmonious Color Palettes (Curated Brand Themes)

Choose or adapt one of the following four tailor-made luxury color systems according to the user's brand persona:

### A. Gold & Obsidian (Default Luxury / High-End Estate)
* **Tone:** Classic editorial elegance, ultra-premium estates, high-end hospitality, fine art.
* `--accent`: `#D4AF37` (Rich Gold)
* `--accent-rgb`: `212, 175, 55`
* `--bg-deep`: `#050505` (Obsidian Abyss)
* `--bg-base`: `#0A0A0A` (Charcoal Slate)
* `--text-warm`: `#FAF9F6` (Warm Off-White / Alabaster)

### B. High-Altitude Ice & Titanium (Aerodynamic / Deep Tech / Aviation)
* **Tone:** Cold aerodynamic speed, precision instrument engineering, stratospheric flight.
* `--accent`: `#38BDF8` (Cryogenic Ice Blue)
* `--accent-rgb`: `56, 189, 248`
* `--bg-deep`: `#02060C` (Midnight Stratospheric Black)
* `--bg-base`: `#050B14` (Deep Navy Horizon)
* `--text-warm`: `#F0F4F8` (Titanium White)

### C. Crimson Carbon & Asphalt (Hypercar / Motorsport / Performance)
* **Tone:** Aggressive torque, forged carbon composites, thermal dynamics, high-RPM dominance.
* `--accent`: `#FF2800` (Ferrari Rosso / Thermal Crimson)
* `--accent-rgb`: `255, 40, 0`
* `--bg-deep`: `#08080A` (Asphalt Carbon)
* `--bg-base`: `#0D0E12` (Gunmetal Matte)
* `--text-warm`: `#F5F5F7` (Silver Metallic)

### D. Emerald Abyss & Bioluminescence (Oceanic / Environmental Tech / Biotech)
* **Tone:** Abyssal trench exploration, bioluminescent glow, clean ocean infrastructure.
* `--accent`: `#10B981` (Bioluminescent Emerald)
* `--accent-rgb`: `16, 185, 129`
* `--bg-deep`: `#020D0A` (Abyssal Ocean Trench)
* `--bg-base`: `#041713` (Deep Marine Shelf)
* `--text-warm`: `#EAFAEC` (Seafoam White)

---

## 2. Glassmorphism Architectural Specs

Floating annotation cards and interactive header controls should utilize high-blur, border-lightened glassmorphism to blend organically with dynamic underlying video footage without blocking visibility.

```css
/* Core Editorial Glass Card Implementation */
.glass-card {
  background: rgba(18, 18, 22, 0.55);
  backdrop-filter: blur(24px) saturate(140%);
  -webkit-backdrop-filter: blur(24px) saturate(140%);
  border: 1px solid rgba(255, 255, 255, 0.08);
  box-shadow: 
    0 20px 50px rgba(0, 0, 0, 0.4),
    inset 0 1px 0 rgba(255, 255, 255, 0.1);
  transition: all 0.4s cubic-bezier(0.16, 1, 0.3, 1);
}

.glass-card:hover {
  background: rgba(24, 24, 30, 0.75);
  border-color: rgba(var(--accent-rgb), 0.4);
  box-shadow: 
    0 30px 60px rgba(0, 0, 0, 0.6),
    0 0 30px rgba(var(--accent-rgb), 0.15);
}
```

---

## 3. Cinematic Film Grain Overlay (Zero-HTTP Request Asset)

A subtle static noise layer adds tactile organic depth to dark digital backgrounds, tying video textures directly to adjacent UI content. Inject this inline SVG fractal noise generator directly into `index.css`:

```css
.grain-overlay {
  position: fixed;
  inset: -100%;
  width: 300%;
  height: 300%;
  pointer-events: none;
  z-index: 99999;
  opacity: 0.038;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)'/%3E%3C/svg%3E");
  animation: grain-shift 8s steps(10) infinite;
}

@keyframes grain-shift {
  0%, 100% { transform: translate(0, 0); }
  10% { transform: translate(-5%, -10%); }
  20% { transform: translate(-15%, 5%); }
  30% { transform: translate(7%, -25%); }
  40% { transform: translate(-5%, 25%); }
  50% { transform: translate(-15%, 10%); }
  60% { transform: translate(15%, 0%); }
  70% { transform: translate(0%, 15%); }
  80% { transform: translate(3%, 35%); }
  90% { transform: translate(-10%, 10%); }
}
```

---

## 4. Typographic Scale & Editorial Hierarchy

Pair a commanding high-editorial Serif or Display font for headlines with a clean, high-legibility Grotesk Sans for telemetry specifications and paragraph copy.

* **Recommended Headline Fonts:** `Playfair Display`, `Outfit`, `Cinzel`, `Clash Display`, `Unbounded`.
* **Recommended Utility & Body Fonts:** `Inter`, `JetBrains Mono`, `Space Grotesk`, `Roboto Mono`.

```css
/* Typography Design Tokens */
@layer base {
  h1, h2, h3, .font-headline {
    font-family: 'Playfair Display', Georgia, serif;
    letter-spacing: -0.035em;
    font-weight: 200;
    line-height: 1.1;
  }

  .font-mono-spec {
    font-family: 'JetBrains Mono', 'Courier New', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
  }
}
```

---

## 5. Micro-Interaction Spring Constants

Whenever animating UI components via **Framer Motion**, adhere to natural mechanical spring constants rather than stiff linear durations:

| UI Component Type | Framer Motion Spring Target | Sensory Feel |
|---|---|---|
| **Floating Callouts / Cards** | `{ type: "spring", stiffness: 85, damping: 18 }` | Elegant, damped settling without excessive oscillation. |
| **Magnetic Button Hover** | `{ type: "spring", stiffness: 150, damping: 12 }` | Taut, responsive pull towards custom pointer cursor. |
| **Mobile Menu Slide-Over** | `{ type: "spring", stiffness: 70, damping: 14 }` | Heavy, substantial sheet slide. |
| **Parallax Clip-Path Reveal**| `{ duration: 1.2, ease: [0.16, 1, 0.3, 1] }` | Ultra-smooth exponential deceleration (Quint ease-out). |
