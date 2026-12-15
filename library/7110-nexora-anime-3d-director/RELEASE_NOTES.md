# NEXORA v1.9.0 — Latest stable release

This release consolidates the NEXORA Anime 3D Director Claude Skill package.

## Included

- Root-level `SKILL.md` ready for Claude Skill ZIP upload.
- Zero-Asset, Hybrid Asset, and Full Asset production modes.
- Dialogue and audio production guidance, emotional voice direction, subtitle/transcript handling, and viseme/lip-sync workflows.
- Character, action, combat, camera, motion-plan, and quality-control workflows.
- Optional integration adapters and documentation for Whisper, Rhubarb Lip Sync, MediaPipe pose extraction, VRM/VRMA, DaVinci Resolve FCPXML, and external media providers.
- Examples, runtime setup scripts, validation scripts, capability matrix, and release audit documentation.

## Validation status

The package audit records 94 Skill ZIP entries with integrity checks passed. Offline regression checks cover six scenes, 24 combat beats, three guide dialogue lines, and 41 viseme events. Python/JavaScript/shell syntax and JSON/FCPXML parsing checks were also performed as recorded in the release verification report.

Full end-to-end execution of Three.js/VRM rendering and integrations requiring Whisper, Rhubarb, MediaPipe, external providers, neural TTS, or the DaVinci Resolve GUI was not confirmed in the package build environment. Such components remain conditional on their required runtime, models, applications, credentials, and permissions.

## Download

Use the release asset `NEXORA-Claude-Skill-latest.zip`. It is the direct Claude Skill upload package; its archive root contains `SKILL.md`.
