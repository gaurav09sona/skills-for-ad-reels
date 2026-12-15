---
name: davinci-saas-motion
description: Create silky-smooth SaaS product launch animations and ads in the FREE version of DaVinci Resolve using both the Edit Page and Fusion Page, with programmatic FCP7 XML timeline generation, Fusion Lua (.setting/.comp) macros, and Python automation. Based on Victor Grubbe's step-by-step SaaS animation workflow (https://youtu.be/CgNrlJ3gQsM).
---

# DaVinci Resolve SaaS Motion & Ad Skill (Free Version)

Build minimal, Apple-style SaaS product launch videos and ads in the **free version of DaVinci Resolve** using the **Edit Page** + **Fusion Page**, backed by **FCP7 XML** timelines, **Fusion Lua** (`.setting` / `.comp`) macros, and **Python** scaffolding.

> **Reference Workflows:**
> - Victor Grubbe — *How to Create SaaS Animations in DaVinci Resolve Step by Step* (`https://youtu.be/CgNrlJ3gQsM`)
> - Hope DR — *Apple Style SaaS Animation BASICS for DaVinci Resolve* (`https://youtu.be/QZKotosPM1U`)
> - Adam Blue — *Create VIRAL Apple UI Animations in DaVinci Resolve (Full Guide)* (`https://youtu.be/G6lVr813lQg`)
> - Joseph | Video Editing — *How to Edit Viral SaaS Animations in 2026* (`https://youtu.be/zWbLfFA9l8s`)
> - Ritu Solanki — *How To Create Apple's Liquid Glass in DaVinci Resolve* (`https://youtu.be/gkAA7DxpG1s`) — 4-stage beginner pipeline: Frame BG Design → BG Text Animation → Glass Effect → Finalizing
> - Casey Faris — *Fusion Explained in PLAIN LANGUAGE - DaVinci Resolve Tutorial for Beginners* (`https://youtu.be/nWv9Wn9KAvY`) — Core node-graph mental model (Background/Foreground Merge inputs, Masks, MediaOut)
> - Kevin Stratvert (Tim Seneker) — *DaVinci Resolve Fusion Tutorial – Learn Motion Graphics & VFX* (`https://youtu.be/gaFT_Kj2yeQ`) — 4 node types (Generator, Merge, Mask, Effect), Spline editor, and reusable `.setting` macro templates
> - Zane Hoyer — *Full Motion Graphics Course | DaVinci Resolve* (`https://youtu.be/6D2rR-28so4`) — 3-lesson client-grade SaaS & explainer Fusion course
> - EliableFX — *How to edit viral saas style animation in daVinci resolve* (`https://youtu.be/31q89vEtvA0`) — 71-minute end-to-end viral SaaS Fusion workflow

---

## 1. Core Principles (Free Version Compatible)

1. **60 FPS Timeline:** Always set Project Settings → Master Settings → Timeline Frame Rate to **60 fps** (1920×1080 or 3840×2160). Motion design at 60 fps is noticeably smoother than 24/30 fps.
2. **Voice-Over First (Edit Page):** Drop the voice-over (VO) on `A1` first. Use the waveform gaps to pace and trim **Fusion Composition** clips on `V1`.
3. **100% Free-Version Nodes Only:** Avoid Studio-only OFX (e.g., Magic Mask, Depth Map, Film Look Creator). Use native Fusion nodes: `Background`, `Transform`, `Blur`, `Text+` (`Follower`), `Rectangle` (corner radius), `DropShadow` / `Shadow`, `Merge`, `ImagePlane3D`, `Camera3D`, `Merge3D`, `Renderer3D`, and `AnimCurves`.
4. **Silky Spline Easing:** Never leave linear keyframes. Open **Spline** (`F9` or Spline panel), select all keyframes, press `S` (Smooth), and pull handles for fast-out / slow-in (`Ease Out` / `S-Curve`). Enable **Motion Blur** (`Settings` tab → `Motion Blur`, Quality 4–6, Shutter Angle 180°).

---

## 2. Six-Scene SaaS Ad Architecture

| Scene | Purpose | Key Fusion Nodes (Free) | Edit Page Role |
|---|---|---|---|
| **1. Hook & Hero Text** | Rotating gradient + Apple-style word-by-word text + hero icon fly-in | `Background` (4-Corner) → `Transform` (`AnimCurves` Angle 0→80°, Edges: Duplicate) → `Blur`; `Text+` (`Follower` Y-offset + Opacity); `Transform` (icon) | VO `A1` + Fusion Comp `V1` |
| **2. Problem / UI Card** | Clean rounded UI card reveal with subtle shadow | `Background` + `Rectangle` (Corner Radius) → `DropShadow`; `Transform` (Scale + Y-slide) | Trim to VO beat 2 |
| **3. Feature Showcase (3D)** | Angled UI mockups with subtle 3D camera drift | `ImagePlane3D` → `Merge3D` ← `Camera3D` → `Renderer3D` (OpenGL) | Adjustment Clip zoom/pan |
| **4. Workflow / Icons** | Sequential icon/badge pops | `sRectangle` / `sRender` or `Merge` chain with staggered `AnimCurves` | SFX risers & pops on `A2` |
| **5. Social Proof / Metrics** | Animated counter / highlight bar | `Text+` (Expression or Keyframed) + `Background` highlight | Beat-synced cut |
| **6. CTA & Logo Lockup** | Brand logo + URL + clean fade/zoom out | `Transform` + `SoftGlow` + `Background` | Music tail + final whoosh |

---

## 3. Programmatic Support (XML, Lua, Python)

### A. FCP7 XML Timeline (`generate_saas_timeline.py`)
Use `scripts/generate_saas_timeline.py` to generate a ready-to-import **60 fps FCP7 XML** (`.xml`) for DaVinci Resolve's Edit Page:
- Creates a 1920×1080 @ 60 fps sequence.
- Places 6 timed scene placeholders / Fusion Composition markers on `V1` and Adjustment Clip transition markers on `V2`.
- Import in DaVinci Resolve via **File → Import → Timeline...**

```bash
python3 scripts/generate_saas_timeline.py --output saas_ad_60fps.xml --duration 30
```

### B. Fusion Lua Macros (`.setting`)
Fusion compositions and macros are plain **Lua tables** (`.setting` or `.comp`).
- `templates/RotatingGradientBG.setting`: Drop directly into the **Fusion Page** node graph (or copy to `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Macros/` on macOS) to get the exact 4-corner rotating, blurred SaaS gradient background.

---

## 4. Step-by-Step Execution Checklist (For Future Ad Recreation)

1. **Script & VO:** Lock the 20–45s SaaS ad script and generate/import VO (`A1`).
2. **Generate XML:** Run `scripts/generate_saas_timeline.py` to build the 60 fps Edit Page skeleton, then import into Resolve.
3. **Build Fusion Scenes:** Convert each `V1` placeholder into a **Fusion Clip / Fusion Composition**, drop `RotatingGradientBG.setting` as the base, and animate `Text+` (`Follower`), UI cards (`Rectangle` + `DropShadow`), and 3D mockups (`ImagePlane3D` + `Camera3D` + `Renderer3D`).
4. **Transitions & Polish:** Add Edit Page Adjustment Clips for seamless match-cuts/zooms, enable Fusion Motion Blur, and layer subtle whooshes/clicks on `A2`.
5. **Deliver:** Render in **H.264 / H.265** (MP4, 60 fps, Best quality).


---

## 5. Apple-Style Light Mode & 2D Camera Rig (Hope DR)

For clean, Apple-style SaaS scenes:
1. **Apple White Background:** `Background` node set to `#F5F5F7` (`R: 0.961, G: 0.961, B: 0.969`).
2. **Transparent Foreground Rig:** Create a `Background` with `Alpha = 0`, chain `Merge` nodes for each element (UI Screen → Text), then `Merge` that foreground over `#F5F5F7`.
3. **4x Figma UI Exports:** Export UI cards/screens from Figma at **4x PNG** so 2D/3D camera zooms stay razor-sharp.
4. **Crisp SF Pro Text:** Use **SF Pro**, crank `Text+` Size up to fill the frame for clean rasterization, then scale down with a `Transform` node.
5. **Continuous 2D Camera Motion:** Add `Transform` nodes *after* the foreground `Merge` for camera moves—never leave a scene static. Pair an **In** move (`Ease Out` spline) with an **Out** move (`Ease In` spline) or `AnimCurves`.


---

## 6. Shape Morphing & Apple Liquid Glass (Adam Blue)

### A. Elastic Shape Morphing (`sRectangle` + `sRender` + `sTransform`)
1. Connect `sRectangle` → `sTransform` → `sRender`.
2. Link `Height` and `Width` with an expression for a square, then keyframe `CornerRadius` `0 → 1` (smoothed in **Spline**) to morph square → circle.
3. On `sTransform` (`X Size` / `Y Size`), add **AnimCurves** (`Curve: Easing`, `In: Elastic`, `Out: Elastic` or `Ease Out`, `Time Scale` / `Time Offset` or `Source: Custom`) for bouncy Apple-style motion.

### B. Liquid Glass UI Card (100% Free Nodes)
1. **Refraction:** Add a `Displace` node, connect a rounded `Rectangle` mask to its **green** input, set `Offset = -0.5`, `Refraction Strength = -0.5`, `Spread = 3`, and adjust `Light Power` / `Angle`.
2. **Masking:** Mask `Displace` with the same `Rectangle` and enable **Multiply by Mask** in Settings.
3. **Depth & Edge Highlights:** Append `DropShadow` (`Drop Distance = 0`, soft `Blur`, low `Shadow Strength`). Run the `Rectangle` through `Filter` (**Sobel**) and `Merge` it for crisp glass edge highlights, plus `BrightnessContrast` (`Gain = 0.8`, `Apply Mask Inverted`) and subtle `Blur`.


---

## 7. Organic Mesh Gradient & Viral Trailer Pacing (Joseph 2026)

1. **Organic Aura / Mesh Background (Free Fusion Nodes):**
   - Base `Background` (subtle light gray gradient).
   - Layer 3 `Polygon` / `BSpline` shapes in light, medium, and dark brand tones → `Merge` → heavy `Blur` (150–350) at ~0.5 Blend.
   - Mirror a duplicate (`Transform` with `Flip Horiz`), shift hue with `ColorCorrector` (~0.3 Blend), and add subtle `FastNoise` → `Displace` for living motion.
2. **Viral 3-Beat Trailer Flow:**
   - **Beat 1:** Minimal text pop-up + centered icon + smooth shape wipe transition.
   - **Beat 2:** Dual-side Glass UI cards popping in from left/right.
   - **Beat 3:** High-end 3D interactive showcase (`ImagePlane3D` + `Camera3D` + `Renderer3D`).


---

## 8. Dope Motions 55-Video Typography & Motion Matrix (AE → Resolve Free)

Mapped from the 55-video Dope Motions playlist (`PLpWEtUjzDQ2OkbMfAj-pGzSr92VDX__B0`) into **100% Free DaVinci Resolve Fusion** nodes:

| Style / Playlist Theme | After Effects Concept | DaVinci Resolve Free Fusion Equivalent |
|---|---|---|
| **SaaS & Minimal Text Reveals** (`8pPk9c7eSM4`, `ChIeCToetR8`, `D8aQpU9lv08`) | Position/Opacity Text Animator + Ramp | `Text+` + `Follower` (Character/Word delay) + `AnimCurves` (`Ease Out`) + `DirectionalBlur` |
| **Modern Gradient Typography** (`83p4DtMIA90`) | 4-Color Gradient + Fill | `Text+` (`Shading` → `Type: Gradient`) or `Background` (`FourCorner`) masked by `Text+` |
| **Bouncy / Elastic Text** (`i-3qIn8Xu1Y`, `WaKQkAZAMe4`, `LRazU7uNgD0`) | Overshoot / Bounce Expressions | `Transform` + `AnimCurves` (`Curve: Easing`, `In/Out: Elastic` or `Bounce`) |
| **Stretch & Rolling Typography** (`zjnMf6tpbQg`, `rPXhNDv714E`) | Scale X/Y + Motion Tile Offset | `Transform` (`Uncheck Use Size and Aspect`, animate `X Size`/`Y Size`) + `Transform` (`Edges: Wrap`) |
| **RGB Split & Glitch Titles** (`TiE1EjTkAWU`, `If7cTWXWB7I`, `7GKO_OeoEZs`) | Shift Channels + Displacement Map | 3× `ChannelBooleans` (isolate R/G/B) + `Transform` offset + `Displace` driven by `FastNoise` |
| **Smooth Trails / Echo** (`V3VWS7M6D5o`) | Echo Effect | `Trails` node (`Gain`, `Rotate`, `Blur`) — built-in to Fusion Free! |
| **3D Stylized & Glossy Intros** (`QkSvSznj6fE`, `Y3dOelMLXxU`) | 3D Extrude / Light Sweep | `Text+` (`Extrude` in Shading or `Text3D` in Free!) + `Light` / `SoftGlow` + `Renderer3D` |
| **Dynamic Strokes & Liquid** (`YNhR0E0kERg`, `pbfDlVtW-aQ`) | Trim Paths + Turbulent Displace | `Polygon` / `sRectangle` (`Length` / `Position` keyframed) + `FastNoise` → `Displace` |
| **Glowing Light Bar & Path Reveals** (`qxqdMaNfUMc`, Sheikh Sohel) | Sliding Light Bar + Track Matte + Path Glow | `Text+` masked by animated `Rectangle` (soft edge) + glowing `Background` bar (`SoftGlow`) or `Polygon` (`Write On` + `SoftGlow`) |


---

## 9. Advanced Visual FX & Apple Event Matrix (181-Video Library → Resolve Free)

Mapped from the 181-video advanced motion design playlist (`PL607g1TS2lWmbo6l61ELifyWc7dkMJzV_`) into **100% Free DaVinci Resolve Fusion** nodes:

| Effect / Playlist Category | After Effects Technique | DaVinci Resolve Free Fusion Equivalent |
|---|---|---|
| **Apple TV / Event 2025 Gradient & Spheres** (`LKPC2YllP4U`, `3eXTL1UWQaw`, `9aPPmKEuNw4`) | 4-Color Gradient + CC Sphere + Glow | `Background` (`FourCorner`) + `Shape3D` (`Sphere`) + `Camera3D` + `SoftGlow` |
| **Refracted / Sliced Glass** (`qlBge5nEMrI`, `4dbV54OiDVs`, `JUMn0TzTG1E`) | Glass / Displacement Map + Chromatic | `Displace` (`Refraction`) + `Rectangle` strip masks + 3× `ChannelBooleans` RGB shift |
| **Liquid Chrome & Metallic** (`hYNqyV2UjPM`, `9TTxjXDNOK4`, `Zy0vvceEe2s`) | CC Blobbylize + CC Glass + Curves | `CreateBumpMap` → `BumpMap` + `ColorCurves` (S-curve specular) + `SoftGlow` |
| **3D Cylinder Text & Orbit** (`8UMxRxK5Syo`, `_O4Tsn2Tq54`, `guZUky4u78g`) | CC Cylinder + 3D Camera | `Shape3D` (`Cylinder`) with `Text+` as material + `Camera3D` + `Renderer3D` |
| **Gooey Melt & Liquid Blobs** (`Shkej5W-Msg`, `xhTKjndbsaI`, `eTNxu40Gu1Y`) | Blur + Simple Choker / Threshold | `Blur` → `Bitmap` / `BrightnessContrast` (crushed Alpha contrast = metaball threshold) |
| **Slit-Scan & Kinetic Warp** (`c13_lUSzX2I`, `IvTXbHLtod4`, `9osi6TZlWZM`) | Time Displacement / Wave Warp | `GridWarp` / `CoordinateSpace` + `TimeSpeed` / `Trails` |
| **Halftone, CRT, ASCII & Heatmap** (`xiG7NrXNML0`, `5bigWiWCDRw`, `UZOj77wja_g`) | Ball Action / Colorama / Mosaic | `MosaicBlur` / `ErodeDilate` (`Circle`) + `ScanLines` + `ColorCorrector` / gradient LUT |
| **Outline Vegas Glow & Scribble** (`jmAcISprIec`, `kgtlZUpfB0w`) | Vegas / Scribble | `Filter` (`Sobel`) + `SoftGlow` or `Polygon` (`Write On` + `SoftGlow`) |

- **Full LangEase Replication Spec (AE + Fusion):** See [langease-reference.md](references/langease-reference.md) for the complete 4K/60fps design tokens (`#0A0B0E`, `#3B82F6`, `#06B6D4`), Quartic Out `cubic-bezier(0.16, 1, 0.3, 1)` physics, 4-scene choreography, and Fusion `Merge3D` + `DepthBlur` + `SoftGlow` node graph.
