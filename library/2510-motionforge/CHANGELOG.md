# Changelog

## 2.1.0 — 2026-09-18

### Added

- **Snappy loop style** (`references/snappy-loop.md`): the bouncy, dense, fast
  motion language — `lockIn` (slam + click), `tap`, short camera pushes, colour
  fields as act breaks, no flashes — plus the seamless-loop recipe (reset block
  at t=0, the close exits, the camera returns to the start framing).
- **Reference sample** `samples/promo-loop/`: a 9:16, 15.6 s looping promo built
  with the skill end to end — `ASSET-PROMPT.md` (the GPT image prompts) →
  `assets/gen/` (the generated PNGs) → `project.config.json` → `index.html` →
  `output/promo.mp4` and `output/promo.gif`.
- `ASSET-PROMPT.md` is now a required deliverable of the asset step: sizes per
  role, file name = block title, save path stated once, transparency fallback.

### Changed

- Styles table gains the "Snappy loop" direction.

## 2.0.0 — 2026-09-17

First release of MotionForge, a config-first English rewrite of the bang-motion
skill.

### Added

- **Config-first model.** Every project is a `project.config.json` (meta, style
  brief, scene rundown, asset manifest). The renderer reads `window.CONFIG`; the
  config is inlined into the deliverable to keep the `file://` law.
  See `references/config-schema.md`.
- **GPT image asset pipeline.** Confirm an asset count, emit ready-to-paste GPT
  image prompts, require transparent backgrounds, bind PNGs to config slots by a
  stable `id`. See `references/asset-generation.md`.
- **Intake gate.** A single upfront question (type, ratio, duration, audio,
  asset plan) when the config is incomplete. See `references/intake.md`.
- **Ratio-aware starter.** `starter-opener.html` sets the stage from
  `meta.ratio` (16:9, 9:16, 1:1) and applies palette and display font from the
  brief.

### Carried over from bang-motion (translated to English)

- The anti-PPT laws and the six mechanical structural bans.
- The deterministic engine: pinned stage, `#world` camera rig, state-driven
  Three.js, directional motion blur, absolute-second timeline.
- Technique recipes: text doors, shot size, transitions, backgrounds, UI, video
  footage.
- Style directions, opener concept menu, and explainer modes.
- Tooling: no-cache dev server, key-second screenshots, frame-by-frame MP4
  export.

### Credit

Based on bang-motion by Bang Tutorial (MIT).
