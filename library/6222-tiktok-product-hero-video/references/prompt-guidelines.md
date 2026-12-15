# Prompt Guidelines

## Hero Image Prompt Order

The defaults are `strict_fidelity` and `real_world_ugc`. Treat this prompt as the scene-plate prompt when direct generation would redraw the product. Generate the everyday creator, credible environment, natural light, pose, and reserved product placement first; composite the supplied product asset afterward.

Write the prompt in this order:

1. Smartphone UGC format and real-world capture style
2. Everyday creator presentation, physical realism, and relaxed pre-speech expression
3. Exact interaction with the referenced product
4. Product identity anchors observed in the source image
5. Environment and background
6. Framing, lighting, and caption-safe composition
7. Consistency constraints

Template:

```text
Create a vertical 9:16 first frame that looks like a real smartphone video captured by an everyday creator. Use natural facial asymmetry, visible pores, faint under-eye detail, subtle skin-tone variation, understated makeup, natural eyebrows and eyelashes, realistic lips and teeth, flyaway hairs, believable clothing folds, relaxed lips gently closed or slightly parted, soft window light, modest smartphone HDR, slight lens realism, and subtle sensor grain. The creator looks into the camera and presents a clearly reserved [held / tabletop / foreground] space matching the supplied product's proportions in a credible, tidy but lived-in [product-appropriate setting]. Match the product reference's lighting direction and camera angle, but do not draw, imitate, replace, or add product packaging or branding. Medium-close eye-level framing, realistic hands, clean caption-safe space, no text, no watermark. The frame must feel candid and credible, not like a beauty campaign, commercial model shoot, CGI render, luxury editorial, or polished AI influencer image.
```

Composite the original product asset into the reserved space after generating the scene plate. Match scale, perspective, contact shadow, and color temperature without repainting the product face. Avoid complicated hand grips, crossed arms, product parts hidden behind fingers, tiny products, mirrors, and strong depth-of-field blur over the product.

Always add these creator constraints:

```text
Avoid beauty-filter skin, waxy or plastic skin, perfect facial symmetry,
oversized eyes, excessive makeup or contouring, commercial-model posing,
artificial uniform teeth, frozen open-mouth expressions, extreme HDR,
synthetic background blur, over-sharpening, and glossy AI-influencer aesthetics.
```

## Human Realism Check

Inspect the accepted image at face detail and full-frame scale. Reject it when any of these are visibly synthetic:

- pupils, eye direction, or catchlights
- teeth, lips, tongue, or frozen mouth shape
- ears, earrings, hairline, or fused flyaway hairs
- waxy skin, missing pores, uniform skin tone, or over-symmetrical features
- fingers, nails, jewelry, clothing seams, or merged edges
- showroom-perfect environment, implausible blur, extreme HDR, or inconsistent lighting

Treat human realism as a hard gate. Do not accept an obvious AI-looking creator merely because the product is correct.

## Hero Image Retry Log

Use a maximum of three attempts. Write the QC record in this compact structure:

```text
Attempt 1: REJECTED
Interaction mode: [mode]
Failed checks: [specific product, visibility, anatomy, or motion-readiness problems]
Next correction: [one focused correction]

Attempt 2: ACCEPTED
Interaction mode: [mode]
Passed checks: product fidelity, human realism, visibility, physical plausibility, motion readiness, expression and environment
Selection reason: [short reason]
```

Do not use vague failure reasons such as "looks wrong". Name the affected product detail, hand, occlusion, scale, perspective, or pose. On attempt 3, reduce complexity instead of adding more prompt instructions.

## Interaction Modes

Choose exactly one mode and keep it consistent across the scene plate, final Hero Image, and motion prompt.

| Mode | Best for | First-frame pose | Safe five-second action |
| --- | --- | --- | --- |
| `held_in_hand` | Small, light, hand-sized products | Simple grip with branding facing camera | Slight raise or tilt |
| `used_by_creator` | Products with one obvious function | Product already in a valid use position | One press, sip, open, or application gesture |
| `placed_beside_creator` | Tabletop, medium, fragile, or packaging-led products | Product stable beside the creator | Point once or rest a hand beside it |
| `worn_by_creator` | Apparel, accessories, eyewear, headphones | Product worn naturally and fully readable | Subtle head or torso turn |
| `foreground_display` | Strict-fidelity fallback and larger products | Original product asset prominent in foreground | Keep product still; move only the creator or camera |

Selection order:

1. Use `worn_by_creator` for a genuinely wearable product.
2. Use `used_by_creator` when one safe operation directly proves the selling point.
3. Use `held_in_hand` when the product is hand-sized and a clean cutout supports believable hand placement.
4. Use `placed_beside_creator` when the product should remain stable on a surface.
5. Use `foreground_display` whenever another mode would compromise strict fidelity.

## Motion Prompt Order

Write the prompt in this order:

1. Duration, continuity, and `native_dialogue`
2. Exact quoted Hook and speaker identity
3. Dialogue language, accent, voice profile, emotion, and pace
4. One primary product action that does not obscure the mouth
5. Expression, eye line, and camera behavior
6. Product-preservation and audio constraints
7. Stable ending state

Template:

```text
Strictly 5 seconds, one continuous photorealistic shot with native synchronized dialogue, using [interaction mode]. The visible influencer looks into the camera and says exactly: "[Hook]" Spoken in [language] with a [accent], [voice profile], [emotion], and [pace]. Begin speaking within 0.5 seconds and finish by about 4.5 seconds. The influencer [one mode-compatible action] without obscuring the mouth. [Stable camera or gentle push-in]. Preserve the person's identity and keep the product's exact shape, colors, logo placement, and proportions stable and clearly visible throughout. Clear foreground speech, subtle natural ambience only, no narrator, no voiceover, no off-screen speech, no second speaker, no music masking the words. Natural skin texture, cinematic lighting, fluid realistic motion, synchronized natural mouth movement, no cuts, no object duplication, no hand deformation, no product morphing. End in a steady product-forward pose.
```

Keep the motion prompt concise. Add model-specific syntax only when the user provides verified requirements or explicitly requests it.

## Native Dialogue Direction

Keep one visible speaker and one quoted line. Do not paraphrase or repeat the Hook elsewhere in the prompt. Use this structure in `audio-direction.md`:

```text
Audio mode: native_dialogue
Speaker: on-camera creator only
Exact dialogue: "[Hook]"
Language: [language]
Accent: [accent]
Voice: [age presentation, tone, energy, vocal texture]
Delivery: [emotion, pace, emphasis]
Timing: starts within 0.5s and finishes by about 4.5s
Background audio: [subtle ambience or one quiet product sound]
Exclude: narrator, voiceover, off-screen speech, second speaker, music masking dialogue
```

## Hook Calibration

Aim for roughly two to three spoken words per second. Prefer `9-13` words for a five-second delivery. Read the line aloud mentally and shorten it if punctuation, technical names, or numbers slow the delivery.

Useful structures:

- `Pain -> solution`: "Still drinking cold coffee? This mug holds your perfect temperature."
- `Surprise -> feature`: "This tiny blender turns frozen fruit smooth in seconds."
- `Benefit -> product`: "Fresh skin anywhere, with one pocket-size cooling mist."

Avoid stacking pain, feature, proof, and CTA into the same line.
