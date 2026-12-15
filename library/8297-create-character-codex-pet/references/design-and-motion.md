# Design and Motion Guide

## Default-Size Design

Design for the rendered Pet size, not for a zoomed-in illustration.

- Start near 1.7–2.0 heads tall unless the character's identity requires another proportion.
- Make the face and head large, the torso compact, and limbs short and readable.
- Use a thick dark outline, flat cel colors, broad shapes, and few internal lines.
- Preserve 4–6 high-value cues: silhouette, hairstyle, face feature, signature headwear, dominant outfit colors, and one accessory.
- Merge or omit lace, embroidery, tiny buckles, buttons, filigree, fine hair strands, stocking patterns, and repeated layered trim.
- Keep the face readable before adding costume detail.
- Judge the result at 192×208 and at 50%, not only in a large preview.

The default pose should be standing unless the user explicitly requests another posture. Use a neutral or gently cheerful expression by default; do not lock the Pet into an irritated, sad, or tired expression unless that is the requested character concept.

## Default Standing Prompt Contract

The first generation prompt should require:

- Exactly one isolated character.
- Standing, balanced, front-facing or slightly three-quarter.
- A neutral or gently cheerful expression.
- Super-deformed proportions and small-sprite readability.
- The listed identity cues and correct asymmetries.
- Thick clean outline, flat color regions, and low internal detail.
- No text, scene, prop clutter, shadow, detached effects, or alternate poses.
- A flat chroma background or transparent background.

Generate a single image, extract one clean cell, and make a size-check preview. Do not ask an image model for a complete sprite sheet during the approval stage.

## Expression Variation

- Define a small expression set suited to the character and the animation states, such as blinking, a gentle smile, surprise, concern, or thoughtfulness.
- Keep the default expression neutral or gently cheerful unless the user requests another emotional baseline.
- Vary expressions deliberately by state. Do not reuse one irritated, sad, or tired expression throughout the Pet.
- Do not introduce random expression changes in every frame. Use a readable expression beat that supports the meaning of each motion.
- Preserve facial proportions, eye placement, and identity-defining features while changing the expression.

## Canonical Style Lock

After approval, record:

- Canonical cell dimensions.
- Visible alpha bounds.
- Strong-alpha bounds and area using alpha ≥128.
- Foot baseline.
- Head width and height.
- Character height in a neutral planted pose.
- Outline width, palette, facial proportions, and selected identity cues.

Use these facts in every row prompt. Include the approved sprite as a visual reference whenever the generation tool supports it.

## Standard State Rows

Verify the current Pet format locally. For the v2 format used by the reference project, the animation rows are:

| State | Frames | Motion rule |
|---|---:|---|
| idle | 6 | No whole-body bob. Use blink, breathing implied inside the silhouette, or a tiny expression change. |
| running-right | 8 | Stable anatomy and identity; readable rightward locomotion. |
| running-left | 8 | Stable anatomy and identity; do not mirror identity-breaking asymmetries. |
| waving | 4 | Feet and body baseline stay planted; move arm and expression. |
| jumping | 5 | Keep anatomical scale; bend knees, tuck boots, and translate the same-size body upward. |
| failed | 8 | Reduced height may come from crouching or slumping, never whole-character scaling. |
| waiting | 6 | Feet stay planted; use a small natural gesture or expression. |
| running | 6 | Use the locally verified semantic meaning; keep scale stable and motion readable. |
| review | 6 | Feet stay planted; use head, face, or arm motion without body bob. |

If the current helper defines different rows or counts, follow the current helper and retain the motion rules above.

## Hover

Unless the user requests another behavior, treat hover as a planted, cute acknowledgement rather than locomotion or a jump.

- Keep both feet, the torso, and the planted baseline fixed.
- Express the response through the hands, face, eyelids, and a small head motion.
- Do not use stepping, foot sliding, alternating leg length, jumping, whole-character scaling, or whole-body vertical bobbing.
- Make the gesture immediately understandable, such as a small wave, hands raised toward the chest, or a brief smile.
- Compare the head and torso scale with the default idle frame before accepting the animation.

## Apparent Scale

Equal canvas size is irrelevant if the figure inside the canvas changes size.

Keep these stable unless pose geometry genuinely changes them:

- Head size.
- Torso width.
- Outline thickness.
- Distance between stable facial landmarks.
- Strong-alpha area.
- Neutral-pose visible height.

Arms, hair, coat tails, and accessories can change the raw bounding box, so do not normalize solely from the outermost alpha bounds. Compare the head and torso visually as well.

## Jumping

Never create jump height by shrinking the character.

Preferred construction:

1. Keep head, torso, and outline scale identical to idle.
2. Bend the knees or tuck the lower legs in airborne frames.
3. Translate the compact pose upward inside the cell.
4. Preserve a smooth takeoff, apex, and landing trajectory.
5. Return to the exact idle baseline on landing.

If vertical room is insufficient, establish slightly more headroom in the approved standing sprite before bulk generation. Do not silently make only the jump row smaller.

## Source Strips and Extraction

- Use a pure flat key color with no shadows, gradients, glow, or background texture.
- Leave a wide key-color gutter between poses. Hair, feathers, coats, and effects must not touch the next pose.
- It is acceptable for source figures to be smaller when final normalization enlarges them consistently.
- Remove the chroma background before component detection if subtle generated variations merge with the subject.
- If neighboring poses touch, regenerate that row with stricter spacing. Do not accept an extraction artifact as animation.
- Avoid detached sparkles, motion lines, or symbols unless essential and explicitly intended.

## Cursor-Look Directions

Cursor directions are two-dimensional gaze directions, not a turntable of body views.

- Keep the body front-facing or slightly three-quarter.
- Express direction through pupils, eyelids, chin, and a small head turn.
- Do not show the back or a full profile unless explicitly requested.
- Generate and verify four cardinal anchors before intermediate directions.

For the v2 8×11 atlas:

| Cell sequence | Degrees |
|---|---|
| Row 9 | 000, 022.5, 045, 067.5, 090, 112.5, 135, 157.5 |
| Row 10 | 180, 202.5, 225, 247.5, 270, 292.5, 315, 337.5 |

Direction semantics:

- 000: up
- 090: screen-right
- 180: down
- 270: screen-left

Reject a downward gaze rendered as a rear view. Keep scale, baseline, palette, outline, and asymmetries consistent across all 16 cells.
