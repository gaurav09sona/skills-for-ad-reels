---
name: tiktok-product-hero-video
description: Create five-second high-impact product ads from a product image and product information using a real-world UGC static-to-motion workflow with native generated dialogue. Use when Codex should analyze a product, write a short English hook, use the imagegen skill to actually generate a natural smartphone-style creator-and-product Hero Image, and produce a concise image-to-video prompt that makes a native-audio video model generate the creator's speech, synchronized mouth movement, and sound.
---

# TikTok Product Hero Video

## Purpose

Turn a product image and product information into an execution-ready five-second ad package:

`product reference -> marketing angle -> spoken hook -> generated Hero Image -> image-to-video motion prompt`

This is a product-led visual ad, not a shortened talking-head video. The Hero Image is the video's first frame and must actually be generated before the motion prompt is finalized.

## Required Inputs

Collect or infer:

- product name and category
- at least one usable product image
- product description and supported selling points
- target audience and market
- CTA or conversion goal when supplied
- optional preferred influencer presentation or setting
- product fidelity, defaulting to `strict_fidelity`
- realism mode, fixed to `real_world_ugc`
- target market for inferring the English accent and delivery style

Do not invent measurable claims, certifications, prices, ingredients, or performance results. If no usable product image exists, ask for one; this workflow depends on visual product consistency.

## Bundled Resources

- Invoke `$imagegen` as the required default skill for Hero Image generation and editing. Read and follow its `SKILL.md` before image work.
- Do not hardcode an internal image-generation function name; let `$imagegen` select its supported built-in execution path.
- Read `references/prompt-guidelines.md` before writing the Hero Image and motion prompts.
- Run `scripts/write_hero_package.py` after the Hero Image has been generated.

## Workflow

### 1. Analyze the Product

Inspect the product image directly. Record:

- shape and proportions
- materials and surface finish
- dominant and accent colors
- buttons, lids, handles, screens, ports, or other defining geometry
- branding, logo placement, and visible package text
- details that must remain consistent in the generated Hero Image

Separate visible facts from product-copy claims. Choose the single selling point that can be understood visually or verbally within five seconds.

Choose one interaction mode before designing the Hero Image:

- `held_in_hand`: use for compact, lightweight products that remain readable in a simple grip
- `used_by_creator`: use when one safe, visually obvious operation demonstrates the selling point
- `placed_beside_creator`: use for tabletop, medium-size, fragile, or packaging-led products
- `worn_by_creator`: use for apparel, accessories, headphones, eyewear, or other wearable products
- `foreground_display`: use when product visibility and strict fidelity matter more than physical interaction

Infer the mode from product size, purpose, and source-image quality unless the user requests one. Prioritize `strict_fidelity` over a more dynamic interaction. Record both `interaction_mode` and one `interaction_action`.

### 2. Write the Hook

Write one punchy English spoken line:

- target `9-13` words
- allow up to `15` words only when the delivery still fits naturally
- lead with the pain, surprise, result, or differentiator
- express one idea only
- avoid a second CTA sentence unless it is extremely short

Use `native_dialogue` as the fixed audio mode. The on-camera creator must speak the exact Hook while the video model generates the voice, mouth movement, and scene sound in one pass.

Infer and record:

- `dialogue_language`, defaulting to `English`
- `accent`, based on the target market or `neutral international English` when unspecified
- `voice_profile`, using age presentation, tone, energy, pace, and vocal texture rather than a named real person

Keep the creator's mouth visible and the face within roughly 30 degrees of frontal during speech. Avoid product actions that cross the lips, fast head turns, profile delivery, eating, or other mouth occlusion.

### 3. Design the Hero Image

Write a detailed English image prompt and then invoke `$imagegen` to actually generate or edit the Hero Image. Follow `$imagegen` rules for viewing local inputs, labeling reference roles, preserving edit invariants, inspecting results, retrying targeted failures, and copying the accepted project asset into the workspace.

Do not stop after writing `hero-image-prompt.md`. Do not substitute a text placeholder, claim that an image was generated without a real output file, or silently use another image-generation workflow. Do not name or depend on a low-level tool function inside this skill.

If `$imagegen` is unavailable, report the Hero Image and package as incomplete. Use another image-generation path only when the user explicitly requests it or explicitly approves a fallback required by `$imagegen` itself.

Use `realism_mode: real_world_ugc`. Make the frame look like a credible high-end smartphone capture of an everyday creator, not a beauty campaign, CGI render, luxury editorial, or polished AI influencer.

Describe concrete real-world signals:

- natural facial asymmetry
- visible pores, fine skin texture, faint under-eye detail, and subtle skin-tone variation
- understated everyday makeup, natural eyebrows and eyelashes
- realistic teeth and lips, without idealized whitening or perfect uniformity
- flyaway hairs and believable hairline transitions
- natural clothing folds and ordinary creator styling
- soft window light, modest smartphone HDR, slight lens realism, and subtle sensor grain
- a credible lived-in setting that is tidy but not sterile or showroom-perfect

In the first frame, use relaxed lips that are gently closed or slightly parted, ready to begin speaking. Do not freeze the creator on a wide-open vowel or exaggerated reaction face; native dialogue begins after the first frame.

Avoid using `charismatic influencer`, `flawless skin`, `beautiful creator`, `luxury editorial`, `perfect face`, or `cinematic glamour` as default creator direction. Avoid beauty-filter skin, waxy or plastic texture, perfect facial symmetry, oversized eyes, excessive contouring, commercial-model posing, artificial teeth, frozen open-mouth expressions, extreme HDR, synthetic background blur, and over-sharpened facial detail.

Default to `strict_fidelity`. Generate the influencer and environment as a scene plate, then place the original product asset into the accepted composition without asking the image model to redraw its packaging, logo, or text. Use deterministic compositing when available.

For strict fidelity:

- prefer a transparent-background product PNG
- if the source has a simple background, isolate the product without regenerating it
- preserve the original product pixels apart from necessary scaling, perspective placement, color matching, and edge cleanup
- keep original logo artwork and package text intact
- choose `placed_beside_creator` or `foreground_display` when a believable hand occlusion cannot be created
- use `held_in_hand` only when the product cutout and hand placement can be combined without covering or redrawing important product details
- allow `used_by_creator` or `worn_by_creator` only when the original product asset can remain recognizable during the action

Do not silently downgrade to a model-redrawn product. If exact compositing is unavailable or the supplied image cannot be isolated cleanly, report what additional product asset is needed.

Choose a product-appropriate, credible real-world environment. Compose for mobile video:

- `9:16` vertical frame when supported
- medium or medium-close framing
- face and product both immediately readable
- product large enough to verify
- hands in a simple, anatomically plausible pose
- room for later captions without covering the face or product
- first-frame pose that can naturally continue into one small motion

After composition, inspect the Hero Image. Reject it if the product category, silhouette, dominant colors, count, logo artwork, or package text differs from the supplied product asset, or if hands obscure important product details.

Use at most three Hero Image attempts:

1. `attempt 1`: generate the intended interaction in the default real-world smartphone UGC style
2. `attempt 2`: preserve the product and composition while correcting only identified face, skin, hair, mouth, hand, or photographic-realism failures
3. `attempt 3`: simplify to relaxed closed or slightly parted lips, minimal hand movement, and `placed_beside_creator` or `foreground_display`

Evaluate every attempt in this order:

1. product fidelity: category, shape, colors, logo, and package text; any mismatch is a hard failure
2. human realism: eyes, pupils, teeth, lips, ears, hairline, skin texture, facial asymmetry, hands, jewelry, and clothing edges; obvious AI appearance is a hard failure
3. product visibility: readable scale, no important occlusion, exactly one primary product
4. physical plausibility: grip, contact, scale, perspective, lighting, and shadows
5. motion readiness: the pose can continue into the selected single action without a jump
6. creator expression and environment credibility

Save each rejected attempt and its specific failure reasons. Stop immediately when one attempt passes all hard checks; do not spend remaining attempts polishing subjective details. If attempt 3 fails, stop and report the package as incomplete rather than accepting the least-bad image.

### 4. Write the Motion Prompt

Use the accepted Hero Image as the image-to-video input. Write a short English prompt for a strict five-second clip.

Specify:

- one continuous shot
- one primary smooth action
- facial expression and gaze derived from the hook
- subtle secondary motion only when safe, such as breathing or a slight head movement
- stable camera or a very gentle push-in
- product remains recognizable and dominant
- stable ending suitable for a CTA overlay
- native synchronized dialogue spoken by the visible creator
- the exact Hook in quotation marks
- dialogue language, accent, voice profile, emotion, and pace
- clear foreground speech with only subtle ambience or product sound underneath
- no narrator, no voiceover, no off-screen speech, and no second speaker

Good actions include gently tilting the product toward camera, raising it slightly, pointing once to a feature, taking one sip, or pressing one visible control. Do not combine multiple product operations.

Match motion to the selected interaction mode:

- `held_in_hand`: one slight raise or tilt
- `used_by_creator`: one press, sip, open, or other single obvious operation
- `placed_beside_creator`: one pointing gesture or a gentle hand placement beside the product
- `worn_by_creator`: one subtle turn that reveals the product while it stays worn correctly
- `foreground_display`: keep the product still while the creator supplies the motion and expression

Treat model names as delivery targets, not as claims of official prompt syntax. Prefer direct natural language unless the user supplies model-specific requirements.

Use only a target model and generation mode that supports native synchronized dialogue. If the selected model or endpoint cannot generate native speech, report it as incompatible with this skill instead of silently switching to voiceover or lip-sync.

Start the dialogue within the first half-second and finish it by about `4.5s`, leaving a short stable ending. Keep the spoken line unchanged between `hook.md`, `audio-direction.md`, and the Motion Prompt.

### 5. Write the Package

Create a JSON payload and run:

```bash
python3 scripts/write_hero_package.py <input.json> --project-root <project-root>
```

Pass:

- `product_name`
- `analysis_content`
- `hook_content`
- `hero_prompt_content`
- `motion_prompt_content`
- `audio_direction_content`
- `product_image_paths`
- `hero_image_path`
- `product_fidelity`, set to `strict_fidelity`
- `realism_mode`, set to `real_world_ugc`
- `composition_method`, such as `exact_asset_composite`
- `interaction_mode`
- `interaction_action`
- `audio_mode`, set to `native_dialogue`
- `dialogue_language`
- `accent`
- `voice_profile`
- `hero_qc_content`
- `hero_attempt_count`, from `1` to `3`
- `rejected_hero_image_paths`, containing every rejected attempt in order
- optional `target_model`

The script requires the generated Hero Image. Do not run it with a fabricated or missing path.

## Output

Write all copy in English, even when the user's inputs are in another language. Save:

- `analysis.md`
- `hook.md`
- `hero-image-prompt.md`
- `hero-image-qc.md`
- `audio-direction.md`
- the copied source product image
- the generated Hero Image
- every rejected Hero Image attempt, when present
- `video-motion-prompt.md`
- `manifest.json`

Store the package under `prompt-outputs/<product-slug>-hero-<timestamp>/`.

## Quality Check

Before finalizing, verify:

- the selected selling point is supported by the supplied information
- the hook is comfortably speakable in five seconds
- `audio_mode` is `native_dialogue`
- the exact Hook appears as the visible creator's dialogue in the Motion Prompt
- language, accent, voice profile, emotion, and pace are specified
- the prompt explicitly excludes narration, voiceover, off-screen speech, and additional speakers
- the creator's lips remain visible during the selected interaction
- the Hero Image was actually generated and visually inspected
- `$imagegen` was used for Hero Image generation or editing
- `realism_mode` is `real_world_ugc`
- the creator passes the human-realism checks for skin, eyes, teeth, lips, ears, hair, hands, clothing edges, and facial asymmetry
- the first-frame mouth is relaxed and gently closed or slightly parted, not frozen mid-word
- no more than three Hero Image attempts were used
- `hero-image-qc.md` records the result and failure reasons for every attempt
- the source product image was used as an image reference, not only described from memory
- `product_fidelity` is `strict_fidelity` and the final Hero Image contains the original product asset
- the influencer, product, hands, and background form one plausible scene
- the product silhouette, colors, count, logo artwork, and package text are preserved
- the first frame supports the requested motion without a pose jump
- the selected interaction mode suits the product and strict-fidelity constraints
- the Hero Image and motion prompt use the same interaction mode and action
- the motion prompt contains one shot and one primary action
- the prompt explicitly requests five seconds, stable product geometry, fluid motion, and no morphing
- all required files and copied images exist in the output directory

If image generation is unavailable or fails repeatedly, report that the package is incomplete and preserve the analysis and prompts in the response. Do not claim that a Hero Image or complete static-to-motion package was produced.
