# Influencer recreation from reference image

**Use when:** The user provides a photo of an influencer (or themselves) and wants to recreate that person in AI-generated content.

## Required flow (do NOT skip steps)

1. User provides a reference image
2. Agent analyzes the image (Step 1 below)
3. Agent writes a Nano Banana-style recreation prompt (Step 2)
4. **Generate a still image** with Nano Banana (PROVIDERS.md)
5. **User approves** the still image
6. **Only after approval** → generate video using the approved image as a Veo 3.1 / Seedance 2.0 `start_frame`

**Image step:** generate with Nano Banana (Pro for the strongest identity lock) and pass the original photo as `reference_images` so the model matches the person's appearance. Wait for the job, then open the result.

**Video step (after approval):** pass the approved still as `start_frame` to Veo 3.1 or Seedance 2.0 (on Higgsfield the still's job id works directly). Sora 2 isn't on Higgsfield. See [PROVIDERS.md](../../../../PROVIDERS.md).

## Workflow

### Step 1: Analyze the reference image

When the user shares an image, **dissect it systematically** using this checklist. Describe what you see — do not invent or assume details not visible.

**Face and features:**
- Estimated age range
- Skin tone (light / medium / olive / tan / deep / dark)
- Face shape (oval, round, square, heart, etc.)
- Distinctive features (dimples, freckles, beauty marks, jawline)

**Hair:**
- Color (natural shade — e.g. "warm chestnut brown," not just "brown")
- Length (above shoulder / shoulder-length / mid-back / long)
- Texture and style (straight, wavy, curly, coily; loose, pulled back, braided, etc.)
- Parting (center, side, none visible)

**Eyes and brows:**
- Eye color if visible
- Brow shape (arched, straight, thick, thin)
- Makeup if present (winged liner, smoky, natural, none)

**Makeup and skin:**
- Level (bare-faced, natural/minimal, glam, editorial)
- Lip color
- Skin finish (dewy, matte, natural)

**Body and pose:**
- Build (petite, slim, athletic, curvy, plus-size)
- Posture and pose (relaxed, confident, leaning, arms crossed, etc.)
- Hand position and gestures

**Clothing and accessories:**
- Garment type, color, fabric texture (e.g. "cream satin button-up blouse")
- Jewelry (earrings, necklace, rings — material and style)
- Other accessories (sunglasses, hat, bag)

**Lighting and environment:**
- Light direction and quality (golden hour side light, overhead fluorescent, ring light, window light)
- Background (blurred rooftop, bedroom, studio, street, nature)
- Color temperature (warm, neutral, cool)

**Vibe / energy:**
- Expression (warm smile, serious, candid laugh, pensive)
- Overall aesthetic (editorial, casual, glam, sporty, bohemian)

### Step 2: Write the recreation prompt

Combine the analysis into **one dense paragraph** (80-150 words) following this structure:

```
[Subject description with physical features] in [setting/environment].
[Clothing and accessories described specifically].
[Pose and expression]. [Lighting described as physical properties].
[Camera and style]. [Skin and texture realism cues].
```

**Rules:**
- Use **specific visual language**, not vague adjectives ("warm chestnut wavy hair past her shoulders" not "nice hair")
- Describe **lighting as physics** ("soft directional golden-hour light from camera-left creating gentle shadows on the right side of her face") not mood words alone
- Include **at least one texture cue** for realism ("visible skin texture," "fabric sheen," "individual hair strands catching light")
- Do NOT use celebrity names or real people's names in the prompt
- State aspect ratio and any framing (close-up, medium shot, etc.)

### Step 3: Present to user for approval of the PROMPT

Show the user:
1. Your **breakdown** of what you observed in the image (the analysis)
2. The **recreation prompt** you wrote
3. Ask if anything needs adjusting before generating the image

### Step 4: Generate the still image (Nano Banana)

Once the user approves the prompt:

1. Read **[nano-banana.md](nano-banana.md)** and follow the vendor guide's formula.
2. Encode the reference image as base64 if available locally (for `reference_images`).
3. Auto-upscale the image if needed (see SKILL.md "Image handling: auto-upscale small inputs").
4. Generate an image (PROVIDERS.md) with:
   - the session folder id, if you use a provider project (PROVIDERS.md)
   - `model` — default **`nano-banana-2`**; use **`nano-banana`** if the user asked for **Nano Banana Pro** (see [nano-banana.md](nano-banana.md))
   - `prompt` — the Nano Banana-aligned recreation prompt
   - `aspect_ratio` — match the reference image or user preference
   - `reference_images` — the original image (improves consistency)
5. Wait until the job finishes (PROVIDERS.md step 3).
6. **Post-generation QA:** Visually inspect the still (see [nano-banana.md](nano-banana.md) — Post-generation QA and Regeneration loop). If you see defects (extra fingers, bad hands, etc.), regenerate with a refined prompt — up to **2** retries after the first attempt. **Do not show the user a still as “the result” until QA passes or retries are exhausted** (if still bad after retries, explain and show attempts).
7. Keep **all** generated assets in the session output folder (and the provider project, if used) (including failed QA attempts if you keep those asset IDs).
8. Retrieve the image URL for the **QA-passed** (or best-effort) still and **show it to the user** next to the original reference.

### Step 5: User approves the still image

- Show the recreation result alongside the original reference — **after** internal QA and any auto-retries above.
- **Wait for explicit user approval** before proceeding to video.
- If the user is not satisfied, iterate on the prompt and regenerate (this is separate from automatic QA retries; follow credit confirmation rules in SKILL.md for new user-directed generations).

### Step 6: Generate video from approved image

Only after the user says the still looks good:

1. Upload the approved image (PROVIDERS.md step 1).
2. Pass it as `start_frame` for Veo 3.1 or Seedance 2.0.
3. Poll until `generated`, assign to session project, return watch/download URLs.

## Example

**Reference analysis:**
> Woman in her mid-20s, medium olive skin tone, oval face with subtle dimples. Warm chestnut brown wavy hair, shoulder-length, center-parted, individual strands catching light. Hazel-green eyes, natural arched brows. Minimal makeup — light coverage, nude lip, dewy skin finish. Slim build, relaxed upright posture. Wearing a cream satin button-up blouse, small gold hoop earrings. Soft golden-hour light from camera-left, shallow depth of field, blurred urban rooftop background. Warm confident smile with direct eye contact. Casual editorial vibe.

**Recreation prompt:**
```text
A woman in her mid-20s with medium olive skin, oval face, and subtle
dimples. Warm chestnut brown wavy hair, shoulder-length, center-parted,
individual strands catching golden light. Hazel-green eyes, natural
arched brows, minimal makeup with nude lip and dewy skin. She wears a
cream satin button-up blouse and small gold hoop earrings. Relaxed
upright posture, warm confident smile with direct eye contact. Soft
directional golden-hour light from camera-left creates gentle shadows.
Shallow depth of field, blurred urban rooftop background. Medium
close-up, editorial portrait style. Visible skin texture, fabric
sheen on blouse. Photorealistic.
```

## Tips for consistency across multiple generations

- Save the approved prompt text in `MASTER_CONTEXT.md` under a heading like **"Influencer: [name/alias]"** so future sessions can reuse it without re-analyzing.
- When generating video from the recreation, use the approved Nano Banana image as `start_frame` into Veo 3.1 or Seedance 2.0 (see [PROVIDERS.md](../../../../PROVIDERS.md) for upload and roles).
- Small wording changes between generations will drift the face. Keep the core description **frozen** and only vary pose, clothing, or setting in subsequent prompts.
