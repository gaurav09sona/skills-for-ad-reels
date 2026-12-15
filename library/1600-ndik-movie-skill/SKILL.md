---
name: ndik-movie-skill
description: Use when the user asks to create Ricks Clips style 3D stickman videos, hybrid 2D cutout characters in 3D Blender EEVEE scenes, horror or sci-fi animated YouTube Shorts with Google TTS voiceover, or invokes /ndik-movie-skill
---

# ndik-movie-skill: Hybrid 2D Cutout Stickman + 3D Blender EEVEE Shorts

## Overview

Creates vertical (9:16, 540×960, 24 fps) animated YouTube Shorts in the **Ricks Clips** visual style: flat 2D cartoon stickman cutouts (thick black marker outlines, spiky hair, pill torso, custom uniform badges, and swapping facial expressions) placed as alpha-clipped 3D planes inside glossy **Blender 5.x EEVEE** 3D environments with Google TTS narration, procedural sound effects, emissive bloom, and word-by-word pop subtitles.

## When to Use

- User asks for a **Ricks Clips** style explainer or story short (sci-fi, horror, rules, "what if").
- User wants a **3D stickman video** where characters have crisp 2D cartoon faces/outlines inside a glossy 3D room.
- User requests **Google TTS** voiceover paired with Blender 3D animation and centered Shorts captions.

When NOT to use:
- Pure 2D flat motion graphics without 3D rooms (use `minimalistic-graphics` or `dan-koe`).
- Realistic human 3D character rigging.

## Core Pattern (Why 3D Spheres Fail vs. Hybrid 2D Cutouts)

| Approach | Result |
|---|---|
| **Bad (Pure 3D Primitives + Workbench):** Building stickman heads/eyes/mouths out of 3D spheres and cubes in `BLENDER_WORKBENCH`. | Looks like stiff programmer art; grey 3D shading ruins the white cartoon face; no floor reflections or glow. |
| **Good (`ndik-movie-skill` Hybrid Pipeline):** Drawing high-res 2D RGBA character cutouts in `Pillow` (16px black marker outline, Bezier noodle limbs, expressive eyes/teeth) and mounting them on alpha-clipped emissive planes inside `BLENDER_EEVEE`. | Authentic Ricks Clips aesthetic: crisp 2D cartoon characters standing on reflective 3D checkerboard floors with dynamic lighting and bloom. |

## Quick Reference: 4-Stage Pipeline

| Stage | Script / Tool | Key Parameters & Rules |
|---|---|---|
| **1. Voiceover & Timing** | [tts_and_sfx.py](scripts/tts_and_sfx.py) | Fetch sentence segments from `translate.google.com/translate_tts`, apply `atempo=1.18` + `silenceremove`, measure exact duration with `ffprobe`, and place on a master timeline with `adelay`. |
| **2. 2D Cutout Sprites** | [make_sprites.py](scripts/make_sprites.py) | Generate `900×1300` RGBA `.png` poses (`pose_0.png`, `pose_1.png`, ...). Use 16px black outlines `(15,15,20)`, quadratic Bezier limbs, pill torso `[cx-145, 490, cx+145, 900]`, and clear chest badge (`NEW GUY`, `GUARD`, etc.). |
| **3. 3D EEVEE Render** | [build_scene.py](scripts/build_scene.py) | Run `blender -b --factory-startup -P build_scene.py`. Use `BLENDER_EEVEE`, `taa_render_samples = 6..12`, `use_raytracing = True`, beveled glossy floor tiles (`roughness=0.07`), and `scene.timeline_markers` for instant camera cuts. |
| **4. Bloom, SFX & Subtitles** | [postprocess.py](scripts/postprocess.py) | Apply screen-space Gaussian bloom to bright pixels (`p > 185`), draw centered 1–3 word pop subtitles with 4px black stroke at `Y = 665..700`, mix procedural `.wav` SFX, and encode H.264 `.mp4`. |

## Implementation Rules & Gotchas

1. **Always pass `--factory-startup` to Blender:** Prevents heavy third-party add-ons (like MakeHuman/MPFB) from adding 10+ seconds of startup overhead.
2. **Verify 4 Test Frames Before Full Render:** Always support a `--test-frames` flag in the Blender script to render 4 key frames across shots and inspect them with `read_file` before committing to a 240+ frame EEVEE render.
3. **Instant Camera Cuts in Blender 5.x:** Blender 5.0+ uses layered actions where legacy `action.fcurves` iteration can silently skip interpolation changes. Always create separate camera objects (`cam1`, `cam2`, `cam3`) and bind them to `scene.timeline_markers` at the cut frames (`marker.camera = cam_obj`).
4. **Pose Swapping Without Z-Fighting:** Create one 3D plane per character pose at the exact same location and swap visibility per frame by keyframing `scale = (0.68, 0.98, 1.0)` for the active pose and `(0.0001, 0.0001, 0.0001)` for inactive poses.
5. **Clipped Geometry on 2D Textures:** When drawing continents on an Earth disc or vertical teeth inside a curved mouth grin, always mask or interpolate endpoints along the upper/lower Bezier curves so lines never spill outside the shape.

## Reusable Reference Scripts

- **[scripts/make_sprites.py](scripts/make_sprites.py)** — Complete 2D cutout sprite generator supporting both **Sci-Fi (`--theme space`)** and **Horror (`--theme horror`)** characters, props, and backdrops.
- **[scripts/build_scene.py](scripts/build_scene.py)** — Blender 5.x EEVEE 3D scene builder & animation renderer (supports `--test-frames` for 10-second visual verification).
- **[scripts/tts_and_sfx.py](scripts/tts_and_sfx.py)** — Google Translate TTS segment downloader, silence trimmer, timeline assembler, and procedural `.wav` sound effect synthesizer.
- **[scripts/postprocess.py](scripts/postprocess.py)** — Screen-space emissive bloom filter, animated pop-subtitle renderer, and `ffmpeg` H.264/AAC final muxer.
