---
name: resolve-pilot
description: Compile SVGM House-Law-validated DaVinci Resolve Fusion .setting/.drfx templates, .cube LUTs, and .fcpxml/.otio timelines via resolve-pilot CLI/MCP while keeping live GUI control serialized in the IDE cockpit.
---

# Resolve Pilot

Use `resolve-pilot` (CLI or MCP) to build DaVinci Resolve templates, LUTs, and timeline blueprints cleanly in Free or Studio mode.

## Modes
1. **Offline Compilers (Free + Studio, always available):** `templates build`, `timeline compile`, `lut build`.
2. **Free In-App Bridge:** Run `Workspace > Scripts > Utility > resolve_pilot_bridge` inside DaVinci Resolve (`127.0.0.1:47921`).
3. **Studio API:** Automatically upgrades when DaVinci Resolve Studio is licensed.

## Core Commands
```bash
resolve-pilot --json doctor
resolve-pilot --json templates build --spec <VIDEO_WORKSPACE>/templates/from-0-to-golfer --tokens <VIDEO_WORKSPACE>/templates/svgm-video-tokens.json --out <VIDEO_WORKSPACE>/dist/from-0-to-golfer.drfx --install
resolve-pilot --json timeline compile --blueprint <episode-blueprint.json> --out <out_dir>
resolve-pilot --json lut build --spec <lut.json> --out <out.cube> --install
```

## Guardrails
- Always dry-run live imports (`--dry-run`).
- Never run `render start`, destructive Resolve edits, or concurrent GUI writes from background bots; live GUI work runs only in the single IDE Resolve Cockpit.
- Never approve or trigger paid tool runs without explicit human yes in chat.
