---
name: pixelfx
description: Procedural code-driven pixel art VFX and acted sprite-sheet animations (244 built-in effects across fire, ice, lightning, sci-fi, melee, impacts, explosions, magic, and UI). Zero runtime dependencies; renders contact sheets, sprite sheets, GIF/MP4, or Canvas/WebGL frames via Node.js.
---

# Pixel Effects (`pixelfx`)

Workspace library location: `skills/pixelfx/` (full authoring manual at `skills/pixelfx/skills/pixelfx/SKILL.md` and `skills/pixelfx/docs/AUTHORING.md`).

## Quick Commands (run from workspace root or `skills/pixelfx/`)

- Search effects:
  `node skills/pixelfx/tools/list.mjs <keywords>`
- Render contact sheet (always render & inspect visually):
  `node skills/pixelfx/tools/render.mjs fire/torch`
- Export sprite sheet (PNG + Aseprite-compatible JSON):
  `node skills/pixelfx/tools/render.mjs ice/frost-nova --sheet`
- Render acted animation with strike windup & hit-stop freeze:
  `node skills/pixelfx/tools/act.mjs melee/sword-slash --sheet`
- Custom palette override:
  `node skills/pixelfx/tools/render.mjs fire/torch --opts "{\"palette\":[\"#102\",\"#215\",\"#43a\",\"#8cf\",\"#fff\"]}"`

## Output Hygiene

Renders default to `skills/pixelfx/records/` (gitignored). Move finalized overlays/sprite sheets into `videos/<slug>/assets/` when compositing in Remotion.
