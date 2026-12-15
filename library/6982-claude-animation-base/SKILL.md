---
name: claude-animation-base
description: Hand-drawn 2D character animation videos in p5.js + p5.brush (watercolour fills, boiling linework, brush-wipe transitions) starring the Clawd character, rendered headlessly to MP4. Use when the user wants a short animated story/music-video clip with a cartoon character, emotions, dances or a hand-painted look made in code.
---

# Claude Animation Base

A starter kit lives in this skill's base directory (`ANIMATION_GUIDE.md`, `src/`, `render.mjs`, `studio.html`, `docs/` model sheets).

1. Copy the kit into a new project folder in the user's working directory (exclude nothing but `node_modules`), then `npm install` there. Needs Node, Google Chrome and ffmpeg.
2. Read `ANIMATION_GUIDE.md` fully before writing any code — it holds the rules (handmade, alive, one piece, no text, transitions always, something happens every scene), the workflow and the full API for `src/clawd.js`, `src/core.js`, `src/timeline.js`.
3. Storyboard first, then build shot by shot in `src/scenes/` (see `src/scenes/demo.js`); set length/tempo in `src/config.js`.
4. Check your work with contact sheets / stills from `render.mjs`, look at them, refine.
5. Final: `node render.mjs --clip --out=out/video.mp4`. On machines without a dedicated GPU, avoid watercolour fills (slow) or warn the user about render time.
