---
name: motion-reel-kit
description: Turn any narrated video or script into a 100% full-screen motion graphics video in the signature "Reel Kit" modular house style. Features a warm graph-paper canvas, kinetic narration captions, halftone-shadow props, stamped red accents, a continuous cartoon host character, skeuomorphic physical props, and structured scene-building recipes. Designed by Shyamal Joshi.
author: Shyamal Joshi
designer: Shyamal Joshi
version: 1.0.0
license: MIT
---

<!-- 
  =============================================================================
  DESIGNED & DEVELOPED BY SHYAMAL JOSHI
  Motion Graphics & Motion Design Skills Architecture
  Copyright (c) Shyamal Joshi. All Rights Reserved.
  Licensed under the MIT License.
  =============================================================================
-->

# Reel Kit: Character & Paper UI Motion System

A complete modular design system and production pipeline for generating 100% full-screen, narration-synchronized motion graphics reels.

**Visual Aesthetic:** Warm graph-paper grids, bold black ink grotesque typography, high-contrast italic serif red accents, hard-edged halftone drop shadows, skeuomorphic mechanical props (time-clock machines, dials, flip counters, setup cards), and an animated cartoon host that guarantees narrative continuity.

---

## 0. Non-Negotiable Core Rules

1. **100% Motion Graphics:** First frame to last frame is designed motion graphics. No original video footage, webcam feeds, or partial overlays. Only the voiceover audio survives.
2. **Full-Frame Canvas:** Every scene is composed as a complete, edge-to-edge environment.
3. **Persistent Continuity:** Persistent stage zones (host character, section tags, step indicators, progress machines) maintain visual memory across cuts rather than resetting.
4. **Scene Length:** 3 to 10 seconds per scene. Scene cuts land precisely on natural speech clause boundaries.
5. **Direct Visual Illustration:** Every prop on stage directly visualizes what is spoken at that second.
6. **Technical Standards:**
   - Default Resolution: 1080×1920 (9:16 vertical; responsive scaling down to 720×1280).
   - Framerate: 30 fps (or 60 fps for ultra-smooth playback).
   - Video Codec: H.264 (`libx264`), `yuv420p`, CRF 14–16, `-movflags +faststart`.
   - Audio Codec: AAC, 192 kbps, 48 kHz stereo.

---

## 1. Canvas Architecture & Spatial Zones (9:16)

```
┌───────────────────────────────────────────────┐ 0%
│  SAFE ZONE (Top Margin)                       │ 0% – 5%
├───────────────────────────────────────────────┤ 5%
│  HEADER STRIP: // 03 - STEP 1       STEP 2/6  │ 5% – 9%
├───────────────────────────────────────────────┤ 9%
│  KINETIC CAPTION ZONE                         │ 12% – 24%
│  Word-by-word spoken phrase (max 2 lines)     │
├───────────────────────────────────────────────┤ 24%
│  HEADLINE ZONE: Big Stamped Caps + Red Accent │ 28% – 38%
├───────────────────────────────────────────────┤ 38%
│                                               │
│  HERO STAGE ZONE                              │ 38% – 70%
│  (Window, Code Card, Phone, Dial, App Grid)   │
│                                               │
├───────────────────────┬───────────────────────┤ 70%
│  PERSISTENT PROPS     │  HOST CHARACTER       │ 72% – 95%
│  (Timecard Machine /  │  (Flat cartoon host,  │
│   Setup Card / Dial)  │   cropped at bottom)  │
├───────────────────────┴───────────────────────┤ 95%
│  SAFE ZONE (Bottom Margin)                    │ 95% – 100%
└───────────────────────────────────────────────┘
```

- **Content Safe Area:** Left-aligned to `x = 12%` (~130 px on 1080p).
- **Hero Prop Sizing:** Props fill 80% to 92% of canvas width, tilted 1° to 4° for an organic desk feel.

---

## 2. Color System & Surface Tokens

| Token Name | Hex Code | Purpose & Application |
|---|---|---|
| **Canvas Cool** | `#EEEFE9` | Primary background canvas (graph-paper off-white) |
| **Canvas Warm** | `#E0D9C9` | Alternate background for complex tutorial/process scenes |
| **Ink Black** | `#181204` | Headlines, outlines, primary body copy |
| **Signal Red** | `#EF3914` | High-priority accents, italic serif keywords, rubber stamps, circular hand-drawings |
| **Paper Card** | `#EEE3D1` | Tactile paper components, tickets, invoices, forms |
| **Highlight Peach** | `#EFD3BE` | Active row highlight on lists, selection background |
| **Dark Window** | `#252523` | Code editors, terminal windows, laptop displays |
| **Brass Trim** | `#BF9A3F` | Mechanical clock rings, stopwatch rims, dial markers |
| **Folder Blue** | `#7FBEF4` | File system icons, project directory tags |
| **Success Green** | `#4CAF6A` | Checkmarks, positive indicators, progress meters |

### Palette Discipline:
- Maintain one dominant warm neutral canvas per scene.
- Exactly one red accent per scene.
- The final Call to Action (CTA) scene floods the entire canvas with Signal Red (`#EF3914`).

---

## 3. Typography Hierarchy

1. **Kinetic Caption Line (Narration):**
   - Clean grotesque sans (Space Grotesk / Inter), 56–64 px, sentence case, max 2 lines.
   - Key spoken words swap into high-contrast **italic serif** (Instrument Serif / Playfair) in Signal Red (`#EF3914`).
   - *Example:* "Set it up in *ten minutes,* once."
2. **Headline:**
   - Ultra-heavy black grotesque (Archivo Black / Anton), ALL CAPS, tight tracking (-2%), 72–84 px.
   - Paired with a halftone-dot drop shadow (offset 6 px down-right).
   - One word recolored red with a hand-drawn red dotted underline.
3. **Mono Labels & Eyebrows:**
   - JetBrains Mono / IBM Plex Mono, 22–26 px, muted ink (`#555555`).
   - Format: `// 03 - STEP 1 - DESKTOP SETUP`, file names, timestamps.
4. **Step Counter:**
   - Monospace caps in top-right header: `STEP 2/6` with the current step in red.
5. **Handwritten Red Annotations:**
   - Italic script in red, rotated -4° to -7°, paired with hand-drawn SVG arrows.
   - *Example:* *not this*, *everyone forgets this*.

---

## 4. Surfaces, Textures & Skeuomorphic Props

- **Grid Background:** Fine 40 px graph-paper grid lines at 4% opacity over warm off-white canvas.
- **Halftone Shadows:** Every window, card, badge, and phone casts a hard dot-pattern shadow (dot pitch 3–4 px, ink at 70% opacity, no Gaussian blur).
- **Tactile Props:**
  - **Time-Card Clock Machine:** Bottom-left brass clock with mechanical digital readout. Time ticks scene-by-scene (`09:30` → `09:45` → `10:15`).
  - **Setup Ticket / Card:** Skeuomorphic card with barcode and checklist rows; ticks get stamped with red checkmarks as steps complete.
  - **Mechanical Keycaps:** 3D-styled chunky keycaps (`ENTER`, `TAB`) with responsive press-down animation.
  - **Double-Border Rubber Stamps:** Rotated 10° to 20°, distressed texture, all caps (`VERIFIED`, `AUTOMATED`, `FIXED`).

---

## 5. Animation Physics & Timing Specifications

| Animation Event | Easing Curve | Duration | Behavior |
|---|---|---|---|
| **Caption Words** | `power2.out` | 0.18–0.22 s | Word-by-word reveal + 8 px vertical rise |
| **Headline Slam** | `power3.out` | 0.35 s | Scale `1.15 -> 1.0` with slight tilt settling |
| **Hero Prop Enter** | `power3.out` | 0.50 s | Slide from below with 3° rotation, followed by slow 1% push-in |
| **Rubber Stamp** | `back.out(1.6)` | 0.28 s | Scale `1.6 -> 1.0` with 2-frame screen impact vibration |
| **Red Mark Draws** | `linear` | 0.40–0.60 s | SVG `stroke-dashoffset` drawing an ellipse or strike-through |
| **Mechanical Ticks** | `steps(1)` | Immediate | Clocks and counters flip with stepped precision |

---

## 6. Modular Scene-Building Recipes

### Recipe 1: Step Scene
1. Header displays `// NN - STEP X - [TOPIC]` and `STEP X/Y`.
2. Word-by-word caption appears with stressed word in red serif italic.
3. Heavy headline slams down with halftone shadow and red underline.
4. Hero UI mockup slides in (Finder, Code Editor, Browser, Terminal).
5. Red SVG arrow or hand-drawn circle highlights the exact target element.
6. Host points toward the mockup; time-card clock advances.

### Recipe 2: The "Don't Do This" Warning Scene
1. Header: `// WARNING · THE COMMON MISTAKE`.
2. Browser/App mockup appears.
3. Giant red `✕` draws across the screen with a distressed stamp.
4. Handwritten annotation appears: *never do this*.
5. Host displays skeptical/warning expression.

### Recipe 3: Payoff & Benchmark Result Scene
1. Headline with giant number counters counting up rapidly.
2. Two or three tilted phones side-by-side displaying live outputs.
3. Green verified badges pop in with `back.out` easing.
4. Host character celebrates with both hands raised.

### Recipe 4: Final Call to Action (CTA) Scene
1. Full-frame Signal Red (`#EF3914`) canvas wipe.
2. High-contrast white and ink headline: `COMMENT "KEYWORD"`.
3. Animated paper airplane sweeps across frame leaving a dotted trail.
4. Host character points upward toward the keyword chip.
5. All persistent progress props display 100% completed state.

---

## 7. Technical Export & FFmpeg Commands

```bash
# 1. Render scene frames to high-bitrate H.264 MP4
ffmpeg -framerate 30 -i frames/frame_%05d.png \
  -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p \
  -movflags +faststart scene_01.mp4

# 2. Concat multiple scenes with master voiceover track
ffmpeg -f concat -safe 0 -i scenes.txt -i master_narration.wav \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest final_reel.mp4
```

---

## 8. Quality Assurance Checklist

- [ ] Zero raw footage or webcams anywhere in the cut.
- [ ] Every scene runs between 3 and 10 seconds.
- [ ] Every spoken key noun or number has a corresponding visual landing within 0.15 s.
- [ ] Palette strictly matches tokens; exactly one red accent per normal scene.
- [ ] Host character rig blinks, speaks, and gestures in rhythm with narration.
- [ ] Persistent props (clock, step counter, header) advance continuously across cuts.
- [ ] Final scene triggers the full-bleed red CTA with 100% completed status.

<!-- Designed by Shyamal Joshi | Motion Graphics & Design Skills -->
