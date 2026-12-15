---
name: video-editor-studio
description: Autonomous video editing, viral talking-head effects, motion graphics, 2D/3D animation, beat-synced audio, and programmatic film production using claude-video-effects (56 face-tracked behind-head FX), motlab (WebCodecs canvas video + assets + styles), reanimate, motion-design-skill, anidoodle, cinetic, motionmaxxing, Remotion, Blender, Manim, Three.js, three.quarks, react-postprocessing, Tweakpane, EffectCraft, Openverse, librosa, WhisperX, yt-dlp, and FFmpeg. ALWAYS asks the user to choose a video style first via an interactive style picker before creating or editing any video.
---

# Video Editor & Motion Graphics Studio

End-to-end autonomous video, talking-head effects, animation, and motion-graphics production studio — from an interactive style picker and auto-connected local engines to face-tracked overlays, code-driven 2D/3D rendering, beat-synced audio, word-level captions, and platform-ready MP4 export.

## Step 0 — MANDATORY Interactive Video Style Picker (ALWAYS FIRST)

Before writing a scene, editing plan, or render command for **any** video creation/editing request, **ALWAYS** ask the user to pick their Video Style using `ask_question` (unless they already confirmed exact style + effects in the same turn):

1. **(Recommended) Viral Talking-Head Effects (`claude-video-effects` + `ffmpeg-skill`)** — 56 face-tracked behind-the-head effects (`glitter-spotlight`, `orbit`, `liquid-glass-graph` bento, `glass-widgets`, `cover-star` editorial, `backdrop-word`, `apple-toggles`, `messages`, `confetti-slam`, `speed-ramp`) + word-timed speech sync (`words.py`) + `-14 LUFS` loudness master.
2. **Code-Driven Motion Ad / Promo (`motlab` + `motlab-styles` + `motlab-assets`)** — Headless Chrome WebCodecs canvas scenes (`ad-morph`, `kinetic-reel`, `pixel-art`, or custom reference-driven look) + frame-by-frame viewer.
3. **Cinematic SaaS Launch / Explainer (`cinetic` + `remotion-skills` + `animation-motion-skills`)** — React/Remotion multi-scene kinetic typography, product showcases, animated captions & spring physics.
4. **Hand-Drawn / Doodle / Illustration Loop (`anidoodle` + `motlab-assets`)** — Deterministic code-drawn cel/doodle/editorial illustration loops & reusable mascot rigs.
5. **3D Product / VFX / Math Visualizer (`blender-skills` + `Three.js` + `Manim`)** — Blender 5.3 PBR/Cycles renders, WebGL particle VFX (`three.quarks`), or technical/math animations (`Manim`).
6. **Hybrid Super-Master Pipeline** — Auto-combine `motlab`/`Remotion` intro & B-roll + `claude-video-effects` talking-head effects + `ffmpeg-skill` silence removal, captions & platform export.

If Talking-Head Effects or Hybrid is chosen, also let the user pick a quick **Effects Aesthetic Preset** (Viral Glass & UI / Editorial Magazine & Cinema / High-Energy Kinetic Hook / Reels & Portfolio Showcase / Auto-Curate from Speech via `words.py`) and auto-connect via `bash ~/.agents/skills/claude-video-effects/scripts/ensure-setup.sh`.

## Installed Companion Skills (Load via `lookup_skill`)

- **`evid-skill` (`/evidskill`)** — Master one-call orchestrator that auto-connects engines and chains skills across domains.
- **`claude-video-effects`** — 56 face-tracked behind-the-head video effects + 4 named looks + `words.py` word-level timing (`Vibha-Ramprakash/claude-video-effects`).
- **`motlab` / `motlab-assets` / `motlab-styles`** — Video-as-code canvas engine with WebCodecs headless Chrome rendering, review viewer, code asset kits, and ready-made motion styles (`staryone/motlab`).
- **`animation-motion-skills`** — `reanimate` (frame-by-frame breakdown), `LottieFiles/motion-design-skill` (timing/easing/choreography), `anidoodle` (code illustration & loops), `cinetic` (cinematic product teasers), `motionmaxxing` (anti-slop visual QA).
- **`remotion-skills`** — All 14 official `remotion-dev/skills` modules (compositions, captions, SaaS demos, maps, multimedia, SSR/Lambda render).
- **`blender-skills`** — All 28 official `EL4CTEO/blender-skills` Blender 5.3 workflows (modeling, PBR, Geometry Nodes, rigging, lighting, animation, Cycles/EEVEE render, glTF export).
- **`ffmpeg-skill`** — 41+ local Python FFmpeg tools (`kajisho5/ffmpeg-skill`) for lossless cut, join, silence removal, reframe, captions/karaoke, overlays, loudness (`-14 LUFS`), HDR→SDR, and delivery verification.

## 5-Stage Production Pipeline & 18-Tool Stack

1. **Pick Style, Deconstruct Reference & Set Motion Rules**
   - Run the Mandatory Style Picker (Step 0).
   - Frame-by-frame motion delta analysis: **`reanimate`** (`animation-motion-skills`).
   - Timing, easing curves & choreography: **`motion-design-skill`** (`animation-motion-skills`) or **`motlab-styles`**.
   - Visual/layout/keyframe anti-slop QA: **`motionmaxxing`** (`animation-motion-skills`).
2. **Talking-Head Viral Effects & Canvas Video-as-Code**
   - Face-tracked behind-head overlays & creator effects: **`claude-video-effects`** (`ensure-setup.sh` → `words.py` → `fx.py --still` QA → `fx.py --plan`).
   - Fast WebCodecs headless Chrome canvas ads, promos & interactive review: **`motlab`** + **`motlab-assets`**.
   - Deterministic code-driven illustrations, doodles & loops: **`anidoodle`**.
   - Cinematic SaaS launch films & product teasers: **`cinetic`** or **`remotion-skills`** (`remotion-saas`).
   - Browser single-file motion graphics & HTML→MP4: **`bang-motion`** / **`HyperFrames`**.
   - Math formulas, geometry & technical diagrams: **`ManimCommunity/manim`**.
   - Rust-native high-speed motion graphics & compositing: **`EffectCraft`**.
3. **3D, VFX Particles & Live Parameter Tuning**
   - Full 3D modeling, lighting, rigging & rendering: **`blender-skills`**.
   - WebGL / React Three Fiber 3D particle VFX (sparks, smoke, fire): **`Alchemist0823/three.quarks`**.
   - R3F cinematic post-processing (bloom, depth-of-field, chromatic aberration): **`pmndrs/react-postprocessing`**.
   - Real-time interactive slider UI for tuning shaders/easing/VFX live: **`cocopon/tweakpane`**.
4. **Audio, Beat Sync & Word-Level Captions**
   - Open-licensed SFX & music discovery with license checks: **`WordPress/openverse`**.
   - Music beat & onset detection for beat-synced scene cuts: **`librosa`** (`librosa.beat.beat_track`) or `motlab`'s `beats.py`.
   - Speech-to-text with exact word-level timestamp alignment: **`words.py`** (`faster-whisper`), **`WhisperX`**, or `openai/whisper`.
   - Source media ingest: **`yt-dlp`**.
5. **Final Muxing, Loudness & Platform Export**
   - Execute via **`ffmpeg-skill`** (`probe.py` → edit/overlay/loudness `-14 LUFS` / `-1.5 dBTP` → `check.py --platform` → `look.py` keyframe visual QA).

## Quality Gates (Anti-Slop Video)

- Never use flat linear easing — use calibrated spring / cubic-bezier physics (`cubic-bezier(0.16, 1, 0.3, 1)`).
- Never cover the speaker's face — check every `claude-video-effects` overlay with `--still` frames before full render.
- Sync visual beats every 2–4 seconds (or to `librosa` / `words.py` timestamps).
- Always inspect keyframe stills (`fx.py --still`, `look.py`, or `ffmpeg -vf "fps=1/5,scale=640:-1"`) for framing, typography clipping, and TikTok/Reels HUD safe zones before final delivery.
