# Production Patterns — Recommended Stacks by Project Type

Read this file when the user describes a specific type of production. Each pattern includes
a recommended tool stack, strong defaults, and notes on what's source-backed vs heuristic.

---

## 1. Talking-head / dialogue scene

### Recommended stack
- Nano Banana 2 for a strong dialogue keyframe or character ingredients
- Veo 3.1 image-to-video or reference-image workflow
- Coverage plan: OTS, medium close-up, reaction, insert, environment

### Strong defaults
- Prefer an opening frame where the face is already well-resolved and correctly lit
- Use modest camera movement first
- Use the same character name and description across shots
- Keep ambient sound and dialogue instructions separate
- Generate multiple clips for coverage instead of one "masterpiece shot"

### What is source-backed
- High-quality source images help image-to-video (documented best practice)
- Reference images help preserve character consistency (documented capability)
- Repeating the same character description and seed improves consistency (documented best practice)
- Short videos should focus on one scene (documented best practice)

### What is still heuristic
- "Medium close-up is safest for speech" — useful hypothesis, not settled law.
  Wide shots and multi-character scenes can show more instability, but no official source
  proves one universally correct framing rule for dialogue.

---

## 2. Product hero / commercial

### Recommended stack
- Nano Banana 2 for controlled product stills and composition variants
- Veo 3.1 image-to-video or first/last-frame for polished motion reveals

### Strong defaults
- Start from a crisp hero still
- Use shallow depth of field and deliberate practical/motivated light
- Separate product motion from camera motion
- Think in inserts: texture, logo, interface, hand interaction, wide payoff
- Use montage structure, not one overloaded clip

### Coverage suggestion
1. **Hero wide** — product in context, environment tells the brand story
2. **Detail insert** — texture, material, logo, craftsmanship
3. **Interaction shot** — hand picking up, opening, using the product
4. **Motion reveal** — camera arc or dolly around the product
5. **Payoff / packshot** — final clean product shot with branding space

---

## 3. Fashion / editorial

### Recommended stack
- Nano Banana 2 for look development and wardrobe/style consistency
- Veo 3.1 text-to-video or image-to-video depending on identity control needs

### Strong defaults
- Specify lens feel and movement clearly
- Use motivated or practical light for realism, or low-key/high-key for editorial shaping
- Choose whether energy comes from body movement, fabric movement, or camera movement
- If the model over-stylizes, reduce adjectives and increase physical staging details

### Common editorial coverage
1. **Full-length establishing** — head to toe, shows the look
2. **Movement shot** — walking, turning, fabric in motion
3. **Detail close-up** — accessories, fabric texture, shoes
4. **Face / beauty** — MCU or CU with beauty lighting
5. **Environment context** — subject in the setting that tells the story

---

## 4. Montage / brand film

### Recommended stack
- Nano Banana 2 for storyboard frames and visual tone
- Veo 3.1 as a clip engine, not a one-shot film engine

### Strong defaults
- Treat each 4/6/8-second clip as one clean beat
- Cut between clips for pace and control
- Use wide → medium → close-up → insert progression
- Use extension only when the shot truly wants more uninterrupted time

### Beat structure template
1. **Open wide** — establish world, mood, scale
2. **Introduce subject** — medium shot, who is this about
3. **Action / process** — what they do, how they do it
4. **Detail inserts** — the craftsmanship, the texture, the micro-moments
5. **Emotion beat** — close-up face, reaction, or quiet moment
6. **Payoff** — the result, the product, the transformation
7. **Close wide** — return to context, but changed

---

## 5. Surreal / atmospheric piece

### Recommended stack
- Text-to-video when spontaneity matters
- Image-to-video when composition must be controlled

### Strong defaults
- Lean on angle, lens, light, and environmental motion
- Use first/last-frame when you need dreamlike transitions to land precisely
- Keep the surrealism in one or two variables at a time: spatial logic, color, motion, or scale
- Don't overload — one impossible thing per clip reads as intentional; three reads as broken

### Surrealism levers (pick 1-2 per clip)
- **Spatial impossibility** — Escher geometry, infinite rooms, scale shifts
- **Temporal distortion** — slow motion, reverse, freeze-to-motion
- **Material transformation** — stone becoming water, skin becoming fabric
- **Color logic** — impossible palettes, selective color, shifting hues
- **Physics override** — floating objects, reversed gravity, liquid movement in air
- **Environmental mood** — fog, volumetric light, particle systems, aurora
