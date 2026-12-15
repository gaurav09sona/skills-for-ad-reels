---
name: xrpman-animation-engine
description: The XRPMan Procedural 2.5D Animation & Video Engine — build deterministic, multi-layered animated MP4s in Python (Pillow, NumPy, OpenCV, SciPy, FFmpeg) from canonical comic-book art. Covers dual-foot inverse kinematics, sprite sheets, 2.5D layer composition, particle/shader FX, cinematic camera, seamless loops, audio sync, and an automated quality gate. Use for any XRPMan animation or procedural video work.
license: MIT
compatibility: Python 3 with Pillow and NumPy required; SciPy for spline/FFT work; OpenCV and MoviePy optional. FFmpeg + FFprobe required for encoding and verification.
allowed-tools: Read Write Bash
metadata:
  version: "2.0"
  skill-author: Michael Nappier, Gemini, GPT, Remy
  last-reviewed: "2026-12-13"
---

# XRPMan Procedural 2.5D Animation & Video Engine (v2.0)

## Mission

Build deterministic, studio-grade 2.5D animated videos in Python from
canonical comic-book character and environment art — procedural kinematics,
particle shaders, and cinematic camera movement — instead of relying on
generative video services whose output cannot be reproduced or corrected.

Origin: a first experiment (GPT's sandbox, 2026-12-13) rendered and exported a
playable 10-second MP4 of XRPMan, proving the pipeline — but XRPMan slid
across the room like he was wearing magnetic boots, proving just as clearly
that translation without foot-locking is not walking. This engine exists to
teach the character how to walk. The funny failure is a useful experiment;
the pipeline works, the animation technique is what improves.

**Structure rule (owner's call):** one master SKILL.md until techniques are
proven; modularize into separate files only as each technique passes its test.

## Verified environments (2026-12-13)

| Library | GPT sandbox | Muse sandbox |
|---|---|---|
| Pillow (compositing) | ✅ | ✅ 10.2.0 |
| NumPy (procedural FX) | ✅ | ✅ 1.26.4 |
| OpenCV (image processing) | ✅ | ❌ not installed |
| SciPy (kinematics, FFT) | ✅ | ✅ 1.11.4 |
| MoviePy (composition) | ✅ | ❌ not installed |
| FFmpeg / H.264 / FFprobe | ✅ | ✅ 8.1.2 |

Re-verify your own environment before a render; never assume a library
exists because another sandbox had it.

## 1. Deterministic rendering & reproducibility

- **Seed locking:** `np.random.seed(42)` and `random.seed(42)` at the top of
  every script, so particle turbulence, noise, and camera drift are
  consistent across runs.
- **Canvas standard:** render the master canvas at **1.25×** the target
  output (1350×2400 for 1080×1920 vertical; 2400×1350 for 1920×1080) at
  **30 FPS** (60 for combat), so camera moves crop from real pixels.
- **Direct pipe encoding:** stream raw RGB frames to FFmpeg via stdin —
  no hundreds of intermediate PNGs:
  `ffmpeg -y -f rawvideo -vcodec rawvideo -s {W}x{H} -pix_fmt rgb24 -r 30 -i - -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart output.mp4`

## 2. Scene architecture — 4-layer Z-depth stack

Never animate a character pasted onto a flat single-layer background.
Composite back-to-front, premultiplied alpha:

1. **Environment** — distant sky/city/moon at 0.15× parallax; interior
   architecture and floor plane at 0.6×.
2. **Character rig & ground contact** — a soft elliptical contact shadow
   under *each* foot (alpha scales inversely with that foot's height above
   the floor), a subtle vertically-flipped floor reflection (opacity
   0.12–0.18, gradient fade), then the articulated character.
3. **Visual effects** — additive-blended (`Screen` / `Linear Dodge`)
   `#00FF00` liquidity energy, volumetric projector beams, animated HUD
   waveforms, particles, at 1.2× parallax.
4. **Cinematography** — cubic-eased virtual camera, breathing drift,
   grain, vignette (see §5).

## 3. Dual-foot inverse kinematics — killing the magnetic boots

Sliding happens when x-position translates without matched stride or contact
phases. A single bottom-center anchor is **not** foot-locking — it works only
for floating/idle poses. Walking requires each foot tracked independently as
a 2-bone chain, `Hip → Knee → Ankle`:

- **Dual contact points:** `foot_L` and `foot_R` have independent world
  coordinates.
- **Stance phase:** the planted foot's world `(x, y)` is locked to the floor
  plane — `delta_x = 0, delta_y = 0`, no exceptions. The pelvis/hip root
  advances smoothly *over* the planted foot, dipping slightly at mid-stance
  and rising at push-off.
- **2-bone analytical IK:** with thigh `L1` and shin `L2`, solve hip and knee
  angles every frame from the hip-to-foot distance so the knee bends
  naturally and the foot never detaches or stretches.
- **Swing phase:** the free foot lifts along a cycloid/parabolic arc to the
  next stride target.
- **Stride-matched translation:** the body advances only as fast as the
  stride geometry allows — translation is a *consequence* of stepping,
  never an independent linear slide.

**Secondary motion:**
- Breathing: 1.5–2.5% vertical chest scale + ~2 px shoulder rise on a
  0.25 Hz sine.
- Blinking: 4-frame eyelid swap every 3.0–4.5 s.
- Arm counter-swing: arms swing 180° out of phase with the opposite leg,
  damped sinusoidal FK.

## 4. Sprite sheets

- Slice exact bounding boxes from the sheet; normalize every frame to a
  consistent pixel height; align frames to their anchors.
- Idle/hover/gesture cycles may use a bottom-center foot anchor.
- Walk cycles must be driven by §3's dual-foot IK targets — the sheet
  supplies poses, the IK supplies ground truth.
- Canonical character art only: XRPMan's reference is his **character
  turnaround sheet** (unmasked comic character). Turnaround sheets are
  reference, never fed directly as sprites — cut clean separate poses.

## 5. Cinematic camera & easing

- **Never linear.** All camera moves use cubic ease-in-out (`3t² − 2t³`).
- The virtual camera crops/pans/zooms inside the 1.25× master canvas.
- **Breathing drift:** low-amplitude sine/Perlin drift (±3 px) so a still
  character's frame still feels alive.

## 6. Procedural shaders, particles, audio sync

- **Liquidity glow (`#00FF00`):** isolate green-dominant pixels
  (G > 200, R < 100), multi-pass Gaussian blur (r=6 and r=20), composite
  additively at ~0.6.
- **Volumetric beams:** trapezoidal gradient mask fading 0.5 → 0.0 from the
  emitter, animated scanlines `sin(y·freq + t)`, slight horizontal sine
  distortion.
- **Particles:** persistent list `[x, y, vx, vy, size, life, max_life]`;
  spawn at boots, chest emblem, floor emitters; rise with sinusoidal
  turbulence; fade as life → max_life.
- **Audio-reactive (Test 08):** per-frame RMS + FFT bands (bass 20–150 Hz,
  mids 150–2000 Hz) via NumPy/SciPy drive equalizer bars, emblem pulse, and
  camera shake on heavy beats.

## 7. Seamless loops

- Express every oscillation (breathing, scanlines, emitters, drift, walk
  cycle) as an **exact integer multiple of `2π · (frame / total_frames)`**.
- Verify frame 0 and frame N meet with no velocity jump or teleporting
  particle — mathematically and on the contact sheet.

## 8. Asset preparation (the biggest quality lever)

A renderer cannot cleanly separate a flattened image into layers. Supply:

- The environment **without** the character (hologram screens left blank so
  live data/waves render inside them in code).
- The character on a **transparent PNG**, or clean multi-frame sprite sheets.
- Canonical art from the owner's vault — his characters, drawn by him; the
  engine brings them to life, it does not redesign them.

## 9. Quality gate — mandatory before delivery

1. **FFprobe audit:** non-zero size, exact duration, target FPS, `h264`,
   `yuv420p`.
2. **6-frame contact sheet** at 0/20/40/60/80/100% of the timeline in one
   3×2 PNG; inspect visually:
   - planted feet locked, no sliding or floating;
   - limb pivots connected, no seam tearing;
   - glow enhances without washing out linework or faces.
3. **Inspect before you describe** (standing rule): report failures as
   failures. An unproven technique is labeled unproven, never "working."

## Test roadmap

| Test | Objective | Status |
|---|---|---|
| 01 | Basic MP4 rendering | ✅ Done (GPT sandbox, 2026-12-13 — pipeline proven, movement not) |
| 02 | Animated holograms & energy | PROVEN (2026-12-13: canonical chamber background + canonical XRPMan; waveform animated inside the art's own pedestal screen — frame edges measured, not eyeballed — beam shimmer, cone particles, floor reflection; ffprobe-clean) |
| 03 | Natural breathing & blinking | PROVEN on canonical art (2026-12-13: chest-pivot breathing, blink swap verified mid-blink on the real sliced layers, head tilt, measured rig) |
| 04 | Articulated arm gestures | **PROVEN** 2026-12-13 — GPT production elbow FK, PR #3 merged (audit 7/7) |
| 05 | Proper walking cycle (dual-foot IK) | Unproven |
| 06 | Multiple interacting characters | Unproven |
| 07 | Cinematic combat sequences | Unproven |
| 08 | Music-synchronized videos | Unproven |
| 09 | Full animated comic book episodes | Unproven |

Update a test's status only with a rendered, quality-gated artifact as
evidence.
