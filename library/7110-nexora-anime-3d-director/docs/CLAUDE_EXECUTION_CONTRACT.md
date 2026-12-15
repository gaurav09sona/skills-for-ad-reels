# Claude execution contract

Claude should author creative decisions and shot-level choreography. NEXORA owns deterministic production tasks.

| Task | Owner |
|---|---|
| Story, character, scenes, dialogue intent, shot design | Claude |
| Motion plan: blocking, camera keys, phases, facial cues | Claude |
| Speech synthesis / imported voiceover, score and SFX stems | NEXORA Audio Director |
| Timing schedule and approximate visemes | NEXORA Python tools |
| Per-frame rig/scene animation | Three.js runtime |
| Frame capture | Playwright Chromium |
| Mixing, encoding, stream verification, QA | FFmpeg, ffprobe and Python QA |
| ZIP packaging | Only when explicitly requested |

Do not author duplicate audio/render scripts. Do not silently downgrade dialogue projects to instrumental-only. Do not claim high-quality final 3D if only the procedural rig was rendered. If runtime tools are not available, state the exact blocker and stop rather than claiming execution.
