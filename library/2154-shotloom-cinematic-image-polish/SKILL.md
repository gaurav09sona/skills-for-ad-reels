---
name: shotloom-cinematic-image-polish
description: Polish an approved static asset brief into a physically believable, visually controlled final image-generation prompt.
---

# ShotLoom Cinematic Image Polish / 镜织电影感图片优化

Use this skill only for static image assets: characters, spaces, props, colour cards, and video first/last frames. It is not a storyboard skill and must not be used for video-generation prompts.

## Inputs

- One approved asset brief and its stable asset ID.
- The approved visual contract.
- Target aspect ratio and intended crop/use.
- The actual approved reference images, if any.

## Method

1. Preserve the asset’s required identity, spatial placement, prop state, and approved screen direction.
2. Make the visible image specific: frame, composition, subject state, material, architecture, prop placement, practical light, palette, texture, and lens/render intent.
3. Use restrained cinematic detail. Add only detail that makes the image checkable or useful for the shot.
4. Keep the positive prompt target-result-only. Put exclusions, policy constraints, and failure risks in a separate list.
5. Reconcile reference count, actual attached references, and target aspect ratio before release.

## Required output

For each asset provide:

1. Asset ID, format, target use, and reference-call note.
2. One final positive image prompt in plain language.
3. Separate constraints / avoid list.
4. Five or fewer acceptance checks: identity, orientation, object count, prop/damage state, palette/light, and crop usability.

## Quality gate

Reject a prompt that contains backstory, metaphor, inferred emotion, unseen information, or progressive motion. Reject a prompt that mentions references not attached to the task, or asks an image model to render critical legible title text.

## Handoff

Generate only in a creator-authorized image tool. Save the chosen image with its asset ID and record its source, version, attached references, and approval state before using it in a video task.
