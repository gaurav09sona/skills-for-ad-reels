# Veo 3.1, prompts for Higgsfield MCP

**MCP call:** ``generate_video` with `model: veo3_1`` ([reference.md](../../reference.md)).  
**Vendor guide:** [Google Cloud, Ultimate prompting guide for Veo 3.1](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)

## Checklist

- [ ] Describe scene, action, and **how the shot evolves** over time (first frame → later beats).
- [ ] Specify **style** (film stock, animation, documentary, etc.) if it matters.
- [ ] If using **reference images** or **start/end frames**, see [reference.md](../../reference.md) for media-role rules and the media_upload flow.
- [ ] **ALWAYS** end the prompt with `"No subtitles, no captions, no text overlays."`, Veo 3.1 sometimes burns subtitles into the video if not explicitly excluded.

## Template

```text
{{OPENING_BEAT}}. {{ACTION_OVER_TIME}}. Setting: {{SETTING}}. Camera: {{CAMERA}}. Style: {{STYLE}}. Lighting: {{LIGHT}}. Optional dialogue: {{DIALOGUE}}.
```

## Example

```text
Wide shot of a city rooftop at golden hour; runner ties shoes, then jogs toward camera as the camera tracks sideways. Documentary handheld feel, warm natural light, subtle film grain. No logos on clothing.
```

## MCP params (Higgsfield)

Required: `model: veo3_1`, `prompt`. Optional: `aspect_ratio`, `quality`, `medias` (start_image / end_image). See [reference.md](../../reference.md).
