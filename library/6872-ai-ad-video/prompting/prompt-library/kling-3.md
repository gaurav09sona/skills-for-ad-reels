# Kling 3.0 — prompts

**Vendor guide:** [Kling — video model user guide](https://kling.ai/quickstart/klingai-video-3-model-user-guide)

## Provider note

Higgsfield ids: `kling3_0` (3–15 s, start/end frame) and `kling4_0` (3–30 s, adds reference images and videos). See [PROVIDERS.md](../../../../PROVIDERS.md). Kling is the go-to for silent b-roll and product motion.

## Checklist (from Kling guide habits)

- [ ] Subject, environment, and **motion path** described clearly.
- [ ] Separate **style** vs **content** when the guide recommends it.
- [ ] If using reference or start frames (`start_frame` / `end_frame` / `reference_images`), say how motion should treat them.

## Template

```text
{{SUBJECT}}. {{ACTION_MOTION}}. Environment: {{ENV}}. Camera: {{CAM}}. Mood: {{MOOD}}. Avoid: {{NEGATIVE}}.
```

## Example

```text
Coffee pours in slow motion into a ceramic mug on a wooden counter, steam rising. Soft window light, shallow depth of field, calm ASMR pacing. No text overlays.
```

## Typical request (neutral names)

`model` Kling 3.0, `prompt`, `duration` (3–15), `aspect_ratio`, optional `start_frame` / `end_frame`. Field names per [PROVIDERS.md](../../../../PROVIDERS.md).
