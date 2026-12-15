---
name: motion-render
description: Capture previews, export stills or videos, package deliveries, and prepare final Mome Flow or After Effects outputs with verification evidence.
---

# Motion Render

Use this for preview capture, still export, video render, and delivery packaging.

## Before Rendering

Load `motion-qa` unless the user explicitly asks for a quick rough render.

Confirm:

- target composition
- output format, dimensions, fps, duration
- alpha or background requirement
- audio requirement
- naming convention and destination

## Preview Strategy

Prefer fast evidence before expensive renders:

1. capture representative frames
2. make a contact sheet if comparing moments
3. render a low-resolution preview if timing matters
4. render final only after the preview passes

## Output Naming

Use descriptive names:

```text
<project>_<shot>_<purpose>_<date>_preview.mp4
<project>_<shot>_<frame>_qa.png
<project>_<deliverable>_final.mov
```

Do not overwrite a useful user file unless explicitly asked.

## Delivery Report

Include:

- output path
- comp name
- format specs
- what was verified
- what remains rough, if anything

## Render Issues

If render fails:

1. inspect the AE error or bridge result
2. check missing assets
3. check unsupported effects/plugins
4. render a still at the failing frame
5. fix the smallest cause and retry
