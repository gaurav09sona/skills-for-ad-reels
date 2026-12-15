# V2 installation and migration (Windows / Codex)

1. Close Codex. Back up the old installed `cinematic-blocky-animation` folder outside the skills search directories. Do not leave duplicate copies of the same skill under `.agents/skills`.
2. Extract the ZIP to `$HOME\.agents\skills` (global) or `<repo>\.agents\skills` (project). Confirm `cinematic-blocky-animation/SKILL.md` is directly inside the new folder.
3. Reopen Codex inside the existing fishing animation project. Do not initialize a replacement demo project. Invoke `$cinematic-blocky-animation` and ask for the V2 visual rescue on the existing source and actual render frames.
4. Provide the rejected contact sheet and three reference MP4 files to Codex where accessible. They are not bundled. The skill includes frame-specific observations from them.
5. Require before/after uncompressed PNGs at the same camera/frame, hero turnaround and a native resolution close-up, plus wide and medium scene render. Approve the look only after inspection, then render the complete animation.

## Smoke tests and limitations
- Python syntax and JavaScript syntax checked; 17 unit tests passed (10 manifest validator, 7 evidence gate). Empty lookdev-review template correctly blocks.
- No Blender executable / Three.js browser runtime used in V2 authoring. The revised render settings and geometry are not visually validated. Starter samples remain illustrative, not a finished animation engine; they do not implement the fishing story. Real project may use different settings and renderer.
- Lookdev gate validates the completeness of a recorded review and paths, not image contents, aesthetics, or truth of human/agent scoring. Do not use synthetic test fixtures as actual review evidence.
- Blender starter A/B: `blender --background --python scripts/blender_demo.py -- --output ./look-neutral --scale 100 --view neutral` and repeat with unique empty directories and `--view standard` / `--view agx`.
- Three.js starter A/B: after copying and installing approved dependencies, run Vite and use `window.animationStudio.setLook('neutral', 1)` or `setLook('aces', 1)` on the same frame. This preview remains 540×960; revise capture dimensions for final inspection.
