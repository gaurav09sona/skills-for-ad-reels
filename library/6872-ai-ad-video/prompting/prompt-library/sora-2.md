# Sora 2 — prompts

**Availability:** Sora 2 is **not on Higgsfield**. The craft below still applies: run these prompts on Veo 3.1 (short photoreal speech) or Seedance 2.5 (up to 30 s). See [PROVIDERS.md](../../../../PROVIDERS.md).  
**Vendor guide (read for craft):** [OpenAI — Sora 2 prompting guide](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide)

## Checklist (after reading the vendor guide)

- [ ] Clear subject and setting; camera behavior described (not just “cinematic”).
- [ ] Motion: what moves, what stays stable across the clip.
- [ ] Lighting and style named explicitly if important.
- [ ] If using `reference_images`, describe how motion should relate to the reference.

## Template

```text
{{HOOK_OPEN}}. {{SUBJECT}} in {{SETTING}}. Camera: {{CAMERA_MOVE}}. Lighting: {{LIGHTING}}. Style: {{STYLE}}. Audio mood: {{AUDIO_MOOD}}. End on {{ENDING_IMAGE}}.
```

## Example

```text
A skincare founder holds the bottle to camera in a bright bathroom, morning light through blinds. Slow push-in, shallow depth of field. Warm, trustworthy, no medical claims. Soft upbeat ambient. End on product and smile.
```

## Request (neutral names)

`model` (Sora 2 where available, else Veo 3.1 / Seedance 2.5), `prompt`, `aspect_ratio`, `duration`. Field names per [PROVIDERS.md](../../../../PROVIDERS.md).
