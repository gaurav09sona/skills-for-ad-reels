# Nano Banana — prompts

**Vendor guide:** [Google Cloud — Ultimate prompting guide for Nano Banana](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana)

## Where it's used

Image generation through the provider in [PROVIDERS.md](../../../../PROVIDERS.md). Use it for:
- Influencer recreation stills (see [influencer-recreation.md](influencer-recreation.md))
- Product showcase starting frames (see [product-showcase.md](product-showcase.md))
- Standalone images (product heroes, lifestyle shots, etc.)

For **video**, animate an approved still with a video model (Seedance, Kling, Veo) using it as `start_frame`.

## Model selection

| User-facing name | Higgsfield id | When to use |
|------------------|-------------------|-------------|
| **Nano Banana 2** (default) | `nano_banana_2` | Use unless the user asks for Pro. |
| **Nano Banana Pro** (optional) | `nano_banana_pro` | Hero stills, identity lock, material realism, text. Costs more. |

**Agent behavior:** Default to Nano Banana 2. Before the first image call in a session, ask once: *"Use default Nano Banana 2, or Nano Banana Pro?"* If they do not care, use Nano Banana 2.

**Cost:** quote with the provider before generating (PROVIDERS.md step 5).

## Request (neutral names)

- `model` — Nano Banana 2 by default; Nano Banana Pro on request. Other image engines are listed in PROVIDERS.md.
- `prompt` — follow the template and checklist below
- `aspect_ratio` — `1:1`, `4:5`, `2:3`, `3:2`, `9:16`, `16:9` and more on Higgsfield
- `reference_images` (optional) — uploaded images, up to 14
- `resolution` (optional) — `1k` default, `2k`/`4k` for finals

**Generation time:** ~35 seconds typical for Nano Banana images (varies).

## Checklist

- [ ] Follow the vendor guide for framing **subject**, **style**, and **constraints**.
- [ ] State whether the output should be **photoreal**, **illustration**, **product hero**, etc.
- [ ] Call out **text on image** only if the pipeline supports legible text for your use case.
- [ ] When the job finishes, run **post-generation QA** (see below) before treating the image as final.

### Post-generation QA (mandatory)

After downloading or viewing the result, check for:

- Extra or missing **hands** or **fingers**; wrong finger count; fused or blurred digits
- Wrong number of **limbs**; duplicated or missing arms/legs; impossible **joints** or poses
- **Face:** duplicate or merged features, asymmetry beyond natural range, distorted eyes or teeth
- **Objects:** merged geometry, floating items, melted product edges (product shots)
- **Artifacts:** obvious seams, texture soup, stray body parts at frame edges

If anything looks off, follow **Regeneration loop** — do not pass a defective still to the user as the only option without at least one retry (unless the user explicitly waives QA).

### Regeneration loop

1. **Inspect** the image from its result URL (or local download).
2. If **defective:** compose a **new prompt** that names the fix (e.g. "exactly two hands visible, five fingers each," "single coherent face," "product label sharp and readable"). Keep the rest of the creative intent; add corrective constraints rather than resending the exact same request.
3. Generate again with the same `model`, `aspect_ratio` and reference inputs as before unless you are intentionally changing them.
4. **Cap:** at most **2** regeneration attempts after the first image (**3** total generations per deliverable). After that, describe remaining issues, list result URLs, and ask the user how to proceed.
5. **Credits:** each generation bills separately — note cumulative cost when reporting. QA retries use the [QA-fix exception](../../SKILL.md) (no second pre-confirmation, but still billed).

Full agent steps: [SKILL.md — Generated image QA](../../SKILL.md#generated-image-qa-mandatory).

## Template

```text
{{SUBJECT}}. Style: {{STYLE}}. Composition: {{COMPOSITION}}. Lighting: {{LIGHT}}. Background: {{BG}}. Avoid: {{AVOID}}.
```

## Example

```text
Minimal product hero: matte black earbuds on concrete, soft studio three-point lighting, subtle reflection, no people, no extra props.
```

## Request example (Higgsfield)

```
generate_image
  params:
    model: nano_banana_2
    prompt: "Minimal product hero: matte black earbuds on concrete, soft studio three-point lighting, subtle reflection, no people, no extra props."
    aspect_ratio: "1:1"
```
