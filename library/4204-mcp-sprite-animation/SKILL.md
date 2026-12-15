---
name: mcp-sprite-animation
description: Create character animations through MCP and extract transparent game sprites from generated or supplied video. Use for walk cycles, idle loops, action keyframes, sprite sheets, and video-to-sprite workflows in Codex or Claude Code.
---

# MCP Sprite Animation

Turn a character reference into a sprite pack: transparent PNG frames, an atlas, timing JSON, and a visible loop preview. For an existing video, start at frame inspection.

## Execution boundary

- Use connected MCP tools for remote generation, uploads, background removal, and job status. Local Python/FFmpeg for inspection and export is part of this workflow. Do not replace MCP calls with browser/computer automation.
- Discover tools and read their actual schemas. A saved server entry or OAuth login does not prove the current session can call its tools. Verify with a read-only call before promising remote work. If unavailable, report the missing capability and use the client's supported reconnect/reload flow; do not silently switch providers or extract credentials from another application's storage.
- Keep account credentials in the MCP host. Never put tokens, signed URLs, private creation identifiers, or account metadata in public examples.
- Respect the user's selected provider and generation budget. Read current costs and model constraints before paid work. Retain queued job identifiers and poll those jobs; an uncertain response is not permission to submit duplicates.

For Magnific, read [the MCP workflow](references/magnific.md). For other MCP providers, map these stages to their live schemas; do not invent equivalent tool names.

## 1. Prepare the reference

Infer reasonable defaults: one full-body character, stable side view, visible feet and accessories, generous margins, and a fixed canvas. Preserve the requested style and personality. For pixel art, request readable silhouettes, crisp pixel clusters, and a limited palette.

Use an approved reference when supplied. Otherwise use the user's selected tool or an available image generator. Do not substitute code-drawn placeholders. If the brief says “image first,” deliver and inspect the image before animating; wait only when approval was explicitly requested.

Verify the actual PNG alpha. Black or checkerboard pixels are not transparency. Magnific's image generator returns opaque images, so chain its dedicated background remover when transparency is requested. Keep the original and transparent result.

## 2. Generate and inspect movement

Use [motion prompt guidance](references/motion.md) for loops versus one-shot actions. Send actual reference assets, not null fields or creation-page URLs. Matching start/end references can help loops, but do not promise exact poses, alpha, or seamless motion from a prompt alone.

Generate a short source clip containing the action. Duration is a sampling window, not the sprite animation's final length. Do not retime merely to hit an approximate requested duration. Record the prompt, model, reference roles, job identifier, and cost privately. Poll to completion and obtain the original-resolution file through the provider's download flow.

Inspect motion and numbered frames: limb order, foot contacts, silhouette, body/face changes, camera drift, cropping, and the wrap from last to first. Report remaining source defects. A contact sheet or alpha check alone does not establish a successful action.

## 3. Select a cycle or action

Run the helper from this skill's folder; use its absolute path when working elsewhere:

```sh
python scripts/sprite_pipeline.py inspect --video source.mp4 --out work/inspection
```

Open the contact sheets and source playback. Choose chronological key poses deliberately. For walking, include **both** alternating steps, with contact, passing, and lifted-foot phases. Do not mistake one step for a full cycle. Prefer a coherent interior cycle if the clip endpoints are awkward. Exclude duplicate endpoints. Roughly 8–16 poses is a starting point, not a requirement.

The helper does not find a cycle automatically. Supply zero-based decoded frame indices and an exclusive end frame. Timing comes from measured presentation timestamps, including variable-frame-rate video:

```sh
python scripts/sprite_pipeline.py prepare \
  --inspection work/inspection/inspection.json \
  --frames 26,28,30,32,35,37,39,41,44,46,48,50 \
  --end-frame 52 --columns 4 --out work/selection
```

These numbers belong to the monkey example. Select new indices for new footage. Keep one common canvas and origin; independent trimming or centering causes wobble.

## 4. Remove the background and package

Retain existing real alpha. Otherwise upload `source-sheet.png` and use the MCP background remover. Inspect **every occupied cell**, including limb gaps and thin tails/weapons. Multi-character sheets can confuse segmentation: if a subject is lost, remove backgrounds from individual selected frames and reassemble them in the same order. Require identical sheet dimensions before slicing.

```sh
python scripts/sprite_pipeline.py package \
  --manifest work/selection/selection.json \
  --alpha-sheet work/selection/transparent-sheet.png \
  --name walk-right --cell 128 --out outputs/walk-right
```

Use `--origin x,y` after choosing a shared gameplay anchor. Without it, the helper records bottom-center as **unverified**, not measured foot contact. Use `--no-loop` for a one-shot action. Scaling is uniform nearest-neighbor with transparent padding, never stretching. Native frames remain available for cleanup or different game sizes.

Read [export and validation details](references/export.md) when interpreting output. Reject empty/opaque frames and changed geometry. Inspect alpha on light and dark backgrounds, compare the atlas with selected poses, and play the exported preview through several wraps. Distinguish structural validation, visual review, and game-engine testing.

## Delivery

Provide the ZIP and loop preview, frame count, cell size, order, and suggested cadence. Include timing JSON. State visible remaining source artifacts and whether gameplay integration was tested. Never equate extraction with hand-cleaned pixel art, or claim generation used MCP if it was created elsewhere.
