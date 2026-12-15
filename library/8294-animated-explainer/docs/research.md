# Comparable skills and what was adopted

Research date: November 2026. The goal was to find existing agent skills for explainer animation,
extract the practices that genuinely improve output, and merge them into one vendor-neutral,
approval-gated pipeline.

## Sources reviewed

| Project | What it is | License |
| --- | --- | --- |
| [iart-ai/explainer-video-skills](https://github.com/iart-ai/explainer-video-skills) | Five skills: explainer, wrapped, diagram, whiteboard, isometric. Script → storyboard → scene build → narration sync → edit. | MIT |
| [CK42BB/vox-explainer-skill](https://github.com/CK42BB/vox-explainer-skill) | One-topic-to-film pipeline using hosted image/video/TTS APIs and ffmpeg assembly. | MIT |
| [BusyBee3333/animated-explainer-skills](https://github.com/BusyBee3333/animated-explainer-skills) | Kurzgesagt-style self-contained HTML films with GSAP, a retention method, an overlap auditor, and per-scene ElevenLabs VO. | MIT |
| [JagZ999/explainer-video](https://github.com/JagZ999/explainer-video) | Product explainer with a motion platter, smooth capture, VO-sync, audio stems, and a large scene engine. | MIT |
| [Neelshah1810/Claude-Video-Skills](https://github.com/Neelshah1810/Claude-Video-Skills) | Eleven video skills with creative dials, HTML + MP4 output, verification scripts, and a director's review. | MIT |
| [Matteoikarieth96/whiteboard-video-skill](https://github.com/Matteoikarieth96/whiteboard-video-skill) | Hand-drawn SVG explainers rendered with headless Chrome and ffmpeg. | MIT |
| [anthropics/skills — explainer video maker](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/managed-agents-quickstarts/explainer-video-maker.md) | Official multi-agent example: shared style sheet, one agent per scene, independent reviewer. | Anthropic repo |
| [BuildSmarterAI/claude-skills — manim-video](https://github.com/BuildSmarterAI/claude-skills/blob/main/manim-video/SKILL.md) | Manim-based technical explainers with smoke-test rendering and scene discipline. | See repo |
| [Advibly explainer-videos](https://advibly.com/skills/explainer-videos) | Commercial skill with a ten-style catalog and credit-cost previews. | Commercial |

Several other repos repeat the same patterns (whiteboard, isometric, data-story, social-ad). The
table above covers the distinct approaches.

## What was merged

| Practice | Source | Implementation here |
| --- | --- | --- |
| Voiceover-first timing | vox-explainer, explainer-video | `timeline_lock: vo-first`, gate 4, `script/timings.json`, scene conforming in `audio.md` |
| Style anchor frame | vox-explainer | `style_anchor` in config; anchor-first generation in `art-direction.md` |
| Character reference sheet as edit reference | vox-explainer, iart-ai | consistency protocol in `art-direction.md` and `assets-rigging.md` |
| Retention pass: hook loop, late beats, dead zones | animated-explainer-skills | `pacing-retention.md`, audit gate 7, shot-plan `beat_after_60` |
| Pairwise overlap audit at 0.5 s | animated-explainer-skills | `scripts/overlap_audit.js`, `window.auditBoxes(t)` contract |
| Beat coverage tool | animated-explainer-skills | `scripts/audit_timeline.mjs` |
| Per-scene VO clips with fit reporting | animated-explainer-skills, iart-ai | per-scene clip rules and fill targets in `audio.md` |
| Named motion library | explainer-video (motion platter) | `motion-library.md`, 40+ named moves across 8 families |
| Creative dials | Claude-Video-Skills | `creative_dials` in config, intake table, re-run matrix |
| Deterministic seek and resumable capture | explainer-video, whiteboard-video | seek contract, skip-existing frames, `frames.json`, workers |
| Native-resolution logical-time render | explainer-video | capture rules in `motion-engine.md` and `render-qc.md` |
| Seekable player | animated-explainer-skills, whiteboard-video | starter player with chapters, scrub, keyboard |
| Resumable state, prompt log, cost ledger | vox-explainer | `production-ops.md`, `state.json`, `prompts.log`, `costs.md` |
| One reviewer, one flagged scene | anthropics explainer example | parallel scene builds in `production-ops.md` |
| Smoke test before full render | manim-video | gate 9 and `render-qc.md` |
| Population as characters | animated-explainer-skills | art direction and `motion-library.md` |
| Tight asset craft pass | animated-explainer-skills | `art-direction.md` craft pass |
| Captions as sidecar or burn-in | Claude-Video-Skills | `captions` parameter and ffmpeg recipe |
| Style catalog | Advibly, Claude-Video-Skills | ten presets in `parameters.md` |

## What was deliberately not adopted

- **Vendor-locked generation.** Several pipelines require one paid API for images, video, and music.
  This skill treats models as interchangeable adapters and records what was used.
- **Live-action or product footage as the core.** The reference technique is illustration. Product
  mode allows supplied footage, but never presents generated footage as real.
- **Fixed tiny stage.** An 800×500 stage is fine for an embed; this pipeline renders 1920×1080 at
  60 fps and keeps a scalable HTML master.
- **Framework-specific choreography.** GSAP, Manim, and Remotion recipes are useful idioms, but the
  contract here is plain canvas/JS so any agent can run it with Chromium and ffmpeg.
- **Unbounded agent swarms.** Parallel scene builds are allowed only after the style anchor and cast
  are locked, and a single reviewer flags at most one scene per round.

## Licensing and attribution

All repositories listed above are MIT-licensed unless noted. This skill reimplements ideas and
workflows in original prose and code; no source files, prompts, or artwork were copied. Where a
specific technique has an identifiable origin, the relevant reference file names it. If you reuse
code from any of these projects in the future, keep their copyright notice and license text.

The skill itself is MIT-licensed. It is not affiliated with, endorsed by, or sponsored by any of the
projects above, nor by any animation studio.
