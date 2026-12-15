---
name: claude-animation-base
description: Build hand-painted 2D character animations in p5.js and p5.brush using JohnHeibel's ClaudeAnimationBase starter kit (`tools/claude-animation-base`). Use whenever Claude creates cartoon/character-driven videos, designs a custom mascot or new character series, animates acted emotions/turns/dances, or uses contact-sheet/strip/crop visual self-review in headless Chrome + FFmpeg.
---

# Claude Animation Base (p5.js + p5.brush Hand-Painted 2D Kit)

> **Claude-Exclusive Skill** · Local repo: `tools/claude-animation-base/` (upstream: `JohnHeibel/ClaudeAnimationBase`)

Use this skill when building **hand-painted 2D character animations**, custom mascot explainers, cartoon storytelling, or starting a **new character-based series** with Claude Opus 5.5.

## 1. Mandatory Pre-Read Before Drawing Any Frame
Before writing a single line of scene code, ALWAYS read:
1. `tools/claude-animation-base/ANIMATION_GUIDE.md` — Complete rules, animation principles, timing-for-the-viewer ("reads"), storyboard format, and full API reference.
2. View the model sheets directly with multimodal vision:
   - `tools/claude-animation-base/docs/emotions.jpg` (all 31 acted emotions)
   - `tools/claude-animation-base/docs/views.jpg` (5 key views, motion helpers, hats)

## 2. Core Craft Rules (From `ANIMATION_GUIDE.md`)
- **Medium:** Paint everything with `p5.brush` via `paint()` and `inkLine()` (flat `wash` + ink outline for characters, soft watercolor `fill` for backgrounds, `glow()` for additive light). Never mix raw p5 `rect()`/`ellipse()` or 3D projections.
- **Controlled Boil (`boilSeed`):** Linework boils at 12 fps (`BOIL`). Always call `boilSeed(uniqueKey)` before each independent background layer, prop, or effect so moving elements never corrupt the RNG stream of static elements.
- **No Text Clutter:** Show through acting, silhouettes, and painted emotes (`!`, `?`, `bulb`, `sweat`, `spark`). Override only when the user explicitly requests synced captions/subtitles (e.g., 9:16 social short-form format).
- **Viewer-Paced Timing ("Reads"):** Write `STORYBOARD.md` first with explicit per-shot `reads` (`start-end`). One focal read at a time. Fast anticipated actions, slow held meanings.
- **Alive & Acted:** Never snap faces between frames — use `emotions(t, keys)` for anticipation, squint, take, and overshoot. Use `turn()` for drawn key-view turns (`front -> q -> side -> qback -> back`).
- **Transitions Everywhere:** Every seam (intro, between shots, outro) uses a deliberate transition (`brushWipe`, `iris`, `irisShape`, whip-pan smear, match cut, or cut-on-action).

## 3. Adapting for Custom Characters, New Series, or 9:16 Social Video
- **Custom Characters:** Clawd (`src/clawd.js`) is only a starting point. When creating a new character or channel mascot (e.g., a custom mascot for your brand or a new series character), build a dedicated character module in the project folder following the exact same conventions (`views`, `emotions`, `feel`, `boilSeed`, `draw`/`armL`/`armR` hooks) so every shot stays 100% on-model.
- **Workspace Isolation:** Never pollute `tools/claude-animation-base/src/scenes/demo.js` with episode work if building a studio episode — either copy the lightweight kit into `projects/<slug>/` (or your active local channel folder) or reference `tools/claude-animation-base` cleanly while outputting to the episode's `out/` folder.
- **9:16 Vertical Export (`1080×1920`):** The base canvas defaults to `1920×1080`. For TikTok/Reels/Shorts (`9:16`), adapt `W = 1080, H = 1920` in the episode's `core.js` / `render.mjs`, keep all subjects centered symmetrically (`X = 540`), and sync beat/speech timing to `audio/vo_master.mp3` + `audio/words.json`.

## 4. Mandatory 3-Zoom Visual Review Loop (Claude Native Vision)
Never judge animation by reading code. Always render and inspect images directly with vision:

```bash
# 1. Whole-piece contact sheet (first, middle, last frame of every shot)
node tools/claude-animation-base/render.mjs --sheet=0.1,0.8,1.6,2.4,3.1,3.9 --cols=6 --w=320 --out=out/check/sheet.jpg

# 2. Frame-by-frame strip of critical actions (takes, jumps, turns, transitions)
node tools/claude-animation-base/render.mjs --strip=2.1:2.6 --cols=6 --w=320 --out=out/check/strip.jpg

# 3. Full-resolution crop on faces, hands, prop contacts, and glows
node tools/claude-animation-base/render.mjs --sheet=2.3,2.4 --crop=760,420,500,400 --w=500 --out=out/check/face.jpg

# 4. Final MP4 encode (parallel resumable frames + ffmpeg)
node tools/claude-animation-base/render.mjs --frames --workers=4
node tools/claude-animation-base/render.mjs --encode --out=out/video.mp4
```

Verify on every pass: clear reads, unhurried timing, anticipation + follow-through, stable `boilSeed` on static layers, solid prop/ground contacts, seamless transitions, and zero muddy pigment glows.
