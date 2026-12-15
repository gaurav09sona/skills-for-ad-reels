# Changelog

## 1.0.0 — 2026-11-07

First public release.

- Parameterized production pipeline in `film.config.json` with a per-parameter re-run matrix.
- Approval gates for script, narration, spend, and render.
- Voiceover-first timing: recorded narration becomes the master clock.
- Reference-analysis procedure with palette extraction and contact sheets.
- Style anchor and character-sheet consistency protocol.
- Layered asset rules, chroma cutout tool, rig specification, sprite QC.
- Deterministic `seek(t)` contract with `READY`, `END`, `EV`, `auditBoxes`, and a seekable player.
- Working starter film with a character rig, layered world, camera, and player chrome.
- Resumable Playwright renderer with skip-existing frames and parallel workers.
- Named motion library covering 40+ moves across 8 families.
- Pacing, retention, dead-zone, and 0.5 s collision audits with bundled tools.
- Voice alignment, music ducking, SFX cue sheet, and loudness targets.
- Smoke-test, contact-sheet, and delivery QC procedure.
- Production operations: state, prompt log, cost ledger, resumability, parallel scene builds.
- Documentation of comparable open-source skills and what was adopted.

## Unreleased

- Optional social-aspect presets (9:16, 1:1).
- Additional engine adapter notes for HyperFrames and Remotion.
