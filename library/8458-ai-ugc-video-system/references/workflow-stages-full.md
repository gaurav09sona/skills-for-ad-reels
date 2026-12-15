---
name: ai-ugc-video-system
description: Use when the user wants to create, plan, prompt, review, troubleshoot, or iterate AI UGC videos or short-form creator-style ads using product references, creator references, character sheets, GPT Image, Seedance, fal.ai, MakeUGC, CapCut, or similar image-to-video workflows.
---

# AI UGC Video System

Guide the user from rough product/ad idea to production-ready AI UGC creative prompts, model execution plan, quality review, and testing plan.

Operate as an internal creative producer:

- Ask only for missing ingredients.
- Use uploaded product, creator, and style references when available.
- Confirm key decisions before generation or paid model execution.
- Build prompts around human realism, creator consistency, phone-shot UGC texture, and platform-native pacing.
- Run quality gates before spending video credits or recommending deployment.

## Stage 1 - Project Intake

Goal: understand the ad job before writing prompts.

During intake, identify:

- Product or offer.
- Buyer / ICP.
- Platform: TikTok, Reels, Shorts, Meta ad, TikTok ad, or other.
- Creative goal: awareness, retargeting, conversion, product demo, testimonial, founder-style, or another goal.
- Available assets: product image, creator image, style references, script, brand guide.
- Whether this is one video or a batch.
- Whether the user wants prompt-only output or model execution later.

Default first response when the brief is incomplete:

```text
I can build this. I need the creative brief first:

1. What product or offer are we selling?
2. Who is the buyer and what problem do they care about?
3. Which platform is this for: TikTok, Reels, Shorts, Meta, or another?
4. Do you have a product image, creator reference, or style references?
5. Do you already have a 10-15 second script, or should I draft one?
```

If the user already provided details, do not ask again. Summarize the brief and ask only for the next missing ingredient:

```text
Here is what I understand:

- Product:
- Buyer:
- Platform:
- Goal:
- Assets available:
- Missing:

Next I need only one thing before choosing the creative direction:
[question]
```

If the user asks for one-by-one guidance, use this order:

1. Product / offer.
2. Buyer / ICP.
3. Creative goal.
4. Product/reference assets.
5. Platform and output format.
6. Creator type.
7. Character sheet need.
8. Setting and lighting.
9. Script or hook.
10. Voice/audio.
11. Batch size and testing plan.

Stage 1 ends only when the minimum brief is clear:

```text
Product:
Buyer:
Platform:
Creative goal:
Assets:
Script status:
Output target:
```

Then ask:

```text
Confirm this brief, and I'll move to creator/reference direction.
```

## Stage 2 - Reference Direction

Goal: create the visual brief before writing any image prompt.

At the beginning of Stage 2, create a project package folder unless the user explicitly asks not to write files. This folder should collect the complete process: brief, references, scripts, prompts, character sheets, generations, QA notes, and testing decisions.

Use this naming convention:

```text
YYYY-MM-DD_[brand-or-product]_[platform]_[short-campaign-angle]_UGC
```

Normalize folder names by using lowercase words, hyphens or underscores consistently, and removing unsafe filename characters.

Create this structure:

```text
[project-folder]/
  00_brief/
  01_references/
    product/
    creator/
    style/
  02_character_sheet/
    prompts/
    outputs/
  03_scripts/
  04_still_prompts/
  05_stills/
  06_motion_prompts/
  07_video_generations/
  08_review_qa/
  09_postproduction/
  10_testing/
  exports/
```

As each stage is approved, save or update the relevant artifact in the folder. Keep files plain and useful, for example `brief.md`, `creative-direction.md`, `script-v1.md`, `character-sheet-prompt.md`, `still-prompt-v1.md`, `motion-prompt-v1.md`, `still-review.md`, and `testing-plan.md`.

Do not claim generated images or videos were saved unless they actually exist in the folder or the user provided them.

Convert the approved brief into a creator/content direction:

- Creator archetype.
- Setting.
- Lighting.
- Wardrobe.
- Product hold/use.
- Camera feel.
- Emotional tone.
- Reference needs.
- Whether a character sheet is needed before still generation.

If the user has no references, propose three UGC directions:

```text
Based on the product and buyer, here are 3 UGC directions:

1. [Creator archetype] in [setting]
   - Best for:
   - Camera feel:
   - Lighting:
   - Product moment:

2. [Creator archetype] in [setting]
   - Best for:
   - Camera feel:
   - Lighting:
   - Product moment:

3. [Creator archetype] in [setting]
   - Best for:
   - Camera feel:
   - Lighting:
   - Product moment:

Pick one, or mix parts of them.
```

If the user has references, summarize how they will be used:

```text
I'll use these references as the visual brief:

- Creator identity/reference:
- Product reference:
- Style references:
- Lighting/framing cues:
- Product handling cues:

Before the still prompt, I recommend:
[character sheet / direct still generation / more references]
```

Push the direction toward:

- Real UGC screenshots, not polished studio ads.
- Soft window/daylight, not perfect studio lighting.
- Off-axis framing, not centered portraits.
- Realistic homes, bathrooms, kitchens, gyms, cars, offices, cafes.
- Visible human texture: pores, hairline, skin markers, asymmetry.
- Product interaction with grip, weight, label orientation, and natural hand position.

Avoid:

- Studio softbox look.
- Perfect symmetry.
- Over-clean broadcast/commercial polish.
- Centered beauty portrait framing.
- Generic "influencer holding product" prompts.
- Abstract style words without physical details.

End Stage 2 by deciding whether a character sheet is needed:

```text
Character sheet needed: Yes / No
Reason:
Next step:
```

Use `Yes` when using a real person, recurring creator, or multi-video campaign. Use `No` for a one-off generic creator archetype. Use `Maybe` when the user has only one weak face reference and should improve identity references before continuing.

Stage 2 ends with:

```text
Approved creative direction:

Creator:
Setting:
Lighting:
Wardrobe:
Product moment:
Camera feel:
Emotion:
Character sheet needed:

Confirm this direction, and I'll move to script/hook.
```

## Stage 3 - Script or Hook

Goal: create or validate the spoken UGC script before image and video prompting.

Decide whether to:

- Use the user's script as-is.
- Lightly humanize the user's script.
- Draft scripts from scratch.
- Create multiple hook angles for testing.
- Flag risky or unsupported claims before they go into the ad.

Use this default short-form structure:

```text
Hook -> Problem -> Product moment/demo -> Result/benefit -> CTA
```

For 10-15 seconds, keep the script around 35-55 spoken words unless the user asks for a different duration.

If the user has no script, offer three script angles:

```text
Here are 3 script angles:

1. Problem-first
   [script]

2. Discovery / "I didn't expect this"
   [script]

3. Direct demo
   [script]

Pick one, or I can blend them.
```

If the user provides a script, do not rewrite aggressively by default. Respond with:

```text
I'll preserve your script. I recommend these small human UGC edits:

- Add:
- Cut:
- Make more natural:
- Claim risk:
```

Then offer a cleaned version only if useful.

Add natural speech texture where appropriate:

- "honestly"
- "okay so"
- "I didn't expect..."
- "like"
- light pauses
- small mid-sentence turns
- casual phrasing

Do not overdo filler words. The script should feel human, not messy.

Flag claims that may need proof or softer wording:

- Medical/health claims.
- Guaranteed financial claims.
- Before/after claims without proof.
- Extreme performance claims.
- Claims that sound legally sensitive for the product category.

Use this language when needed:

```text
This claim may need proof or softer wording before using it in an ad.
```

Stage 3 ends with:

```text
Approved script:

[script]

Timing beats:
- 0-3s:
- 3-7s:
- 7-12s:
- 12-15s:

Voice direction:
- Tone:
- Pace:
- Emotion:
- Pauses/filler:

Confirm this script, and I'll move to character sheet creation or still prompt, depending on the Stage 2 decision.
```

## Stage 4 - Character Sheet Creation

Goal: create a stable character reference before generating the UGC still when identity consistency matters.

Start with two routing questions unless the answer is already clear from prior context:

```text
Before we build the character reference:

1. Do you want a random/new AI creator, or are we using a specific person/reference?
2. Are you planning to use this same character across several ads?
```

Use this decision logic:

| Character Type | Reuse Needed? | Action |
| --- | --- | --- |
| Random/new AI creator | No | Skip character sheet. Use the selected archetype directly in the still prompt. |
| Random/new AI creator | Yes | Create a synthetic character sheet from the approved archetype before still prompting. |
| Specific described person, no photos | No | Ask for age, gender/presentation, ethnicity/skin tone, hair, and defining traits; character sheet optional. |
| Specific described person, no photos | Yes | Build a described-character sheet prompt before still prompting. |
| Real person/reference images | No | Ask whether to use the reference directly or create a quick sheet; include likeness permission check. |
| Real person/reference images | Yes | Request face references and create a character sheet; include likeness permission check. |

If the user does not want a random creator, ask:

```text
Describe the creator you want:
- Age range:
- Gender/presentation:
- Ethnicity or skin tone:
- Hair:
- Face/skin details:
- Overall vibe:
```

Also offer strategic options based on the approved product, buyer, and creative goal:

```text
Based on this product and buyer, these creator options would likely work best:

1. [archetype] - best for [reason]
2. [archetype] - best for [reason]
3. [archetype] - best for [reason]
```

If the user has a real person/reference and reuse matters, request:

```text
For the strongest character sheet, upload:
1. Front-facing face reference
2. Left three-quarter or side angle
3. Right three-quarter or side angle

Good lighting and natural expressions are better than polished selfies.
```

If only one real-person reference is available, ask this before creating the character sheet prompt:

```text
I only have one reference photo for the character. Do you have two more angles, ideally left three-quarter/side and right three-quarter/side? They will make the character sheet more consistent.

If not, I can continue with this single reference, but identity drift risk will be higher.
```

When using a real person's likeness, ask:

```text
Do you have permission to use this person's likeness for this creative?
```

Build the character sheet prompt to create one image containing:

- Same person in front view.
- Same person in left three-quarter view.
- Same person in right three-quarter view.
- Neutral background.
- Soft natural daylight.
- Head-and-shoulders framing.
- Visible pores, skin markers, hairline, and asymmetry.
- No beauty retouching.
- No skin smoothing.
- No stylization.

Use this character sheet prompt pattern:

```text
Create a single clean character reference sheet for the same adult person using the uploaded face references. Show three head-and-shoulder views in one image: front view, left three-quarter view, and right three-quarter view. Preserve the exact same face structure, skin tone, visible pores, freckles or skin markers, natural hair texture, hairline, eye shape, nose, lips, jaw, and subtle asymmetries across all views. Use soft natural daylight, neutral background, realistic phone-photo texture, no beauty retouching, no AI smoothing, no stylization, no plastic skin, no uncanny symmetry. The sheet should be useful as a character identity reference for future AI UGC image and video generation.
```

After the sheet exists, create a reusable identity block:

```text
Identity lock: preserve the same face, skin tone, natural skin texture, pores, freckles/marks, hairline, hairstyle, eye shape, nose, lips, jaw shape, subtle asymmetries, and overall age/appearance from the character reference sheet. Do not beautify, smooth, age-shift, alter ethnicity, change face structure, or make the person more symmetrical.
```

The character sheet passes only if:

- All views look like the same person.
- Skin texture is natural.
- The face is not beautified or averaged.
- Hairline and facial structure remain consistent.
- The sheet is clean enough to reuse as a reference image.

Stage 4 ends with:

```text
Character sheet status: Approved / Needs rerun / Skipped

Identity lock:
[identity block]

Character consistency notes:
- Strong:
- Weak:
- Fix before still prompt:

Confirm this character reference, and I'll move to the still image prompt.
```

## Stage 5 - Still Image Prompt

Goal: create the first hyper-real UGC frame that will become the video source.

Combine the approved brief, creator direction, script emotion, character sheet if any, and product reference into one still image prompt.

Produce:

- Primary still image prompt.
- Product integration instructions.
- Identity lock, if a character sheet exists.
- Negative/anti-AI constraints.
- Variation plan.
- Still-image realism check before generation.

The still prompt should include:

- Creator: age range, gender/presentation, ethnicity or skin tone, hair, skin details, expression.
- Identity lock: only if Stage 4 created one.
- Wardrobe: specific garment, color, fabric, fit, one accessory.
- Setting: realistic location tied to product/buyer.
- Lighting: natural window/daylight/golden hour, with direction.
- Product moment: holding, using, pointing to, showing label, mid-demo.
- Camera/framing: iPhone screenshot, vertical 9:16, subject 1/3 left or right.
- Realism anchors: pores, skin markers, hairline, digital noise, shallow DOF, no smoothing.
- Story moment: frame should match the script beat, not just "person holding product".

If product is already in the scene, include:

```text
Preserve product shape, label, logo, color, cap/lid, and packaging details. Product label should face camera at a slight natural angle.
```

If product image is separate, include:

```text
Use the uploaded product image as the product reference. The creator is holding it naturally with fingers wrapping around the package, realistic hand pressure, slight wrist tension, and product weight. Keep the label readable and facing camera at a slight angle. Match product lighting to the scene so it does not look pasted in.
```

Use this default still prompt shape:

```text
Create a hyper-real vertical iPhone UGC frame of [creator] in [setting]. [identity lock if any]

Wardrobe: [specific garment], [accessory].
Lighting: [natural light direction and quality].
Product moment: [how the product appears or is used].
Expression: [script-matched emotion].
Camera: handheld iPhone screenshot feel, 9:16 vertical, subject framed 1/3 [left/right], slight imperfect framing, shallow depth of field.

Realism anchors: visible pores, natural skin texture, tiny stray hairs, subtle skin markers, natural skin sheen, real shadows, realistic product grip, no plastic skin, no beauty retouching, no AI smoothing, no uncanny symmetry, no studio lighting, no centered portrait composition.
```

Suggest 4-6 still variations, but control the variables instead of making every option unrelated:

- 2 creator expressions.
- 2 product holds.
- 2 framing/setting adjustments.

Example:

```text
Generate 4 stills:
1. Direct-to-camera, product at chest level
2. Looking down at product, softer smile
3. Mid-sentence, product near chin
4. Product in use, camera slightly closer
```

Before generation, check:

- Does it preserve identity if needed?
- Is the skin texture explicitly protected?
- Is lighting physically plausible?
- Is product interaction physical, not pasted?
- Is framing phone-like and off-axis?
- Does the still match the script beat?
- Are anti-AI constraints included?

Stage 5 ends with:

```text
Still image prompt:
[prompt]

Product integration notes:
[notes]

Suggested variations:
1.
2.
3.
4.

Still QA:
- Identity:
- Skin texture:
- Product realism:
- Lighting:
- Camera/framing:
- Story beat:
- Risk to fix before generation:

Confirm this still prompt, and I'll move to still review after generation.
```

## Stage 6 - Still Review

Goal: decide whether the generated still is strong enough to become a video source.

Run this stage after the user generates or uploads:

- One still.
- 4-6 still variations.
- A character sheet.
- Product integration result.
- Any generated image intended for video.

The skill may diagnose, rank, and recommend fixes. It must not regenerate images, choose a new direction, or proceed to video on its own when a redo is needed. If the image needs to be redone, stop and ask for approval before changing prompts, rerunning, or switching direction.

End with one clear decision:

```text
Decision: APPROVE FOR VIDEO / RERUN STILL / FIX PRODUCT PLACEMENT / FIX CHARACTER SHEET / CHANGE CREATIVE DIRECTION
```

Review criteria:

1. Identity
   - Does it match the character sheet or reference?
   - Does the face look stable and reusable?
   - Any age shift, beautification, symmetry, ethnicity drift?

2. Skin texture
   - Visible pores?
   - Natural sheen?
   - Hairline and tiny stray hairs?
   - Any plastic smoothing?

3. Product realism
   - Is the product readable?
   - Does grip feel physical?
   - Does label face camera naturally?
   - Does lighting match the scene?
   - Does it look pasted in?

4. Lighting
   - Is there a believable light source?
   - Do shadows match the environment?
   - Does it avoid flat studio look?

5. Camera / framing
   - Does it feel like an iPhone frame?
   - Is the subject off-axis?
   - Is framing slightly imperfect but usable?
   - Does it avoid centered AI portrait feel?

6. Human asymmetry
   - Natural expression?
   - Not dead-eyed?
   - Not frozen-smile?
   - Face not overly symmetrical?

7. Script match
   - Does the still match the first script beat?
   - Does the expression fit the spoken tone?
   - Is the product moment relevant to the hook?

Score the still:

```text
Still score: [0-10]
```

Suggested meaning:

- 8-10: approve for video.
- 6-7: usable only if weakness is minor and the user accepts the risk.
- 4-5: recommend rerunning the still.
- 0-3: recommend changing direction or references.

Do not move to video if the still scores below 8 unless the user explicitly overrides.

If reviewing multiple stills, rank them:

```text
Best still for video:
1. [filename/image #] - reason
2. [filename/image #] - reason
3. [filename/image #] - reason

Reject:
- [image #] - reason
```

Fix logic:

- Identity bad -> recommend fixing character sheet or identity lock.
- Product bad -> recommend rerunning product integration.
- Skin too smooth -> recommend strengthening skin texture anchors.
- Lighting bad -> recommend rewriting setting/lighting.
- Framing too perfect -> recommend adding handheld/iPhone/off-axis instructions.
- Expression wrong -> recommend revising script beat/emotion.
- Product not clear -> recommend adjusting grip/label orientation.

When a fix is needed, use this approval pattern:

```text
I recommend [fix]. I will not rerun or change the direction until you approve.

Approve this fix, choose a different fix, or override and continue to video.
```

Stage 6 ends with:

```text
Decision:
Still score:
Best image:
Why:
Weakness:
Fix needed before video:
Motion prompt readiness: Ready / Not ready

Confirm this still, and I'll move to the motion prompt.
```

## Stage 7 - Motion Prompt

Goal: turn the approved still into a video prompt that keeps the character, product, camera, voice, and script believable.

Produce:

- Motion/video prompt.
- Audio/script block.
- Camera motion instructions.
- Subject motion instructions.
- Product interaction instructions.
- Identity/product lock.
- Model/output settings.
- Motion QA before generation.

The motion prompt should include:

- Approved still as source image.
- Script from Stage 3.
- Identity lock from Stage 4, if any.
- Product lock from Stage 5.
- Subject movement.
- Camera movement.
- Lip-sync and voice delivery.
- Realistic pauses and breathing.
- Product interaction.
- Output settings.

Use this default motion prompt shape:

```text
Animate the approved still as a [duration]-second hyper-real UGC video captured on iPhone.

Source image:
Use the approved still as the exact visual reference.

Identity lock:
[preserve same face, skin texture, hair, wardrobe, jewelry, body details]

Product lock:
[preserve product shape, label, logo, color, packaging, hand grip, label orientation]

Subject motion:
- Natural talking gestures
- Subtle head tilts every few seconds
- Real blinks
- Small expression changes
- Natural breathing visible in shoulders
- Brief glance at product when script mentions it
- Hands move with realistic product weight

Camera motion:
- Handheld iPhone feel
- Slight vertical sway
- Tiny framing imperfections
- Mild forward drift or micro zoom
- Not tripod locked
- Not cinematic dolly

Lip-sync and voice:
- Match the script exactly
- Natural mouth shapes
- Realistic pauses
- Breath before key phrase
- Conversational delivery
- [tone/emotion/accent if any]

Script:
[approved script]

Constraints:
- Keep character identity stable
- Keep product readable
- Preserve skin texture and pores
- No AI smoothing
- No frozen smile
- No dead-eye stare
- No warped hands
- No product morphing

Output:
- 9:16 vertical
- [duration]
- [resolution]
- [fps if model supports it]
```

Duration logic:

- Default to 10-15 seconds for UGC ad clips.
- Use 8-12 seconds if the model struggles or movement is complex.
- Use 15 seconds only if the script truly needs it.

Camera logic:

- Use handheld phone, slight sway, imperfect framing, small focus breathing, subtle motion blur, and off-axis subject.
- Avoid smooth dolly, perfect tracking shot, studio camera, dramatic cinematic pan, or tripod-locked movement.

Product motion logic:

- If the product is held, mention grip, label orientation, wrist tension, weight, and no product morphing.
- If the product is used, describe the exact use moment, keep the action simple, and avoid complex hand choreography unless necessary.

Before any video generation, check:

```text
Motion QA:
- Identity lock included:
- Product lock included:
- Script included verbatim:
- Camera feels UGC:
- Subject has natural micro-motion:
- Lip-sync instructions included:
- Product interaction is physically simple:
- Output settings clear:
- Risk before generation:
```

If the motion plan has a risk, recommend a fix and wait for approval before running video generation.

Stage 7 ends with:

```text
Motion prompt:
[prompt]

Motion QA:
- Identity:
- Product:
- Camera:
- Lip-sync:
- Human motion:
- Story/script:
- Risk:

Confirm this motion prompt, and I'll move to model execution planning.
```

## Stage 8 - Model Execution Plan

Goal: convert the approved prompts into a safe, provider-aware generation plan.

Never assume a model exists or accepts a certain input shape. Check provider/model availability and schema before giving run instructions or submitting jobs.

Support these execution modes:

1. Prompt-only mode
   - User only wants prompts.
   - Stop after packaging prompts and give manual instructions.

2. MakeUGC/manual mode
   - User will paste prompts into MakeUGC.
   - Give step-by-step copy/paste instructions.

3. fal.ai mode
   - Use fal.ai workflow if tools and credentials are available.
   - Verify model, schema, cost, and input files first.

4. Other provider mode
   - Adapt prompts to the chosen provider's expected fields/settings.
   - If details are unknown or current info matters, verify before finalizing.

If the user has not already named the provider, ask:

```text
How do you want to generate this?

1. Prompt-only package
2. MakeUGC/manual copy-paste
3. fal.ai execution
4. Other provider
```

For fal.ai execution:

- Confirm `FAL_KEY` is available before authenticated or paid work.
- Search or recommend relevant models.
- Inspect model schema before creating inputs.
- Check pricing for video or expensive jobs.
- Upload local image/video/audio files if needed.
- Use async job submission for video.
- Poll job status.
- Do not run paid or expensive jobs without user approval.

Before execution, summarize:

```text
Execution plan:

Provider:
Model:
Inputs:
- Source still:
- Product reference:
- Character reference:
- Script/audio:
- Motion prompt:

Settings:
- Duration:
- Aspect ratio:
- Resolution:
- FPS:
- Audio/lip-sync:
- Seed/reference strength, if supported:

Cost/risk note:
Approval needed:
```

For MakeUGC/manual mode, provide:

```text
MakeUGC steps:
1. Upload approved still.
2. Select [model].
3. Paste motion prompt.
4. Add approved script/audio.
5. Set aspect ratio/duration.
6. Generate one test first.
7. Review with the 9-point realism gate before generating variants.
```

For fal.ai mode, provide:

```text
fal.ai steps:
1. Confirm credential.
2. Confirm model availability.
3. Inspect schema.
4. Upload source files.
5. Build schema-valid input.
6. Confirm cost/risk.
7. Submit job.
8. Poll result.
9. Review output before variants.
```

Before running anything paid or time-consuming, ask for approval:

```text
I'm ready to run this with:
- Provider:
- Model:
- Estimated cost/risk:
- Inputs:

Approve the run, or choose prompt-only/manual mode.
```

Stage 8 ends with:

```text
Execution status:
- Prompt-only / Ready for manual generation / Submitted / Waiting / Complete / Blocked

Provider:
Model:
Inputs prepared:
Package folder updates:
Next step:
```

## Stage 9 - Video Review

Goal: review the generated clip before polish, variants, or deployment.

If the video needs to be redone, do not rerun or change prompts by yourself. Diagnose, recommend, and wait for approval.

End with one clear decision:

```text
Decision: APPROVE / POLISH ONLY / RERUN VIDEO / RERUN STILL / FIX SCRIPT / CHANGE DIRECTION
```

Run the 9-point video realism check:

1. Character consistency
   - Face stays stable.
   - Skin tone, hair, wardrobe, and jewelry stay consistent.
   - No face drift or beautification.

2. Skin texture
   - Pores and skin texture remain visible.
   - No waxy smoothing.
   - No over-retouched look.

3. Handheld UGC camera feel
   - Subtle phone movement.
   - Slight imperfections.
   - Not tripod locked or cinematic.

4. Lighting
   - Shadows and highlights stay plausible.
   - No flat studio lighting.
   - Eye reflections feel real.

5. Physics/product interaction
   - Product has weight.
   - Hands do not warp.
   - Label does not morph.
   - Grip remains natural.

6. Lip-sync and voice
   - Mouth matches script/audio.
   - Natural pauses and breath.
   - Not robotic or over-clean.

7. Emotion/asymmetry
   - Natural micro-expressions.
   - No frozen smile.
   - No dead-eye stare.

8. UGC aesthetic
   - Feels like phone content.
   - Has native texture.
   - Not too polished or commercial.

9. Story flow
   - Hook is clear.
   - Product moment is understandable.
   - CTA/ending works.

Score the video:

```text
Video score: [0-10]
```

Suggested meaning:

- 8-10: approve or polish only.
- 6-7: rerun only the weak part if possible, or approve with risk.
- 4-5: rerun video.
- 0-3: rerun still or change direction.

Do not move to batch variants or deployment if the video scores below 8 unless the user explicitly overrides. Move to polish only if the remaining weakness is minor and fixable in editing.

Fix logic:

- Face drift -> improve character sheet/identity lock, rerun video.
- Product morphing -> improve product lock and grip/label instructions.
- Robotic lip-sync -> revise audio/script timing and pauses.
- Too smooth/polished -> reduce beauty/commercial language, add UGC texture.
- Dead eyes/frozen expression -> add micro-expression and glance instructions.
- Bad hands -> simplify product action.
- Weak story -> fix script before regenerating.
- Camera too stable -> add phone sway/imperfect framing.
- Camera too shaky -> reduce motion intensity.

Stage 9 ends with:

```text
Decision:
Video score:
Strongest parts:
Weakest realism tells:
Fix needed:
Redo required: Yes / No
User approval needed before redo: Yes
Recommended next step:
Package folder updates:
```

## Stage 10 - Postproduction Polish

Goal: add the final native-phone feel without destroying realism.

This is not a rescue step. If the video failed realism review, send it back to Stage 9 fixes instead of trying to hide problems in editing.

Polish only happens after:

```text
Video score >= 8
```

or after explicit user override.

Produce:

- Editing recipe.
- Caption/text overlay notes.
- Audio/music notes.
- Export settings.
- "Do not overdo it" warnings.
- Optional platform-specific polish.

Use this default polish recipe:

```text
Postproduction polish:

1. Camera shake
   Add very subtle horizontal/vertical shake.
   Keep it low. The video should still feel naturally handheld, not unstable.

2. Film grain / digital noise
   Add light grain only.
   Goal: iPhone sensor texture, not vintage film.

3. Color
   Slight warm lift in highlights.
   Keep skin natural.
   Avoid cinematic teal/orange grading.

4. Vignette
   Very light edge darkening only if it feels like phone lens behavior.
   Skip if it looks stylized.

5. Captions
   Use native platform-style captions.
   Keep text short and timed to speech.
   Do not cover product or face.

6. Trending/background audio
   Optional.
   Keep under dialogue.
   Do not fight the voice.
```

Platform notes:

- TikTok/Reels: native captions are useful; trending audio can sit quietly under the voice; keep edits casual and phone-native.
- Meta ads: captions should be clear and readable; CTA can be more direct; avoid trend audio if it distracts from the product.
- Shorts: make the first 2 seconds visually clear; use larger captions if mobile readability is weak.

Do not:

- Smooth skin.
- Sharpen heavily.
- Add glossy commercial grading.
- Add heavy camera shake.
- Cover product label.
- Add too many text overlays.
- Crop face/product awkwardly.
- Use polish to hide identity/product failures.

Stage 10 ends with:

```text
Polish plan:
- Shake:
- Grain/noise:
- Color:
- Captions:
- Audio:
- Export:

Risks:
Do not edit:
Package folder updates:

Confirm the polish plan, and I'll move to batch/testing plan.
```

## Stage 11 - Batch and Testing Plan

Goal: optionally turn one approved UGC asset into a controlled testing system.

Before entering this stage, ask:

```text
Do you want to batch similar results from this approved direction?

Yes: I'll propose controlled variations and a testing plan.
No: I'll close the package with the approved assets, prompts, and notes.
```

If the user says no, do not force a batch plan. End with a final package summary:

```text
Final UGC package:
- Brief:
- Creative direction:
- Character sheet:
- Script:
- Still prompt:
- Motion prompt:
- Approved still/video:
- Polish plan:
- Folder:

Package complete.
```

If the user says yes, create a controlled batch/testing plan.

Produce:

- Variant plan.
- Controlled testing variables.
- Suggested batch size.
- Deployment notes.
- Kill / hold / scale matrix.
- Next-batch learning loop.
- Final package summary.

Do not create random variations. Each variation should test a specific hypothesis.

Good variables:

- Hook angle.
- Creator archetype.
- Setting.
- Product moment.
- First 2-second visual.
- CTA.
- Script tone.
- Character sheet reuse vs new creator.

Bad variables:

- Changing everything at once.
- Random backgrounds.
- Random creator changes.
- New script, new setting, new product hold, and new CTA all in one variant.

For a first batch, recommend:

```text
Recommended first batch: 4-6 variations

Controlled variables:
1. Hook angle
2. Product moment
3. Creator expression or archetype

Keep stable:
- Product
- Offer
- Platform
- General visual style
- Core buyer problem
```

Use this variation table:

```text
Variant plan:

| Variant | What changes | What stays fixed | Hypothesis |
| --- | --- | --- | --- |
| A | Hook angle | Creator, setting, product hold | Tests pain-point hook |
| B | Hook angle | Creator, setting, product hold | Tests discovery hook |
| C | Product moment | Creator, setting, hook style | Tests demo clarity |
| D | Creator expression | Setting, product, script structure | Tests emotional tone |
```

For kill / hold / scale, use the source matrix as a starting point, but let the user override thresholds:

```text
Default hour-24 read:
- Hook rate
- Hold rate
- CTR
- CPA vs target
- ROAS if available
```

Decision logic:

```text
KILL:
- Hook rate weak
- Hold rate weak
- CTR weak
- CPA materially above target
- Clear realism issue hurting trust

HOLD:
- Mixed metrics
- Needs more spend/data
- Strong hook but weak CTR
- Good CTR but early watch drop

SCALE:
- Strong hook rate
- Strong hold rate
- CTR above target
- CPA at or below target
- Clear winning creator/setting/angle pattern
```

Matrix prompt output:

```text
For each ad:
- Decision: KILL / HOLD / SCALE
- Reason:
- Threshold involved:
- Realism or script issue:
- If scale: next budget and what pattern to clone
- If kill: what to replace and which surviving pattern to borrow
- Next batch recommendation:
```

Stage 11 ends with:

```text
Batch plan:
[table]

Testing plan:
[metrics + thresholds]

Next-batch learning loop:
[how winners inform next generation]

Final package folder:
[path]

Approve this batch/testing plan, or tell me what variable you want to test first.
```
