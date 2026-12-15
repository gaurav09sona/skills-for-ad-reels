---
name: unwritten-stories-hyperframes-animation
description: >-
  Builds, animates, mixes, captions, reviews, and polishes complete HyperFrames
  and Three.js narrative videos from a storyboard and word-level timings. Use
  when creating or upgrading an animated video composition, refining
  cinematography/lighting/props, designing continuous thriller/mystery BGM and
  audio automation, generating fast 1-2 word retention captions, or conducting a
  full videography review.
---

# Unwritten Stories HyperFrames Animation

Build and refine narrative videos in **HyperFrames + Three.js + GSAP** from `storyboard.md`, `narration.wav`, and reviewed word timing. Use the studio's `timing.json` or the original project's `timing_words.csv`.

> **Prerequisite Skills:** When authoring or validating HyperFrames markup, timelines, or audio tracks, also follow `/hyperframes-core`, `/hyperframes-animation`, and `/hyperframes-audio`.

---

## 1. Composition Architecture & Determinism

Structure each video under `video/<slug>/composition/`:
- `index.html` — Master multi-track HyperFrames composition (`world3d`, `captions`, `narration`, `ambient`, `bgm`, discrete `sfx` clips) with audio FX chains and volume automation lanes.
- `compositions/world3d.html` — Three.js WebGL renderer, lighting rig, post-processing (`EffectComposer` + `UnrealBloomPass` + `OutputPass`), subtle noir CSS overlays (vignette, grain, `#picture-fade`, animated 2D HUD overlays).
- `compositions/captions.html` — Word-timed kinetic captions generated from the reviewed timing file.
- `scripts/` — Reuse/adapt `video/shared/` (`camera-director.js`, `pose-blender.js`, `math.js`, `textures.js`, `story-manifest.js`) alongside video-specific character rigs, `worlds.js`, and `choreography.js`.

**Core Technical Principle — Strict Determinism:**
Every camera position, character pose, rain/dust particle, light flicker, HUD fade, and prop state MUST be a pure mathematical function of timeline time `t` (driven by `hf-seek`). Never use wall-clock `requestAnimationFrame` state accumulation or unseeded `Math.random()`, which causes seek drift and frame flicker during render.

---

## 2. Cinematography, Framing & Camera Language

Apply these principles when building and reviewing `camera-director.js` and `choreography.js`:

- **Respect Stylized Geometry's Sweet Spot:** Stylized/low-poly 3D rigs look most cinematic in **medium, medium-close, silhouette, over-the-shoulder, Dutch-angle, and reflection shots**. Avoid extreme macro face close-ups that expose raw polygon edges awkwardly and break emotional immersion.
- **Motivated Camera Movement & Shot Variety:** Every dolly, pan, tilt, zoom, or Dutch roll should reflect the character's internal state (calm tracking → tightening discovery → disorienting tilt → isolated pull-back). Alternate shot sizes across consecutive scenes so contained locations never cause visual fatigue.
- **Controlled Reveal Framing:** Never let a static wide crop expose a twist (e.g., a future timestamp, a hidden name, or a face) before the narrator speaks it. Crop or angle spoiler elements out of frame first, then tilt/pan/reveal on the exact narration timestamp—while ensuring non-spoiler text never clips off the left/right edges of the 1920×1080 frame.
- **Zero Frozen Poses & Clean Prop State:** Drive continuous living micro-motion on every beat (breathing cycle, blinking, gaze shifts, subtle hand tremors). Strictly isolate prop visibility and character wardrobe per scene so duplicate props never appear simultaneously and present-day props never bleed into flashbacks/premonitions.

---

## 3. Lighting, Textures, Atmospheric Realism & Cohesion

- **Mobile-First Contrast (Never Crush to Dead Black):** Assume viewers watch on phones at 50% brightness. Dark night exteriors and low-angle shots must still read clearly through **cool/warm rim lighting**, motivated practical light pools, and wet-surface reflections.
- **Motivated Dynamic Lighting Beats:** Use light itself to tell the story—passing car headlights sweeping across blinds and interior walls, practical lamp micro-flickers synced to ominous dialogue, and color-temperature contrast (cold slate/cyan exteriors vs. harsh warm interior pools vs. cold screen glare).
- **Uniform Visual Detail Density:** Never leave hero 3D props as bare untextured geometric boxes next to crisp detailed inserts. Give every foreground prop clean canvas textures (labels, screens, UI readouts) so the entire world feels cohesive.
- **Soft, Restrained Atmosphere:** Replace hard-edged flat geometry (such as sharp solid-color puddles) with **feathered radial-gradient textures**. Keep floating particles subtle and restrained inside light cones so they read as atmospheric dust rather than bright distracting orbs. Keep post-processing (`vignette`, `grain`, `bloom`) light enough to unify the image without muddying shadows.
- **Clean Fades:** Use a dedicated `#picture-fade` overlay for smooth, deterministic opening/closing fades to black.

---

## 4. 2D Motion-Graphic Pattern Interrupts & Safe Zones

- **Break Monotony with Purposeful HUDs:** Layer minimalist HTML/CSS/SVG overlays over 3D during act transitions (brief 1.5–2.5s location/time stamps), mental deductions, archival reports, or countdowns. This resets viewer attention every 15–25 seconds without requiring new 3D sets.
- **Animate Every Overlay Smoothly:** Never hard-pop static boxes (`opacity: 0 → 1`). Use `smoothstep` fade + subtle vertical slide (`translateY`), blinking cursors, or pulsing status indicators so overlays feel like intentional motion graphics.
- **Script-Accurate Labels & End-Screen Clearance:** Ensure HUD wording never contradicts the narration. Keep the final 15 seconds clear of collisions with YouTube End Screen elements (shift captions or outro prompts away from standard End Screen card zones).

---

## 5. Continuous, Evolving BGM & Broadcast Audio Mix

**Why Continuous + Evolving Matters:** Thin low-sample-rate mono loops with flat multi-minute RMS plateaus feel monotonous and drain tension, while accidental silent gaps baked into the music file fight the edit's timing.

- **BGM Spec & Architecture (`bgm_*.wav`):**
  - Generate or master at **44.1 kHz, 16-bit Stereo** (wide spatial depth, crisp high-end overtones).
  - Maintain a **continuous harmonic bed** with **zero accidental dead-silent gaps baked into the WAV**—let `index.html`'s `data-automation` lane serve as the single source of truth for intentional 1–2s dramatic dropouts.
  - **Evolve Every 20–40 Seconds Across Acts:** Shift instrumentation, rhythmic pulse, harmonic dissonance, and filter openness by act (e.g., sparse noir motif → inquisitive rhythmic pulse → suspended glassy tension + clock-like ticks → claustrophobic minimal dialogue bed → thematic climax fusion → haunting solo coda).
  - **Voice-First Midrange Carve:** Apply a subtle `-3 dB` pocket around `1.2–3.5 kHz` so stereo music wraps around the narrator without competing for intelligibility.
- **Master Mix & Automation (`index.html`):**
  - **Narration FX Chain:** Highpass (`~65 Hz`) to remove rumble + gentle compression (`~2.2:1`) + true-peak limiter (`-4 dB` ceiling) for consistent, clear vocal presence.
  - **Dynamic Ducking & Silence Dropouts:** Automate BGM and ambience down during quiet or whispered lines, and drop BGM/ambience cleanly to `0` for `1–2.5s` right on peak reveals before fading back in.
  - **Discrete Retimed SFX:** Slice and align individual SFX impacts (footsteps, locks, vibrations, ambient shifts, disconnects) to exact frame/word timestamps rather than relying on an unaligned long stem.

---

## 6. Fast 1–2 Word Retention Captions (`compositions/captions.html`)

Long 5–7 word subtitle bars slow reading cadence and let eyes drift. Use fast **1–2 word kinetic captions** generated directly from the reviewed word timing:

1. **Token Normalization Pre-Pass:** Rejoin split transcription tokens before grouping (e.g., `11` + `.24` → `11:24`, hyphenated compounds like `rain` + `-slicked` → `rain-slicked`).
2. **Strict 1–2 Word Grouping Rule:**
   - Measure each word's alphanumeric length (excluding punctuation).
   - Never exceed **2 words** per caption card, and never group across hard sentence boundaries (`. ! ?`) or silence pauses `> 0.35s`.
   - **Short words (`1–3` letters):** Always pair with an adjacent word so tiny connectors are never stranded alone—prefer pairing forward with the **next word**; if at the end of a clause/sentence, attach to the **prior word** (if the prior card is still 1 word).
   - **Long words (`4+` letters):** When surrounded by `4+` letter words (or separated by a clause/pause), display the word **alone** as a single high-impact card.
3. **Retention Styling & Motion:**
   - Large, bold typography (`~64px`, heavy sans-serif) in a compact high-contrast dark pill, positioned cleanly in the lower safe zone (with an `.end-screen` shift during the final 15 seconds).
   - Subtle `~0.06s` scale pop-in (`0.94 → 1.00`) on each card swap for crisp rhythmic feel.
   - Highlight the active spoken word in an accent tone (e.g., amber-gold) on 2-word cards and key reveal words.

---

## 7. Visual & Motion Verification Loop (Never Review Code Alone)

Before considering any build or polish pass complete:

1. **Validate:** Run `hyperframes check` and confirm zero errors or determinism warnings.
2. **Inspect Contact Sheets Across All Acts:** Render snapshots covering all acts, including **paired frames 1.5–2.0s apart** inside slower scenes to confirm real motion. Audit against all 9 videography pillars:
   - Framing & composition
   - Camera language & pacing variety
   - Lighting & mobile legibility
   - Color, texture cohesion & post-processing
   - Character acting & continuity
   - Twist control & narrative accuracy
   - Typography, HUD animation & safe zones
   - Audio mix, ducking & silence dropouts
   - Technical determinism & fades
3. **Fix & Re-Verify:** Address all Critical and High-Impact visual/audio issues, then re-render before/after snapshots to prove every fix visually.
4. **Motion Test Clips Before Full Render:** Render two short 15–20s test clips (e.g., Cold Open + Climax) to verify real-time camera pacing, caption cadence, and narration-vs-BGM balance before running a full-length export.
