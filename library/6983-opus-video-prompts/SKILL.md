---
name: opus-video-prompts
description: Library of 18 proven full prompts and 54 public case studies for making videos with code (HTML Canvas, p5.js, Three.js, Remotion, Manim, Blender scripts → headless frame capture → FFmpeg MP4), e.g. startup launch film, motion showreel, line-art history, explainer, recipe explainer, zoom-from-room-to-quarks, TTS science explainer. Use when the user wants to make a video/animation in code and needs a starting prompt, a technique route, or ideas; or asks "what kinds of videos can Claude make".
---

# Opus video prompts

Reference material in this skill's base directory:
- `README.md` — overview (Chinese), quick-start, prompt cheat-sheet, writing tips, 9 technique routes.
- `prompts/NN-*.md` — 18 complete prompts, each with its original source link.
- `cases.json` — 54 public cases with links, tech route and notes.

How to use:
1. Match the user's request to the closest prompt(s) in `prompts/` (list the folder; filenames describe them) and/or cases in `cases.json`.
2. Use the prompt as the brief: adapt subject, length, style and language to the user's ask, then execute it (write the code, render frames headlessly, assemble with ffmpeg, check stills, refine).
3. General pattern: storyboard first → render per frame with a headless browser (Playwright/Puppeteer) or the chosen engine → ffmpeg to MP4; music via Web Audio/Python synthesis, narration via TTS. Code-made video is best for motion graphics, hand-drawn/line-art/ink styles, explainers, product launches and lyric videos — not photoreal footage.
4. Credit the original prompt author's link when you reuse a prompt substantially.

Other installed skills may fit better for specific styles: `video-shotcraft` (Remotion product promos), `lemo-opuscar` (styled short films), `claude-animation-base` (hand-drawn character), `remotion:*`.
