# Sora 2 (not available in Higgsfield)

Higgsfield's MCP does **not** expose Sora 2. If a user asks for Sora 2, route them to the closest fit:

| Sora 2 use case | Use this Higgsfield model | Why |
|-----------------|---------------------------|-----|
| **Text-to-video with spoken dialogue, up to 20s** | `seedance_2_0` (4-15s) | Reference-driven, supports audio via `medias` role `audio`, dialogue embedded in prompt. Cap is 15s; for longer, split + ffmpeg-stitch. |
| **Ultra-realistic cinematic, top-tier quality** | `veo3_1` (4 / 6 / 8s) | Best cinematic quality available in Higgsfield. Supports `start_image`. |
| **Fast text-to-video, batch exploration** | `veo3_1_lite` or `grok_video` | Cheaper, faster. Grok Video is the cheapest tested model in the Higgsfield catalog and supports 1-15s. |
| **Multi-shot cinematic with motion transfer** | `kling3_0` (3-15s) | Audio sync on / off via `sound` param. |

## When the user explicitly asks for Sora 2

1. Tell them Sora 2 is not exposed via the Higgsfield MCP today.
2. Offer the closest substitute (Seedance 2.0 for dialogue, Veo 3.1 for cinematic).
3. Proceed only after they pick.

## Sora-2-flavored prompt craft (still useful as a vendor philosophy)

The [OpenAI Sora 2 prompting guide](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide) emphasizes:

- Describe the **camera behavior** (not just "cinematic").
- Specify **what moves** and **what stays stable** across the clip.
- Name **lighting** and **style** explicitly if they matter.
- If using a starting frame, describe how motion should evolve from it.

These principles transfer to Seedance 2.0 and Veo 3.1. Use them when composing prompts for whichever Higgsfield model you ultimately pick.
