# Kling 3.0, prompts for Higgsfield MCP

**Vendor guide:** [Kling, video model user guide](https://kling.ai/quickstart/klingai-video-3-model-user-guide)

## Higgsfield MCP note

The published OpenAPI does **not** expose a dedicated `POST .../kling/...` route. Generated assets may show `type: "kling_30"` in (no polling needed; MCP returns synchronously). In practice, teams often reach Kling-style output via Higgsfield **b-roll** or **scene** flows (``generate_video` with `model: kling3_0` or `seedance_2_0``, ``generate_video``) depending on workspace configuration. Confirm via `models_explore` if your generations are not using Kling as expected.

## Checklist (from Kling guide habits)

- [ ] Subject, environment, and **motion path** described clearly.
- [ ] Separate **style** vs **content** when the guide recommends it.
- [ ] If using reference or start frames (base64 fields on b-roll/scene DTOs), say how motion should treat them.

## Template

```text
{{SUBJECT}}. {{ACTION_MOTION}}. Environment: {{ENV}}. Camera: {{CAM}}. Mood: {{MOOD}}. Avoid: {{NEGATIVE}}.
```

## Example

```text
Coffee pours in slow motion into a ceramic mug on a wooden counter, steam rising. Soft window light, shallow depth of field, calm ASMR pacing. No text overlays.
```

## Typical MCP call

`CreateBRollDto` or `CreateSceneDto`, see [reference.md](../../reference.md) for required fields.
