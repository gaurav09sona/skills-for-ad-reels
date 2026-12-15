# Quality Rubric

Score each dimension from 0 to 2. A prompt should score at least 18/20 and must not score 0 on preservation, kinetic atmosphere, sharpness hierarchy, or physical motivation.

## 1. Source Preservation

- **2:** Explicitly preserves identity, pose, clothing, relationships, setting, and recognition-sensitive details.
- **1:** Preserves the subject generally but misses one important constraint.
- **0:** Allows subject replacement, semantic rewriting, or geometry drift.

Repair: move preservation instructions to the first sentence and name the exact features that must not change.

## 2. Mechanism Selection

- **2:** Uses one primary mechanism and at most one compatible support mechanism.
- **1:** Mechanism is plausible but generic or weakly motivated.
- **0:** Stacks crowds, flowers, reflections, flare, blur, and particles indiscriminately.

Repair: remove every effect that is not supported by the source scene.

## 3. Sharpness Hierarchy

- **2:** Names a readable anchor and assigns softness or motion to secondary layers.
- **1:** Mentions focus but not where blur occurs.
- **0:** Requests global blur or leaves the only important subject unreadable.

Repair: define anchor sharpness, atmospheric softness, and directional motion separately.

## 4. Physical Motivation

- **2:** Haze comes from slow shutter, glass, reflection, shallow depth, diffusion filter, or credible atmosphere.
- **1:** Optical behavior is named but weakly connected to the scene.
- **0:** Uses unexplained magical haze, dream clouds, sparkles, or white fog.

Repair: replace abstract dream vocabulary with a camera, light, or material cause.

## 5. Lighting

- **2:** Builds from the source light direction and limits bloom to credible highlights.
- **1:** Requests cinematic light without a clear direction.
- **0:** Creates flat white glow, inconsistent shadows, or global overexposure.

Repair: identify the existing key light and specify rim, shaft, or local halation only.

## 6. Color Control

- **2:** Uses one cool field, one warm accent family, and preserves a native identity color.
- **1:** Gives a palette but uses too many unrelated hues.
- **0:** Relies on global saturation, muddy gradients, or extreme teal-orange grading.

Repair: remove miscellaneous hues and keep one controlled complementary relationship.

## 7. Analog Restraint

- **2:** Uses grain, reduced micro-contrast, mild aberration, and subtle scan texture in moderation.
- **1:** Mentions film but lacks specific texture behavior.
- **0:** Adds heavy scratches, grunge, giant light leaks, or oversharpened “film” presets.

Repair: specify fine-to-medium grain and restrained local imperfections.

## 8. Negative Space and Semantic Compression

- **2:** Keeps one hero and no more than two readable context cues, with 35–55% kinetic motion atmosphere and 15–30% quiet tonal space in the default dream-haze mode.
- **1:** Simplifies the scene but leaves too many readable background objects or lets the hero fill too much of the canvas.
- **0:** Produces a literal full-scene reconstruction, preserves every sign and object, or replaces the scene with a static empty background.

Repair: write explicit Keep / Motion-Fade / Remove lists, reduce the hero to roughly 25–40% of the frame, retain 2–4 large secondary forms as directional blur masses, and reserve only a smaller area for quiet tonal fields.

## 9. Editorial Hierarchy

- **2:** One hero dominates; context is subordinate; crop, placement, color, and optical effects all support the same focal path.
- **1:** The hero is visible but competes with signage, people, vehicles, furniture, or high-contrast texture.
- **0:** Multiple elements have equal visual weight and the image reads like an untouched snapshot with a filter.

Repair: remove secondary accents, lower background contrast and saturation, reposition the hero off-center, and create one clear flow into negative space.
## 10. Kinetic Atmosphere

- **2:** The frame contains a sharp hero plus three coherent depth layers: near-lens sweep, midground secondary-form drag, and background light/color trails. Direction, scale, and speed feel photographic.
- **1:** Motion exists but appears only as small edge streaks, weak background blur, or one isolated trail.
- **0:** The result uses a static empty background, flat gradient, still mist, or uniformly soft focus with no visible directional movement.

Repair: retain 2–4 secondary people, flowers, fabric edges, vehicles, papers, foliage, or architectural fragments and stretch them into broad motion masses. Make motion cover approximately 35–55% of the default dream-haze frame. Keep only 15–30% genuinely quiet.
## Hard Rejects

Reject and rewrite when any appear:

- literal full-scene reconstruction with every source object preserved
- static empty background with no directional motion atmosphere
- all secondary people or objects removed
- motion blur covering less than roughly one third of the dream-haze frame
- less than 40% low-information space in default dream-haze mode
- more than two readable context cues competing with the hero
- “blur the entire image”
- “make everything dreamy and glowing”
- random petals or flowers absent from the source
- identity-changing beauty language
- multiple unexplained duplicates of faces or bodies
- exact long typography delegated to an unreliable image generator
- contradictory instructions such as “razor sharp” and “soft focus everywhere”
- “8K HDR ultra detailed” combined with analog haze

## Delivery Checklist

- Diagnosis includes explicit Keep / Fade / Remove lists.
- The prompt states motion coverage, quiet-space target, and hero scale.
- The prompt specifies foreground sweep, midground drag, and background light/color trails.
- Diagnosis states what stays unchanged.
- Primary mechanism is named with a reason.
- Prompt follows the ordered structure.
- Chinese and English prompts communicate the same direction.
- Negative prompt targets both anatomy and cheap-aesthetic failure modes.
- Aspect ratio and strength level are included.
- Optional poster copy remains subordinate to the photograph.
- The result can be adapted to another photo without copying a specific creator.
