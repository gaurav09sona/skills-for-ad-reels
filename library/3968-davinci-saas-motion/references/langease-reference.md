# Skill: 100% Replication of High-End SaaS Product Launch Ad (LangEase Reference)

This skill document defines the end-to-end mathematical, visual, architectural, and compositing pipeline to recreate the **LangEase** SaaS Product Launch Ad with 100% fidelity using **Adobe After Effects** and **Blackmagic DaVinci Resolve / Fusion Studio**.

---

## 1. Asset & Resource Requirement Matrix

### 1.1 Typography & Fonts
* **Primary Display & Headings:** `Plus Jakarta Sans` or `General Sans` (Weights: Bold 700, SemiBold 600).
* **UI & Body Interface:** `Inter` or `Geist Sans` (Weights: Regular 400, Medium 500).
* **Code / Metric Display:** `JetBrains Mono` (Weights: Medium 500).

### 1.2 After Effects Tools & Extensions
* **Flow / Motion 4:** Instant cubic-bezier curve control (`[0.16, 1.0, 0.3, 1.0]`).
* **Overlord (Battle Axe):** Real-time vector transfer from Figma/Illustrator into AE shape layers.
* **Deep Glow (Plugin Everything):** Physically accurate inverse-square optical light falloff.
* **Ray Dynamic Color / Prism:** Centralized global palette tokens.
* **Joysticks 'n Sliders / Anamorphic / Null Swarm:** Rigging camera null hierarchies.

### 1.3 Fusion (DaVinci Resolve / Studio) Equivalent Nodes
* `Transform3D`, `Camera3D`, `Merge3D`, `Renderer3D` (Hardware/OpenGL or Software Renderer with 32-bit float depth).
* `Defocus` / `DepthBlur` using Z-buffer pass.
* `FastNoise` & `Glow` / `SoftGlow` with threshold and saturation gain.
* `Custom Spline Modifiers` with smooth polynomial tangent clamping.

### 1.4 Foley, Audio & Sound Design
* **Interface Tactile Pack:** Mechanical micro-switch clicks, short membrane keyboard clicks, pop taps (wood/glass clicks).
* **Motion Foley:** Low-pitch sub-booms (40Hz to 60Hz hit), fast cinematic air swooshes, dynamic white noise risers.
* **Score:** Minimalist electronic downtempo / future garage track (118 to 124 BPM) with distinct percussion transients for beat snapping.

---

## 2. Global Aesthetic & Design Tokens

```
Canvas Resolution : 3840 x 2160 (Master 4K) -> 1920 x 1080 (Delivery)
Framerate         : 60.0 fps
Color Space       : ACEScg or sRGB Linear / 32-bpc Float

Color Palette:
  --bg-primary      : #0A0B0E (Deep Space Charcoal)
  --bg-secondary    : #12151D (Card & Panel base)
  --bg-glass-stroke : rgba(255, 255, 255, 0.08)
  --accent-blue     : #3B82F6 (Primary action, 500)
  --accent-cyan     : #06B6D4 (Gradient secondary, AI / processing indicators)
  --accent-purple   : #8B5CF6 (AI Glows & ambient edge highlights)
  --text-primary    : #F8FAFC (Slate 50)
  --text-muted      : #94A3B8 (Slate 400)
  --cursor-fill     : #FFFFFF (Minimal vector arrow with soft drop shadow)
```

---

## 3. Motion Curves & Mathematical Physics

* **Standard UI Snap (Quartic Out):** `cubic-bezier(0.16, 1, 0.3, 1)`
  * AE Influence In: `85% - 90%`, Influence Out: `0.1% - 15%`
  * Fusion Spline: Highlight keyframes → `S` (Smooth) → `T` → **Ease In: 85.0**, **Ease Out: 15.0**
* **Inertial Elastic Bounce (AE Expression):** `amp = 0.04; freq = 3.5; decay = 7.0`

---

## 4. Scene-by-Scene Deconstruction (30s @ 60fps)

1. **Scene 1: The Friction Hook (0:00 – 0:06)** — 3D scattered file cards (`.mp4`, `.mp3`, `.docx`, subtitles) with `Master_Orbit_Null` + 50mm DOF snapping into a single stack at `0:05.15`.
2. **Scene 2: The Core Product Reveal (0:06 – 0:14)** — `1600x980` glassmorphic canvas (`Fast Box Blur 28`), circulating dashed stroke (`time * 45`), drop event with 8-frame `6px` micro-shake + cyan radial wave (`0% -> 180%`).
3. **Scene 3: Feature Automation & Language Matrix (0:14 – 0:24)** — Dynamic connecting splines (`#3B82F6 -> #06B6D4`), audio waveform, curved bezier cursor clicking "Translate All" (`100% -> 94% -> 100%`).
4. **Scene 4: Distribution Climax & CTA (0:24 – 0:30)** — UI recedes in Z-space (`0 -> 1200`), logo scales `90% -> 100%` with tracking `20 -> 50`, 45° specular Add/Screen sweep, CTA button.

---

## 5. Blackmagic Fusion Node Graph Architecture

```
[Background_Color] (3840x2160, #0A0B0E)
         |
[FastNoise_Texture] ---> [Merge (Multiply)] (Subtle 2% film grain)
                                |
[UI_Components_3D] ---> [ImagePlane3D]
[Card_Overlays_3D] ---> [ImagePlane3D] ---> [Merge3D] <--- [Camera3D (Focal: 50mm)]
[Floating_Tokens]  ---> [ImagePlane3D]         |
                                         [Renderer3D] (Enable Z-Channel + Lighting)
                                               |
                                         [DepthBlur] (Map to Camera Z-Depth)
                                               |
                                         [SoftGlow] (Threshold: 0.65, Gain: 1.2)
                                               |
                                         [ColorCorrector] (Lift Shadows, Crush Pedestal)
                                               |
                                         [MediaOut]
```
