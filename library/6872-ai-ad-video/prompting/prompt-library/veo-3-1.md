# Veo 3.1 — prompts

**Provider id:** Higgsfield `veo3_1` (4, 6 or 8 s; `start_frame` only; 16:9 or 9:16). See [PROVIDERS.md](../../../../PROVIDERS.md).  
**Vendor guide:** [Google Cloud — Ultimate prompting guide for Veo 3.1](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1)

## Checklist

- [ ] Describe scene, action, and **how the shot evolves** over time (first frame → later beats).
- [ ] Specify **style** (film stock, animation, documentary, etc.) if it matters.
- [ ] If using **reference images** or **start/end frames**, check the model's inputs in [PROVIDERS.md](../../../../PROVIDERS.md) (on Higgsfield Veo 3.1 takes a start frame only).
- [ ] **ALWAYS** end the prompt with `"No subtitles, no captions, no text overlays."` — Veo 3.1 sometimes burns subtitles into the video if not explicitly excluded.

## Template

```text
{{OPENING_BEAT}}. {{ACTION_OVER_TIME}}. Setting: {{SETTING}}. Camera: {{CAMERA}}. Style: {{STYLE}}. Lighting: {{LIGHT}}. Optional dialogue: {{DIALOGUE}}.
```

## Example

```text
Wide shot of a city rooftop at golden hour; runner ties shoes, then jogs toward camera as the camera tracks sideways. Documentary handheld feel, warm natural light, subtle film grain. No logos on clothing.
```

## Request (neutral names)

`model` Veo 3.1, `prompt`, `duration` (4/6/8), `aspect_ratio`, optional `start_frame`. Field names per [PROVIDERS.md](../../../../PROVIDERS.md).
