# Vocabulary Reference — Cinematographic Language for NB2 + Veo 3.1

This file contains the full vocabulary layer. If you don't have these terms available, prompts
default to generic taste words like "cinematic" or "beautiful," which are too under-specified
to direct the model well.

## Table of contents
1. Shot sizes
2. Composition devices
3. Camera angles
4. Camera movement
5. Lens, perspective, and focus
6. Lighting
7. Blocking, staging, and continuity
8. Sound vocabulary (Veo 3.1)

---

## 1. Shot sizes

| Shot | Abbreviation | What it frames | When to use |
|------|-------------|----------------|-------------|
| Extreme close-up | ECU | Tiny detail (eyes, lips, fingers, watch crown) | Micro-expression, product detail, tactile texture |
| Close-up | CU | Face-dominant | Emotion, reaction, dialogue emphasis |
| Medium close-up | MCU | Chest-up | Dialogue with some environment context |
| Medium shot | MS | Waist-up | Balanced gesture + expression |
| Medium long / cowboy | MLS | Knees-up | Hand actions, holsters, products, body language |
| Full shot | FS | Entire figure | Body movement, wardrobe silhouette |
| Wide / long shot | WS/LS | Subject in environment | Character-in-context |
| Extreme wide / establishing | EWS | Place and spatial context | Open a scene, bridge sections |
| Two-shot / three-shot | — | Multiple characters together | Relationship, group dynamics |
| Over-the-shoulder | OTS | Dialogue framing | Relationship, gaze, conversational geography |
| Point of view | POV | Character's perspective | Audience inside the character |
| Master shot | — | Whole scene geography | Coverage replacement for many smaller setups |

**Why it matters for prompting:** Shot size determines how much facial information, environment,
body language, and continuity pressure the model manages. "A person speaking" and "an extreme
wide shot of a person speaking while the camera pushes in" are very different generation problems.

---

## 2. Composition devices

- **Rule of thirds** — place important elements on a 3×3 grid's lines/intersections for balance and flow
- **Symmetry / centered** — formal, stable, editorial, product hero, surreal, or stylized
- **Asymmetry** — realism, tension, looser editorial energy
- **Negative space** — open area around subject for emphasis, isolation, or text placement
- **Leading lines** — roads, rails, hallways, shadows that steer eye toward subject or vanishing point
- **Foreground / midground / background layering** — depth organization for spatial feeling
- **Headroom** — space above subject's head (too much = small, too little = cramped)
- **Lead room / look room** — space in front of where subject faces or moves
- **Visual balance** — distribution of color, shape, brightness, subject weight across frame
- **Eye trace** — keeping viewer attention traveling coherently across cuts or within a sequence

**Prompt upgrade pattern:** When prompts feel vague, switch from generic phrases ("make it more
cinematic") to composition instructions ("off-center on the right third with strong negative
space on the left").

---

## 3. Camera angles

| Angle | Effect | Emotional grammar |
|-------|--------|-------------------|
| Eye-level | Neutral, natural | Default / conversational |
| Low angle | Camera looks up | Power, dominance, monumentality |
| High angle | Camera looks down | Vulnerability, exposure, observational distance |
| Bird's-eye / overhead | Top-down | Pattern, choreography, surveillance |
| Worm's-eye | Extreme low | Scale, distortion, awe |
| Dutch angle | Tilted frame | Unease, instability, dream logic, stylized tension |

**If the output feels "correct but emotionally wrong," angle is often a better lever than
more adjectives.**

---

## 4. Camera movement

Veo explicitly supports these as control surfaces:

| Movement | Description | Best for |
|----------|-------------|----------|
| Static | No movement | When subject action is the point |
| Pan | Horizontal rotation, fixed position | Reveals, environment scanning |
| Tilt | Vertical rotation, fixed position | Height reveals, scale |
| Dolly in/out | Camera physically moves closer/farther | Intensity changes, spatial relationship |
| Truck / lateral | Side-to-side travel | Parallax, walking alongside |
| Pedestal | Camera rises/lowers without tilting | Vertical reveals |
| Tracking | Camera follows subject through space | Movement sequences, energy |
| Crane / jib | Sweeping vertical or diagonal | Grand reveals, transitions |
| Arc | Camera circles around subject | Performance, heightened mood, reveal |
| Zoom | Focal length change (optically different from dolly) | Emphasis without spatial change |
| Handheld | Slight body-driven instability | Urgency, realism, intimacy |
| Whip pan | Rapid pan | Energy, concealment, transition |
| Rack focus | Shifting focus between planes | Redirect attention, reveal information |

**Camera movement is one of the cleanest ways to tell Veo what should change over time
without changing the whole scene description.**

---

## 5. Lens, perspective, and focus

- **Focal length** — optical distance affecting angle of view and spatial relationships. Shorter = wider field; longer = narrower field.
- **Wide-angle feel** — more environment, stronger perspective exaggeration, more apparent depth
- **Normal lens feel** — balanced, naturalistic
- **Telephoto feel** — narrower field, more background compression
- **Depth of field** — how much of the scene is acceptably sharp front-to-back
- **Shallow DoF** — narrow zone of sharpness, isolates subject, blurs surroundings
- **Deep focus** — more stays sharp, useful when spatial relationships matter
- **Compression** — telephoto makes background elements appear closer together (fashion, portraiture)
- **Distortion** — wide lenses exaggerate proximity and edge stretch (useful deliberately, dangerous accidentally)

**When people say "it doesn't feel premium," they're often reacting to lens and focus choices.
"50mm medium close-up, shallow depth of field" is more actionable than "cinematic portrait."**

---

## 6. Lighting

| Term | Description | Mood / use |
|------|-------------|------------|
| Key light | Primary light shaping subject | Foundation of all lighting |
| Fill light | Reduces shadows from key | Controls contrast |
| Backlight / rim light | Separates subject from background | Depth, definition |
| Three-point lighting | Key + fill + back combined | Classic balanced setup |
| High-key | Low contrast, bright, clean | Commercial, upbeat, friendly |
| Low-key | High contrast, deep shadow | Dramatic, moody, noir |
| Soft light | Diffuse, gentle transitions | Flattering skin, productive mood |
| Hard light | Crisp shadows, defined texture | Harsh, dramatic, editorial |
| Practical lighting | Visible in-scene sources (lamps, screens, candles, neon) | Authenticity, atmosphere |
| Motivated lighting | Looks justified by a believable source | Realism with enhancement |
| Natural lighting | Sunlight / environmental illumination | Authenticity |

**Light is where "style" becomes physical.** If you say only "moody," the model has too much
freedom. If you say "low-key practical lighting from a table lamp, subtle rim light, warm
tungsten interior," you're finally directing.

---

## 7. Blocking, staging, and continuity

- **Blocking** — where actors move and how they interact with space and camera
- **Staging** — how performers, camera, and environment are arranged to convey relationships and power
- **Screen direction** — keeping movement/gaze direction coherent across cuts
- **180-degree rule** — staying on one side of the scene axis to preserve spatial orientation (especially dialogue)
- **Coverage** — the set of shots that together allow a scene to cut coherently (master, mediums, close-ups, inserts, OTS, reactions)
- **Shot-reverse-shot** — alternating dialogue/reaction angles for conversation
- **Insert / cutaway** — detail shots that clarify action, product handling, reaction, or transitions

**These matter even in AI workflows because short clips still need to cut together.** If you
don't think in coverage and continuity, your sequence may contain individually pretty clips
that fight each other when edited.

---

## 8. Sound vocabulary (Veo 3.1)

Veo 3.1 generates synchronized dialogue, sound effects, and ambient audio from text.

| Term | Description | Example |
|------|-------------|---------|
| Dialogue | Spoken lines | Character speech |
| Ambient / room tone | Environmental bed | Wind, office hum, café noise, forest |
| SFX / Foley | Physical sounds | Footsteps, fabric rustle, glass clink, keyboard |
| Music bed | Score or underscoring | Background music |
| Diegetic sound | Exists in the scene world | Music from a radio, crowd noise |
| Non-diegetic sound | Outside the scene world | Score, sound design |

**Treat sound as a deliberate channel, not an afterthought.** Express audio in separate
sentences. Audio prompts can also shape visual outputs.
