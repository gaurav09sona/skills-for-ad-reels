---
name: mj-prompt-craft
description: >
  Master skill for writing cinematic, production-grade Midjourney prompts that generate
  photorealistic, film-quality images. Use this skill whenever the user asks to write,
  generate, improve, or critique a Midjourney prompt — or when they want to plan a visual
  sequence, storyboard, or frame-by-frame image breakdown for any creative production
  (ads, films, music videos, editorial shoots, AI pipelines). Also trigger when user says
  "write me a prompt", "MJ prompt", "image prompt", "generate this scene", "describe
  this shot", or asks for visual consistency across multiple frames. This skill encodes
  principles extracted from real high-output MJ production work — not generic advice.
  Always use it over improvising prompt structure.
---

# MJ Prompt Craft — Cinematic Production Standard

This skill produces Midjourney prompts that generate photorealistic, cinematically
composed, production-grade images. Derived from real prompts that have produced
film-quality stills across narrative, automotive, portrait, and environmental work.

---

## THE 10 PRINCIPLES

### 1. Camera Position First — Always
State shot type and angle **before anything else**. MJ composes around the camera.
Without this anchor, it invents — usually wrong.

**Format:** `[Shot type], [angle/movement], [lens/format]`

Examples:
- `Extreme close-up, slightly low angle, anamorphic 2.39:1`
- `Perfect overhead bird's eye crane shot`
- `Ultra-wide 21:9 anamorphic, ground level on central axis`
- `Low rear three-quarter tracking shot`
- `Tight close-up, shallow depth of field`

**Never** open with subject or mood. Camera first.

---

### 2. Architecture Before Subjects
Build the world before placing anyone in it. Describe the environment with material
specificity — heights in feet, surface textures, light sources, atmospheric conditions.
Subjects enter an existing world. This is what separates lived-in from generated.

**Structure:**
1. Space type + era
2. Materials + architectural features (name them specifically)
3. Scale (always numerical — "70-foot ceilings" not "towering")
4. Then: subjects

---

### 3. Every Character Has a Distinct Role AND a Distinct Object
No generic figures. Each person = one role + one specific prop.
Object is character shorthand. MJ reads props as personality.

**Formula:** `[role descriptor] in [specific garment], [specific object/action]`

Examples:
- `hookah veteran on singed sofa with flintlock`
- `music arranger uncle at half-burnt harmonium with knife atop`
- `female enforcer in red dress holding a stiletto`
- `sniper kneeling on stone wall with long rifle`

Avoid: `man standing`, `woman nearby`, `guards in background`

---

### 4. Light Named as Source, Direction, Effect — Not Mood
Not `"dramatic lighting"`. Three-part lighting description:
**Source → Direction → Effect on subject**

Examples:
- `hard tungsten lantern light raking faces from left`
- `godrays piercing from the far end creating a divine light corridor`
- `warm amber torchlight casting long shadows across wet stone`
- `single overhead stadium flood, hard downward shadows on fabric`
- `broken neon casting blue-pink pools on wet pavement`

---

### 5. Palette Locked to 4–6 Named Colors
End every prompt with a palette declaration. Not vibes — specific colors.
This is what keeps frames cohesive across a sequence.

**Format:** `Palette: [color], [color], [color], [color]`

Examples:
- `Palette: indigo, ochre, saffron, oxblood, mirror silver, dust gold`
- `Palette: midnight black, pearl, ivory, tungsten amber, oxblood`
- `Palette: deep maroon, walnut brown, blue mountain mist, gold`

For sequences: **lock the palette across all frames**. One palette = visual continuity.

---

### 6. Cinematic Reference as Grammar
Director/photographer names carry 50 production decisions compressed into two words.
Use them as technical shorthand — not aspirational flattery.

**Cinematographers** (for light + texture):
- `Roger Deakins` — controlled natural light, deep shadow, grain
- `Anton Corbijn` — high contrast, skin texture, bleached tones
- `Terrence Malick` — golden hour, shallow focus, nature-saturated
- `Bhansali` — saturated jewel tones, symmetry, operatic scale
- `Kubrick` — bilateral symmetry, cold geometry, wide lens distortion

**Photographers** (for still composition):
- `large-format Magnum film-still` — documentary realism, 35mm grain
- `large-format Hasselblad noir` — precision, tonal range, archival weight
- `editorial automotive photography` — product clarity, environment harmony

**Rendering** (for photorealism):
- `photorealistic 8K cinematic still`
- `Unreal Engine 5, octane render`
- `hyper-real cinematic realism`

Use one cinematographer + one rendering reference per prompt maximum.

---

### 7. Negative Space Explicitly Protected
MJ fills every corner if you let it. Exclusions carve the silence.
State what must NOT appear.

**Always include:**
- `no modern logos`
- `no text`

**Add context-specific exclusions:**
- `no neon cyberpunk, no modern cars`
- `no real names`
- `no children` (when adult-only scene)
- `no crowd faces visible`
- `no visible club badge, no scoreboard`

Place exclusions at end of prompt, before `--ar`.

---

### 8. Atmosphere as Physical Material
Weather and atmosphere are solid objects with color, direction, weight.
Describe them physically — not emotionally.

Examples:
- `monsoon rain as diagonal silver streaks`
- `thick hookah and cigar smoke drifts through amber shafts of light`
- `ankle-deep pooling water on black stone floor`
- `keyboard-click text crawling across white fabric like ink bleeding into cotton`
- `ground fog at knee height, morning mist and golden dust particles in light shafts`
- `faint smoke drifting across frame`

---

### 9. Scale Always Numerical
MJ doesn't understand "vast" or "towering" without an anchor.

**Always give feet:**
- `soaring 30-foot ceilings` not `high ceilings`
- `70-foot brick and tin roof` not `enormous warehouse`
- `crenellated walls rising 60 feet` not `towering fort`

For subjects: give physical descriptors — height, build, wet/dry hair, specific features.
Not `"young man"` — `"lean figure, sharp cheekbones, wet hair pushed back, late twenties"`

---

### 10. Aspect Ratio Declared at End
Never leave to default. Ratio shapes composition fundamentally.

| Use Case | Ratio |
|---|---|
| Cinematic widescreen | `--ar 21:9` or `--ar 16:9` |
| Portrait / social vertical | `--ar 9:16` |
| Square editorial | `--ar 1:1` |
| Anamorphic film | append `anamorphic 2.39:1` in prompt body + `--ar 21:9` |

---

## PROMPT ARCHITECTURE TEMPLATE

```
[SHOT TYPE + ANGLE + LENS],
[ERA + LOCATION + ENVIRONMENT TYPE],
[ARCHITECTURE: materials, scale in feet, structural features],
[ATMOSPHERIC CONDITIONS: light sources, weather, smoke, mist],
[SUBJECTS: each with role + garment + specific object],
[ACTION OR STILLNESS STATE],
[CINEMATIC REFERENCE: one cinematographer + one rendering style],
[PALETTE: 4-6 named colors],
[EXCLUSIONS: no X, no Y, no Z],
[--ar RATIO]
```

---

## SEQUENCE CONSISTENCY RULES

When writing prompts for a multi-frame sequence (storyboard, ad, film):

1. **Lock palette** — identical across all frames
2. **Lock character description** — exact same physical description every shot
3. **Lock era + location language** — same phrasing anchors continuity
4. **Vary only:** shot type, camera angle, atmospheric intensity
5. **Carry one visual motif** through all frames — a prop, a color element, a texture

---

## COMMON FAILURES TO AVOID

| Failure | Fix |
|---|---|
| Opening with subject or mood | Always open with camera position |
| "Dramatic lighting" | Name the source, direction, effect |
| "Vast space" / "towering ceiling" | Always give feet |
| Generic figures ("men standing") | Role + garment + specific object for each |
| No palette declaration | Always close with Palette: |
| Forgetting exclusions | Add `no text, no modern logos` minimum |
| Missing aspect ratio | Always end with `--ar` |
| Stacking too many cinematographers | One max per prompt |

---

## QUICK REFERENCE — SHOT TYPE VOCABULARY

```
Extreme close-up (ECU)          — face, hands, object detail
Close-up (CU)                   — head and shoulders
Medium close-up (MCU)           — chest up
Medium shot (MS)                — waist up
Medium wide (MW)                — full body with breathing room
Wide shot (WS)                  — full body + environment
Extreme wide / establishing     — environment dominant, figures small
Overhead / bird's eye           — directly above, full composition visible
Low angle                       — camera below subject, looking up
Dutch angle                     — tilted frame, unease/dynamism
Tracking shot                   — camera moves with subject laterally
```

---

## EXAMPLE — FULL PRODUCTION PROMPT

**Brief:** Young footballer walking into tunnel, first professional match, fear visible, comments beginning to appear on white jersey.

```
Extreme close-up, slightly low angle, shallow depth of field, anamorphic 2.39:1,
modern football stadium tunnel entrance at night,
concrete walls 30 feet high, fluorescent strip lighting from above casting
hard downward pools on wet concrete floor,
lean young male figure, sharp jaw, late teens, close-cropped hair,
plain white football kit — no badge, no name — boots unlaced,
first faint letter-forms appearing on right shoulder of jersey
like ink bleeding slowly into cotton fabric, crawling typography,
expression forward, unreadable, slight tension in jaw,
Roger Deakins cinematography, photorealistic 8K cinematic still,
Palette: white, charcoal, skin tone, cold fluorescent blue, black ink,
no club badge, no scoreboard, no crowd, no text on walls, no logos,
--ar 21:9
```

---

When writing prompts for a user: always produce the full structured prompt, never a
partial sketch. If writing a sequence, number each frame and maintain all consistency
rules above. If critiquing a prompt, identify which of the 10 principles are violated and
rewrite with fixes applied.
