# Production workflow and artifacts
Use a working project outside the installed skill folder. Keep assets and outputs project-local. Skill is an instruction kit, not a fully implemented universal renderer.

| Gate | Inputs | Deliverable | Exit condition |
|---|---|---|---|
| Brief | user request | brief.md | format, backend, audience, hook, constraints |
| Story | brief | beats + storyboard | understandable without voice |
| Lookdev | style guide | hero/wide previews, bible | actual visual inspection passes |
| Layout | storyboard, assets | project.json + camera blocking | spatial continuity and validated IDs |
| Animation | rig, layout | pose pass + animatic | action and contacts clear |
| Polish | approved animatic | lit shot previews, VFX, cue sheet | no visual blockers |
| Render | approved frames | image sequences + audio mix | count and decode match |
| Delivery | sources + final | MP4, source, QA, credits | claims match evidence |

Suggested project tree: `project.json`, `brief.md`, `bible/`, `assets/{characters,environments,props,textures,audio}/`, `src/`, `shots/`, `renders/frames/`, `renders/previews/`, `deliverables/`, `qa/`. Use stable shot IDs and per-shot folders. Make outputs resumable; do not re-render every shot for one correction. Store tool versions, seed, inputs, frame range, renderer and output settings in QA.

Backend decisions: Blender-first for hero-quality original models and lighting, Three.js-first for procedural environments and interactive preview, hybrid when asset export and runtime add value. Do not duplicate every subsystem across backends. Define one authoritative timeline (0-based global frames, half-open intervals); convert explicitly for Blender's 1-based render range. If implementing a general scene runner, validate before consuming manifests and fail on unsupported actions rather than ignoring them. Start with vertical slice: 5–12 s, one hero, one prop interaction, 2–3 shots, one light preset, at least one reaction. Add complex effects after lookdev passes.
