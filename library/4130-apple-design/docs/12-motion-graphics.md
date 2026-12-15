# 12 — Motion Graphics

← [SKILL.md](../SKILL.md)

**Image libraries for this doc — 82 references:**
- [`assets/11-motion-graphics/`](../assets/11-motion-graphics/) — 46 refs, the output vocabulary
- [`assets/12-motion-craft/`](../assets/12-motion-craft/) — 15 refs, the process and spec vocabulary
- [`assets/09-motion-principles/`](../assets/09-motion-principles/) — 21 refs, shared physics (curves, springs, graph editor, the 12 principles)

This is the longest doc in the skill because motion graphics is where the most decisions per second are made. **Read §1 before anything else** — the single most common failure is applying UI-animation parameters to a linear film piece, or vice versa.

---

## 1. Motion graphics is not UI animation

They share a physics intuition and nothing else. Confusing them is the primary failure mode.

| Dimension | UI animation | Motion graphics |
|---|---|---|
| **Ownership** | The user owns the timeline | The director owns the timeline |
| **Trigger** | A gesture or state change | A playhead |
| **Interruptible** | **Mandatory** | Impossible and irrelevant |
| **Driver** | Springs with velocity handoff | Authored curves on a graph editor |
| **Duration per event** | 0.15–0.4s | 0.4–2.0s per beat |
| **Total duration** | Instantaneous, invisible | 15s–3min, deliberately perceived |
| **Camera** | None — the viewport is fixed | A primary expressive tool |
| **Depth** | Implied by material and shadow | Often literal 3D with real light and refraction |
| **Success test** | The user didn't notice it | The viewer felt something |
| **Rhythm** | Per-interaction, no global tempo | Global tempo; beats land together |
| **Sound** | Short functional ticks | Scored, designed, mixed |
| **Accessibility** | `prefers-reduced-motion` is a hard requirement | Provide a reduced/static alternative cut |

**What carries across both:** nothing is linear, nothing is arbitrary, weight is implied by every move, and overshoot must be earned by momentum.

Reference: [`assets/12-motion-craft/motion-system-spec-01…05`](../assets/12-motion-craft/) show how studios document motion for handoff — timing tables, curve specs, and layer breakdowns alongside the frames.

---

## 2. The Apple motion-graphics character

Six traits define the look. A piece missing three or more will not read as Apple regardless of how clean the typography is.

### 2.1 Confident slowness
Apple moves are slower than instinct suggests. A product rotating into frame takes 1.2–2.0s, not 0.5s. Slowness communicates mass and confidence; speed communicates urgency and cheapness. **But slow motion must still ease out hard** — a slow linear move is deadly.

### 2.2 Single-idea frames
One thing happens at a time. A product appears; *then* the type arrives; *then* the camera settles. Apple almost never animates three unrelated elements simultaneously. When elements do move together, they move as one system with one curve.

### 2.3 Deceleration bias
Most Apple moves are 80% deceleration, 20% acceleration — objects arrive from somewhere already moving and settle into place. Symmetric ease-in-out reads as generic; heavy ease-out reads as Apple.

### 2.4 Physical light
Every surface reacts to a light source. Specular sweeps travel across product edges. Glass refracts. Shadows soften as things rise. Flat vector shapes with no lighting response read as generic motion-design, not Apple.

### 2.5 Restraint in palette
Two or three colors on screen at once, usually near-monochrome plus one accent. See the gradient references: even the expressive backgrounds ([`gradient-mesh-bg-*`](../assets/11-motion-graphics/)) stay within analogous hue ranges.

### 2.6 Breathing space before and after
Hold frames matter. A reveal lands and then holds, still, for 0.6–1.2s before the next beat. The stillness is what makes the motion legible. Wall-to-wall movement reads as a screensaver.

---

## 3. Timing, tempo & structure

### 3.1 The beat grid
Build the piece on a tempo, even without music. A common Apple-style grid at 24fps:

| Unit | Frames @24fps | Seconds | Use |
|---|---|---|---|
| Accent | 6f | 0.25s | Small element arrives, a highlight sweeps |
| Half beat | 12f | 0.5s | Secondary element, type line |
| **Beat** | **24f** | **1.0s** | **One idea lands** |
| Bar | 96f | 4.0s | One complete statement + hold |
| Section | 192–288f | 8–12s | A full narrative movement |

Every keyframe lands on a grid subdivision. Off-grid keyframes are the difference between a piece that feels composed and one that feels assembled.

### 3.2 Duration reference

| Event | Duration |
|---|---|
| Element fade in | 12–18f (0.5–0.75s) |
| Element fade out | 8–12f (0.33–0.5s) |
| Type line arrival | 16–24f (0.66–1.0s) |
| Product rotation (90°) | 36–48f (1.5–2.0s) |
| Camera push-in | 48–96f (2–4s) |
| Full-screen wipe transition | 20–30f (0.83–1.25s) |
| Logo reveal (complete) | 60–96f (2.5–4s) |
| Hold after a beat lands | 14–30f (0.6–1.25s) |
| Cross-dissolve between scenes | 12–20f (0.5–0.83s) |

### 3.3 Overlap and offset
Never start two related elements on the same frame. Offset by 2–6 frames — enough to create a cascade, not enough to read as separate events. This is the motion-graphics analogue of UI stagger, at roughly double the interval.

**Offset ladder for a three-line title block:**
- Line 1 at frame 0
- Line 2 at frame 4
- Line 3 at frame 8
- All settle by frame 26

### 3.4 Anticipation and follow-through
From the classical principles ([`assets/09-motion-principles/animation-principles-*`](../assets/09-motion-principles/)) — used **sparingly** in an Apple context:

- **Anticipation:** a 2–4 frame counter-move before a fast action. Legitimate for a snappy UI-in-film moment; too cartoonish for a product hero shot.
- **Follow-through:** secondary elements settle 3–6 frames after the primary. A card lands, its shadow settles two frames later. This is always correct.
- **Squash and stretch:** essentially never in Apple product work. Acceptable only in playful/child-oriented contexts, and then at under 5% deformation.

---

## 4. Kinetic typography

References: [`assets/02-typography/kinetic-type-01…05`](../assets/02-typography/), [`assets/11-motion-graphics/title-sequence-*`](../assets/11-motion-graphics/), [`logo-reveal-*`](../assets/11-motion-graphics/).

### 4.1 The four permitted type entrances

| Entrance | Spec | Feel |
|---|---|---|
| **Fade + rise** | Opacity 0→1, translateY +16→0px, 18f, `cubic-bezier(0.32,0.72,0,1)` | The default. Calm, premium. |
| **Mask reveal** | Text static; a rectangular mask wipes from one edge, 20f, ease-out | Editorial, confident, very Apple |
| **Blur resolve** | Blur 12px→0, opacity 0.3→1, scale 1.02→1.0, 24f | Cinematic, works over imagery |
| **Character cascade** | Per-character fade+rise, 2f offset each | Energetic. Cap at ~14 characters. |

### 4.2 Prohibited type entrances
Typewriter effects, letter spinning/flipping, bounce-in per character, elastic overshoot on text, rotation on entry, random-order character reveals, 3D flip-in. All read as template motion.

### 4.3 Type exits
Almost always simpler than the entrance: fade out over 10–14f, optionally with a −8px drift continuing the entry direction, or a mask wipe in the same direction as the reveal. **Never** reverse a cascade — exits do not need personality.

### 4.4 Tracking animation
Animating tracking from +0.05em to the correct value over 20f as text fades in gives a subtle "settling" quality used in high-end title work. Use it once per piece, on the primary title, not on every line.

**Never animate `font-size` or `font-weight`.** Scale the container; cross-fade between two pre-rendered weights if a weight change is required.

### 4.5 Type on screen — layout in motion
- Type entering over footage needs a scrim or a blur-behind panel. Contrast must hold on the *worst* frame of the shot, not the best.
- Keep type in the frame's safe area: 5% from all edges minimum, 10% for broadcast.
- Hold a title on screen for **minimum reading time + 0.5s**: roughly `(word count / 3) seconds + 0.5s`.
- A title that is still animating cannot be read. The reading clock starts when motion stops.

---

## 5. Logo & brand reveals

References: [`assets/11-motion-graphics/logo-reveal-01…05`](../assets/11-motion-graphics/), [`keynote-reveal-01…06`](../assets/11-motion-graphics/).

### 5.1 The Apple-style logo reveal structure

| Beat | Frames | Content |
|---|---|---|
| 1. Empty | 0–12 | Black or a single clean gradient. Stillness first. |
| 2. Arrival | 12–48 | The mark resolves — mask wipe, blur resolve, or a light sweep that reveals as it passes |
| 3. Settle | 48–60 | The mark holds absolutely still. Any residual motion here kills it. |
| 4. Wordmark | 54–78 | Wordmark fades in beneath, offset so it overlaps the settle |
| 5. Hold | 78–110 | Full lock-up, motionless, 1.3s+ |
| 6. Out | 110–126 | Single fade or a light sweep out |

Total: ~5.25s at 24fps. Compress to 3s by shortening holds, never by speeding up the arrival.

### 5.2 The specular sweep
The single most Apple device in the logo-reveal vocabulary:

- A soft elongated highlight (a white gradient band, 15–25% of the mark's width, feathered ~40%) travels across the mark.
- Duration: 24–36f. Angle: 15–30° off vertical, traveling left→right.
- Peak opacity 40–70% in `screen` or `add` blend mode.
- It should **reveal**, not just decorate: use it as an animated mask so the mark becomes visible in the sweep's wake.

### 5.3 Rules
- The mark never rotates, bounces, or squashes.
- The mark never assembles from particles unless the brand is explicitly about particles.
- The final lock-up frame must be **pixel-identical** to the static brand asset.
- One idea. A mark that sweeps *and* scales *and* fades *and* has a particle trail is four ideas.

---

## 6. Gradients, backgrounds & ambient systems

References: [`assets/11-motion-graphics/gradient-mesh-bg-01…05`](../assets/11-motion-graphics/), [`siri-orb-01…05`](../assets/11-motion-graphics/), [`liquid-morph-01…05`](../assets/11-motion-graphics/), [`particle-system-01…05`](../assets/11-motion-graphics/).

### 6.1 Animated mesh gradients
The default Apple ambient background.

| Property | Spec |
|---|---|
| Colors | 3–5 stops, **analogous hues only** (e.g. indigo → blue → teal). Complementary pairs read as generic stock. |
| Movement | Control points drift on independent slow sine waves, 8–20s per cycle, no two the same period (prevents visible looping) |
| Amplitude | Small — 5–15% of frame dimension. Large drift reads as a lava lamp. |
| Saturation | Moderate. Push luminance range rather than saturation for depth. |
| Grain | **Add 1–3% film grain or dithering.** Smooth gradients band badly in 8-bit delivery; grain is the fix. |
| Bit depth | Render and grade in 10-bit or higher wherever the pipeline allows |

### 6.2 The orb / energy sphere (Siri pattern)
- Base: a radial or conic multi-stop gradient, 5–7 stops, on a sphere or disc.
- Rotation: conic gradient rotates slowly, 6–12s per revolution.
- Breathing: scale oscillates 0.98 ↔ 1.02 on a 3–4s sine — never a linear pulse.
- Reactivity: when representing listening/processing, amplitude maps to input level, but **smoothed** — raw audio amplitude is jittery and reads as cheap. Low-pass it over ~120ms.
- Bloom/glow: a soft outer glow at 20–40% opacity, 1.5–2× the orb radius.
- Never: hard edges, visible polygon facets, or a constant-speed spin with no variation.

### 6.3 Liquid morphs and metaballs
References: [`liquid-morph-*`](../assets/11-motion-graphics/).

- Surface tension is the whole effect. Blobs merging must **neck** — a thin bridge that thickens — not simply overlap.
- Timing: merges are slow (30–50f), separations are faster (18–30f), because separation is a release of tension.
- Material: give it a real shader — refraction, a specular highlight, and a slight subsurface tint. A flat-colored blob reads as a 2010 illustration.
- Relate it to Liquid Glass ([06 — Materials](06-materials-liquid-glass.md)): the same IOR and edge-lightening language should carry between the UI and the film.

### 6.4 Particle systems
References: [`particle-system-*`](../assets/11-motion-graphics/).

Apple uses particles rarely and quietly. When used:
- **Low count, high quality.** Hundreds, not hundreds of thousands. Each particle should be a soft round bokeh, not a hard dot.
- **Depth of field is mandatory.** Foreground particles blurred, mid-ground sharp, background blurred. Uniformly sharp particles look like a screensaver.
- **Slow drift**, 10–30s traversal, with slight turbulence. No fast swarms.
- **Never** assemble a logo or product from particles. That's a stock-template move.
- Opacity range 10–50%. Particles are atmosphere, not subject.

### 6.5 Grain, bloom and finishing
| Effect | Amount |
|---|---|
| Film grain | 1–3%, animated (static grain reads as dirt on the lens) |
| Bloom on highlights | Threshold high — only genuine speculars bloom; 10–25% intensity |
| Chromatic aberration | 0–1px at frame edges only, if at all |
| Vignette | Very subtle, 5–12% darkening at corners |
| Motion blur | **On, always**, at a 180° shutter (0.5 frame). Motion graphics without motion blur strobes. |

---

## 7. 3D, product renders & glass in motion

References: [`assets/11-motion-graphics/3d-product-render-01…05`](../assets/11-motion-graphics/), plus [`assets/04-materials-glass/`](../assets/04-materials-glass/).

### 7.1 Lighting a product shot
| Light | Spec |
|---|---|
| Key | Large soft area light, overhead and slightly front. Size ≥ 2× the subject — this is what produces soft-edged speculars. |
| Fill | 15–25% of key, opposite side, keeps shadow interiors readable rather than crushed |
| Rim / edge | Behind and above, separating the product from the background. This is the signature Apple hardware edge highlight. |
| Environment | A real HDRI, even if the background is a flat gradient. Reflections need something to reflect; an empty environment makes metal look like plastic. |
| Shadow | Soft contact shadow directly under the product + a wide ambient occlusion pool. Two shadows, exactly as in [07 — Shadows](07-shadows-lighting.md). |

### 7.2 Glass material in 3D
| Parameter | Value |
|---|---|
| IOR | 1.45–1.52 |
| Roughness | 0.05–0.15 (never 0 — perfectly smooth glass reads as CG) |
| Thickness | Real, modelled — 2–6mm scaled to the object |
| Transmission | 0.9–1.0 with slight absorption tint |
| Dispersion | A touch (0.01–0.03) for authentic edge color fringing |

Render with enough samples that caustics and refraction are clean. Noisy glass is worse than no glass.

### 7.3 Camera language
References: [`assets/12-motion-craft/camera-parallax-01…05`](../assets/12-motion-craft/).

| Move | Spec | Use |
|---|---|---|
| **Slow push-in** | 2–4s, dollying 5–15% closer, heavy ease-out | The default Apple move. Builds focus. |
| **Orbit** | 30–90° over 3–6s, constant speed with eased ends | Revealing product form |
| **Rack focus** | Focus pulls between two depths over 20–36f | Shifting attention without cutting |
| **Parallax slide** | Lateral move with layered depth; background moves 10–30% of foreground | 2.5D depth from flat layers |
| **Locked** | No move at all | Underused. A locked shot after a moving one is powerful. |

**Camera rules:**
- Real focal lengths: 35–85mm equivalent. Wide-angle distortion is un-Apple.
- Depth of field is always on, but shallow — f/2.8–f/5.6 equivalent. Everything-in-focus reads as CG; extreme bokeh reads as a phone portrait mode.
- Camera moves ease at both ends but **never** stop abruptly. A camera that hard-stops feels like a mistake.
- One camera move per shot. Push-in *and* orbit *and* rack focus simultaneously is chaos.

### 7.4 2.5D from flat layers
The cheapest convincing depth. Separate artwork into 3–5 depth planes, place them in 3D space, move the camera laterally:

| Plane | Relative movement |
|---|---|
| Far background | 10% |
| Background | 25% |
| Mid | 50% |
| Subject | 100% |
| Foreground element | 130–160% |

Add a matching depth-of-field blur per plane. See [`camera-parallax-*`](../assets/12-motion-craft/).

---

## 8. Data visualization in motion

References: [`assets/11-motion-graphics/data-viz-01…05`](../assets/11-motion-graphics/).

| Element | Animation spec |
|---|---|
| Bar chart | Bars grow from the baseline, staggered 3–5f apart, 20–30f each, ease-out. Never all at once. |
| Line chart | Path draws left to right, 30–60f, ease-out. The line's leading point may carry a small glowing dot. |
| Pie / donut | Sweeps clockwise from 12 o'clock, 30–45f, ease-out |
| Ring (Fitness pattern) | Sweeps clockwise with a conic gradient; the leading cap gets a subtle shadow so it reads as overlapping its own tail at >100% |
| Numeric counters | Count up in sync with the graphic, same duration, same curve. A number that lands before its bar is wrong. |
| Axis / gridlines | Fade in **first**, before data, 12f. The stage is set before the actors arrive. |
| Labels | Fade in **after** their data element settles, offset 4–8f |

**Rules:** the value must be truthful at every frame of the animation — a bar that overshoots its final value and settles back has displayed a false number. Use ease-out, never overshoot, on any quantity-encoding property. Hold the completed chart for at least 1.5s before cutting.

---

## 9. Transitions between scenes

| Transition | Spec | When |
|---|---|---|
| **Cut** | Instant | Between unrelated ideas. Underused — a cut is often better than a transition. |
| **Cross-dissolve** | 12–20f | Between related shots of the same subject |
| **Match cut** | An object's shape/position aligns across the cut | Premium; the most Apple transition when it works |
| **Mask wipe** | A shape from the outgoing scene expands to reveal the next, 20–30f | Structured, editorial |
| **Light sweep** | A bright bloom blows out the frame and resolves into the next, 20–30f | Product-to-product |
| **Push/slide** | Entire frame slides, 24–36f, `cubic-bezier(0.32,0.72,0,1)` | Sequential/lateral ideas |
| **Morph** | One element continuously transforms into the next scene's element | Strongest continuity device |

**Prohibited:** spins, page curls, cube rotations, star wipes, glitch transitions (unless the piece is about glitch), zoom-blur "whoosh" transitions used as filler between unrelated shots.

---

## 10. Sound and motion

Even if you deliver silent, design as if there is sound — it enforces rhythm.

- **Sync points:** every major visual beat lands on a sonic accent. Visual and audio must be on the *same frame*; audio 2 frames late reads as broken.
- **Risers** precede reveals by 12–24f, resolving exactly on the landing frame.
- **Sound characterizes weight:** a heavy object gets a low-frequency impact; a light UI element gets a high soft tick.
- **Negative space in audio** matters as much as visually. Let a beat land into silence.
- **Never** wall-to-wall sound design. Every element having a whoosh is the audio equivalent of every element bouncing.

---

## 11. Styleframes & process

References: [`assets/12-motion-craft/styleframes-01…05`](../assets/12-motion-craft/), [`motion-system-spec-01…05`](../assets/12-motion-craft/).

### 11.1 The pipeline
1. **Script / message** — one sentence per beat. If a beat can't be stated in a sentence, it isn't a beat.
2. **Styleframes** — 3–6 static frames at final quality, representing the key moments. These settle art direction before any animation cost is incurred.
3. **Boards / animatic** — styleframes cut to the intended timing with placeholder motion. Reveals pacing problems immediately, cheaply.
4. **Blocking** — real motion, no polish, correct timing. Judge only the timing at this stage.
5. **Refine** — curves in the graph editor, offsets, secondary motion, follow-through.
6. **Lighting / finishing** — grain, bloom, grade, motion blur.
7. **Slow-motion review** — play at 25%. Fix what appears.

### 11.2 Styleframe requirements
A styleframe is a finished frame, not a sketch: final typography, final color, final lighting, real content. Its job is to make everyone agree on the destination.

### 11.3 Documenting motion for handoff
When a developer must rebuild the motion, specify per element: property animated, start value, end value, delay, duration, easing (as a cubic-bezier or spring damping/response pair). See the spec-sheet examples in [`motion-system-spec-*`](../assets/12-motion-craft/).

### 11.4 The graph editor discipline
References: [`assets/09-motion-principles/graph-editor-01…05`](../assets/09-motion-principles/).

- Work in the **value graph** for position, the **speed graph** for pacing.
- Smooth curves only — no kinks. A kink in the velocity curve is a visible jolt.
- Most Apple moves: a steep start flattening to a long horizontal tail (heavy ease-out).
- Check that the speed graph returns to **exactly zero** at rest. A curve ending at non-zero velocity causes a micro-jolt on the settle frame.
- Never leave default linear keyframes anywhere in the timeline.

---

## 12. Delivery specifications

| Parameter | Spec |
|---|---|
| Frame rate | 24fps (cinematic), 30fps (web/social), 60fps (UI capture, product loops) |
| Resolution | Master at 4K (3840×2160) minimum; deliver 1080p derivatives |
| Color space | Rec.709 for SDR web; Display P3 for Apple-platform delivery; grade in 10-bit |
| Motion blur | 180° shutter |
| Codec (master) | ProRes 422 HQ or 4444 with alpha |
| Codec (web) | H.264/H.265, 2-pass VBR; HEVC with alpha for transparent overlays |
| Loops | Must be seamless — first and last frames identical in both value *and* velocity, or the loop point visibly stutters |
| Safe areas | 5% action safe, 10% title safe for broadcast |
| Silent-autoplay | Assume no sound on web; all meaning must survive muted |

### Reduced-motion alternative
For any web-embedded motion graphic, ship a static poster frame or a slowed, cross-fade-only cut served under `prefers-reduced-motion: reduce`. Autoplaying aggressive motion into a vestibular-sensitive viewer is an accessibility failure, not a design choice. See [14 — Accessibility](14-accessibility.md).

---

## 13. Motion graphics checklist

- [ ] Every keyframe lands on the beat grid
- [ ] No linear easing anywhere except intentional continuous loops
- [ ] Heavy deceleration bias — 80/20 ease-out on primary moves
- [ ] Related elements offset 2–6 frames, never simultaneous
- [ ] One idea per frame; one camera move per shot
- [ ] Every beat has a hold of 14–30f after it lands
- [ ] Motion blur enabled at 180° shutter
- [ ] Grain added to all gradients; no visible banding
- [ ] Depth of field present and shallow
- [ ] Type held long enough to read *after* motion stops
- [ ] Overshoot exists only where momentum justifies it
- [ ] Shadows animate with their objects, softening as elevation rises
- [ ] Final logo/lock-up frame is pixel-identical to the static brand asset
- [ ] Loops are seamless in both value and velocity
- [ ] Reviewed at 25% speed with no jolts, pops, or kinks
- [ ] Meaning survives with sound muted
- [ ] A reduced-motion or static alternative exists

---

**Prev:** [11 — Motion Transitions](11-motion-transitions.md) · **Next:** [13 — Platforms](13-platforms.md)
