# Nano Banana, prompts for Higgsfield MCP

**Vendor guide:** [Google Cloud, Ultimate prompting guide for Nano Banana](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana)

## MCP call

**Image generation:** `generate_image` with one of:

- `params.model: "nano_banana_2"` (default, fast, high quality, 4K)
- `params.model: "nano_banana_pro"` (Pro: ultimate quality, text rendering, diagrams, 4K)
- `params.model: "nano_banana"` (budget, realistic)

This is the dedicated Nano Banana path for still-image generation. Use it for:

- Influencer recreation stills (see [influencer-recreation.md](influencer-recreation.md))
- Product showcase starting frames (see [product-showcase.md](product-showcase.md))
- Standalone Nano Banana images (product heroes, lifestyle shots, etc.)

The MCP returns the job synchronously with `id`, `status`, `result_url`, `cost`. No polling needed.

For **video** generation, use `generate_video` with `model: kling3_0` or `seedance_2_0` instead.

## Model selection

The Higgsfield MCP exposes three Nano Banana IDs. The user-facing mapping in this repo:

| User-facing name | MCP `model` value | When to use |
|------------------|-------------------|-------------|
| **Nano Banana 2** (default) | `nano_banana_2` | Default. Fast and high-quality for almost everything. |
| **Nano Banana Pro** | `nano_banana_pro` | When the user wants top quality, perfect text rendering, diagrams, or 4K. |
| **Nano Banana** (legacy) | `nano_banana` | Budget option; mainly when the user explicitly asks for the cheaper realistic engine. |

**Agent behavior:** Default to `nano_banana_2`. Before the first Nano Banana call in a workflow, ask: *"Use default Nano Banana 2, or Nano Banana Pro?"* If they have no preference, use `nano_banana_2`.

**Credits:** Use `generate_image` with `params.get_cost: true` to preflight the live cost. Each Nano Banana tier prices differently; do not hardcode.

## MCP params (relevant fields)

```text
generate_image {
  params: {
    model: "nano_banana_2" | "nano_banana_pro" | "nano_banana",
    prompt: "...",
    aspect_ratio: "1:1" | "16:9" | "9:16" | "3:2" | "2:3" | "4:3" | "3:4" | "4:5" | "5:4" | "21:9",
    resolution: "1k" | "2k" | "4k",     # nano_banana_2 / nano_banana_pro only
    medias: [                            # optional, references for image-to-image
      { value: "<media_id|job_id|cdn_url>", role: "image" }
    ],
    count: 1,                            # 1..4 variations in a single call
    get_cost: false                      # set true to preflight cost
  }
}
```

Reference image cap (image-to-image): **max 14** for `nano_banana_2` / `nano_banana_pro`. For multi-reference brand-consistent generation, GPT Image 2 caps at **5**; use Nano Banana when you need more.

## Checklist

- [ ] Follow the vendor guide for framing **subject**, **style**, and **constraints**.
- [ ] State whether the output should be **photoreal**, **illustration**, **product hero**, etc.
- [ ] Call out **text on image** only when using `nano_banana_pro` or `gpt_image_2` (both render text well).
- [ ] After the call returns, run **post-generation QA** (see below) before treating the image as final.

### Post-generation QA (mandatory)

After downloading or viewing the result, check for:

- Extra or missing **hands** or **fingers**; wrong finger count; fused or blurred digits
- Wrong number of **limbs**; duplicated or missing arms/legs; impossible **joints** or poses
- **Face:** duplicate or merged features, asymmetry beyond natural range, distorted eyes or teeth
- **Objects:** merged geometry, floating items, melted product edges (product shots)
- **Artifacts:** obvious seams, texture soup, stray body parts at frame edges

If anything looks off, follow **Regeneration loop**. Do not pass a defective still to the user as the only option without at least one retry (unless the user explicitly waives QA).

### Regeneration loop

1. **Inspect** the image from `result_url` (or local download).
2. If **defective:** compose a **new prompt** that names the fix (e.g. "exactly two hands visible, five fingers each," "single coherent face," "product label sharp and readable"). Keep the creative intent; add corrective constraints rather than resending the exact same payload.
3. Call `generate_image` again with the same `model`, `aspect_ratio`, and reference media unless you are intentionally changing them.
4. **Cap:** at most **2** regeneration attempts after the first image (**3** total generations per deliverable). After that, describe remaining issues, list result URLs, and ask the user how to proceed.
5. **Credits:** each generation bills separately. Note cumulative `cost` when reporting. QA retries use the [QA-fix exception](../../SKILL.md), no second pre-confirmation, but still billed.

Full agent steps: [SKILL.md, Generated image QA](../../SKILL.md#generated-image-qa-mandatory).

## Template

```text
{{SUBJECT}}. Style: {{STYLE}}. Composition: {{COMPOSITION}}. Lighting: {{LIGHT}}. Background: {{BG}}. Avoid: {{AVOID}}.
```

## Example

```text
Minimal product hero: matte black earbuds on concrete, soft studio three-point lighting, subtle reflection, no people, no extra props.
```

## Example MCP call

```text
generate_image {
  params: {
    model: "nano_banana_2",
    prompt: "Minimal product hero: matte black earbuds on concrete, soft studio three-point lighting, subtle reflection, no people, no extra props.",
    aspect_ratio: "1:1",
    resolution: "2k"
  }
}
```
