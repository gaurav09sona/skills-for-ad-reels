# Product showcase — AI person with product

**Use when:** The user wants to generate a video of an AI person holding, using, or demonstrating a physical product.

## Workflow

```
User provides product image(s)
        |
        v
Agent writes Nano Banana prompt
(AI person + product interaction)
        |
        v
Image generation (Nano Banana)
with reference_images (product photo)
        |
        v
Nano Banana generates still image
(person holding/using product)
        |
        v
User approves still image
        |
        v
Still -> start_frame for video gen
(Veo 3.1 / Seedance 2.0 / Kling 3.0)
        |
        v
Final product showcase video
```

## Step-by-step

### 1. Collect product info

Ask the user for:
- **Product image(s)** — photos of the item from different angles
- **Product context** — what it is, key features, target audience (check `MASTER_CONTEXT.md` or the user's product notes)
- **Video intent** — UGC selfie-style? Polished ad? Unboxing?
- **Person description** — what should the AI person look like? (Or reuse an existing influencer prompt from `MASTER_CONTEXT.md`)
- **Nano Banana engine** — default **Nano Banana 2** (`nano-banana-2`), or **Nano Banana Pro** (`nano-banana`) if they prefer (see [nano-banana.md](nano-banana.md))

### 2. Compose the Nano Banana image prompt

Follow the template below. The prompt should describe:

1. **The person** — age, gender, appearance, wardrobe, expression, pose
2. **The product interaction** — how they hold it, where it sits in frame, what angle, how prominent
3. **Match the video intent** — if the final video is UGC selfie-style, the still should already look like a selfie. If it's a polished product ad, frame accordingly
4. **Include the product image** as `reference_images` so Nano Banana can composite it

### 3. Generate the still image

1. Auto-upscale the product image if needed (see SKILL.md "Image handling").
2. Generate an image (PROVIDERS.md) with:
   - the session folder id, if you use a provider project (PROVIDERS.md)
   - `model` — **`nano-banana-2`** unless the user chose Nano Banana Pro (`nano-banana`)
   - `prompt` — the Nano Banana product showcase prompt
   - `aspect_ratio` — match the video intent (`9:16` for reels, `16:9` for landscape, `1:1` for square)
   - `reference_images` — the product photo
3. Wait until the job finishes (PROVIDERS.md step 3).
4. **Post-generation QA:** Inspect the still per [nano-banana.md](nano-banana.md) (hands, product edges, merged geometry). **Regenerate** with a refined prompt if needed — up to **2** retries after the first attempt. **Only then** treat the still as ready to show.
5. Keep **all** relevant assets in the session output folder (and the provider project, if used).
6. Show the **QA-passed** (or best-effort after max retries) image to the user.

### 4. Get user approval

- Show the generated still to the user — **after** internal QA and auto-retries in step 3–4.
- **Wait for explicit approval** before proceeding to video.
- If the user wants a different creative direction (not just defect fixes), iterate on the prompt and regenerate per SKILL.md credit rules.

### 5. Generate video from approved still

1. Upload the approved image (PROVIDERS.md step 1).
2. Pass it as `start_frame` in the video model of choice:
   - **Veo 3.1:** Veo 3.1 with `start_frame`
   - **Seedance 2.0:** the still as `start_frame` (use this where you would have used Sora 2, which is not on Higgsfield)
3. Include dialogue/script in the video prompt (see SKILL.md "Script and dialogue").
4. Poll until `generated`, assign to session project, return watch/download URLs.

## Prompt template

```text
{{PERSON_DESCRIPTION}}. They are {{INTERACTION}} a {{PRODUCT_DESCRIPTION}}.
Setting: {{SETTING}}. Camera: {{CAMERA}}. Lighting: {{LIGHTING}}.
The product is {{PRODUCT_PLACEMENT}} — clearly visible, in-focus, natural grip.
Style: {{STYLE}}. Avoid: studio lighting, floating product, unnatural hand pose.
```

## Example

```text
A 25-year-old woman with shoulder-length brown hair in a casual white t-shirt,
smiling warmly at camera. She is holding a small amber glass skincare bottle in
her right hand at chin height, label facing camera. Setting: bright modern
bathroom, morning light through frosted window. Camera: front-facing selfie
angle, slightly above eye level. The product is centered in the lower third of
frame — clearly visible, natural grip with fingertips around the bottle.
Style: authentic, unfiltered, soft natural tones. Avoid: studio lighting,
floating product, perfect skin retouching.
```

## Script prompting for video stage

Once the starting frame is approved and video generation begins, the video model prompt should:

- Reference the starting frame ("continues from the still image")
- Add **motion and dialogue** — what the person says about the product
- Follow the relevant model's prompt library ([veo-3-1.md](veo-3-1.md), [sora-2.md](sora-2.md), [kling-3.md](kling-3.md))
- Pull product context from `MASTER_CONTEXT.md` or the user's product notes

### Video prompt template

```text
{{PERSON}} holds {{PRODUCT}} and speaks directly to camera. {{ACTION_BEATS}}.
Product details: {{KEY_FEATURES}}. Tone: {{TONE}}. Setting: {{SETTING}}.
Camera: {{CAMERA}}. Dialogue: "{{SCRIPT}}". {{STYLE_AND_IMPERFECTIONS}}.
```

## Product context

Keep each product's marketing context in `MASTER_CONTEXT.md` (or `references/products/<name>.md`) so prompts can reuse it:

```
Product: Product Name
What it is: ...
Who it's for: ...
Main features: feature 1, feature 2, feature 3
Pain point it solves: ...
How customers see it: ...
Photo: references/products/<name>.jpg
```

The product photo is passed as `reference_images` in the Nano Banana image generation.

## Tips

- **Product fidelity:** If the generated still distorts the product (wrong label, color shift), try a cleaner product photo with white/neutral background.
- **Hand pose:** "natural grip with fingertips" in the prompt helps avoid the common AI issue of unnatural hand poses around objects.
- **Consistency:** Save the approved person prompt in `MASTER_CONTEXT.md` for reuse across multiple product shoots with the same AI influencer.
