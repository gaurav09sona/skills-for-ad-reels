---
name: cinematography-transitions
description: Studio-grade extreme motion graphics, multi-layer 3D/2D animation, volumetric lighting, particle physics, audio-reactive dynamics, 10 composable animation presets, seamless videographer transitions, and 10-point Motion QC for Remotion, Three.js, HyperFrames, and hybrid AI video.
---

# Cinematography, Extreme Motion Graphics & Seamless Transitions Skill

Never build videos that feel like slideshows, static zoom-in/out images, plain popping text, or repetitive linear templates. Every video must feel like a **professional motion design studio production** combining 2D, 3D, cinematic camera movement, volumetric lighting, particle atmosphere, audio-reactive dynamics, and purposeful storytelling.

> **Creative Discipline (Boldness With Restraint):** Extreme motion graphics does NOT mean piling chaotic effects on top of each other. Be bold, expressive, layered, and cinematic — while always protecting **storytelling clarity, readability, visual hierarchy, and technical accuracy**.

---

## 1. Multi-Layer Scene Life Law (Zero Dead Static Scenes)

Every scene must breathe across independent motion layers (NEVER move every object with the same curve or freeze the frame):
1. **Living Background Layer:** Subtle animated 3D perspective depth grid (`<DynamicDepthGrid />`), volumetric god-ray drift, or soft radial light shift.
2. **Hero 3D / Visual Subject:** Rotates, splits, reveals internals, morphs, or performs realistic coupled mechanical movement with real mass and momentum.
3. **Supporting Visual Elements:** Technical HUD rings (`<AnimatedDataRing />`), callout leaders, and secondary components move on independent offset timings.
4. **Planned Cinematic Camera:** Continuous monotone-cubic orbital dolly, push-in/pull-out, parallax drift, dynamic FOV rack (`camera.updateProjectionMatrix()`), and subtle rack-focus / breathing.
5. **Atmospheric Particles & Volumetric Lighting:** `<StudioParticleField />` (`float`, `attraction`, `dispersion`, `energyTrail`, `morphSphere/Helix/Ring`) + `<VolumetricLightRig />` sweeping highlights across curved surfaces.
6. **Kinetic Typography Layer:** `<KineticHeadline />` (character-masked reveals, dynamic tracking expansion, word-synced audio emphasis) cleanly separated inside the **9:16 Universal Safe Zone**.

---

## 2. The 7-Stage Cinematic Visual Story Arc

Every episode structures visual scale, perspective, lighting, and object movement into 7 purposeful beats (never repeat the exact same static layout every scene):
1. **Immediate Visual Opening (Frame 0):** Bold hero framing + sweeping strip-light + zero fade-from-black.
2. **Strong Visual Hook (0 to 2.5s):** Dramatic motion event, scale contrast, or anticipation action matching the spoken hook.
3. **Build-Up:** Camera accelerates smoothly (speed ramp) + lighting/particles build energy.
4. **Main Visual Reveal:** Hierarchical 3D split/explode, morph transformation, or cross-section reveal.
5. **Detail Exploration:** Macro telephoto push-in (`FOV 24 deg to 29 deg`) with coupled physics and single-focus callouts.
6. **Dynamic Seamless Transition:** In-camera Z-depth push-through, iris blade wipe, liquid morph mask, shutter slice, or match-cut on velocity.
7. **Satisfying Visual Conclusion:** Magnetic snap reassembly / camera recoil settle + perspective spec lock + clean closing brand mark.

---

## 3. Studio Animation Physics & Principles (`lib/motion-engine/physics.ts`)

Use our reusable deterministic motion engine (`lib/motion-engine/`) instead of hand-writing linear interpolations:
- **Analytical Damped Springs:** `springPhysics(frame, start, { mass, stiffness, damping })` — heavy parts settle slower and cleaner; lightweight parts carry lively micro-overshoot.
- **Anticipation & Follow-Through:** `anticipationMove()` counter-pulses before major releases or launches.
- **Overlapping Action Cascades:** `staggerWave()` launches assemblies sequentially (never all parts in lockstep!).
- **Volume-Preserving Squash & Stretch:** `squashStretch(frame, contactFrame)` on physical snaps and mechanical locks.
- **Speed Ramping & C1 Spline Cameras:** `speedRamp()` + `monotoneSpline()` + `cameraBreathing()`.

---

## 4. Audio-Reactive Animation (`lib/motion-engine/audio-reactive.ts`)

Extract deterministic per-frame spectral envelopes from `vo_master.mp3` / `mix_master.wav` via `scripts/extract_audio_envelope.py` (`audio/envelope.json`), then read `sampleAudioEnergy(envelope, frame, 60)`:
- **Voice Mid Energy (`mid`):** Drives subtle kinetic typography emphasis and narrative callout glow.
- **Bass & Onset Transients (`bass`, `onset`):** Drives volumetric light pulse, subtle camera impact recoil, and particle burst velocity.
- **Treble (`treble`):** Drives specular particle shimmer.
- *Rule:* Only bind audio reactivity where it enhances storytelling — never let frantic pulsing distract from technical clarity.

---

## 5. 10 Composable Animation Presets (`lib/motion-engine/presets.ts`)

Combine and customize via `customizePreset(id, overrides)` — never treat presets as rigid templates:
1. `cinematicIntro` · 2. `extreme3DReveal` · 3. `futuristicTechnology` · 4. `scientificExplainer` · 5. `dynamicProductShowcase` · 6. `macroDetailExploration` · 7. `kineticTypography` · 8. `particleExplosion` · 9. `seamlessMorphing` · 10. `cinematicOutro`.

---

## 6. Seamless Transitions & J-Cut / L-Cut Audio Continuity

- **Visual Transitions (`<DynamicTransitionOverlay />`):** `zDepthPushThrough`, `irisBladeWipe`, `liquidMorphMask`, `geometricShutterSlice`, `radialZoomBlur`, `cameraFlashLeak`, plus geometric **Match Cuts** on shape/velocity. Ban plain slideshow dissolves.
- **J-Cut (Audio Leads Visual 0.15s to 0.35s):** Mechanical clicks, air whooshes, or next narration beat begin just before visual acceleration.
- **L-Cut (Audio Trails Visual):** Glass shimmer or ambient resonance decays naturally into the next beat.
- **Tactical Micro-Silence:** Drop ambient sound `0.15s to 0.25s` right before the climax snap for maximum impact.

---

## 7. Mandatory 10-Point Animation Quality Control (`scripts/qc_motion.mjs`)

Run `npm run qc:motion -- <video.mp4>` on every rendered master AND visually review stills + 1 FPS contact sheet before declaring `SHIP`:
1. No stiff/linear mechanical motion · 2. Every moving object has narrative purpose · 3. Transitions feel seamless (never abrupt/choppy) · 4. Dynamic camera path (never monotonous) · 5. Zero prolonged static frames (`<= 1.5s` max hold verified mathematically) · 6. Zero overlapping/colliding elements · 7. Clean depth/motion blur · 8. Comfortable 9:16 Safe Area framing · 9. Visual consistency across all beats · 10. Motion directly amplifies narration and audio dynamics.
