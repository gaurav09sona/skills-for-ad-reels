---
name: claude-video-director
description: Master Claude Opus 5.5 Video Director & Studio Auditor skill. Controls Claude's startup onboarding (reading project state, auditing the 12/13 workflow agents for gaps, searching useful skills via find-skills, pitching fresh episode/series/character ideas), routing across Lemo-Opuscar templates + Awesome Opus 5.5 prompts + ClaudeAnimationBase + Remotion/HyperFrames/Three.js, and running Claude-native multimodal QC without Gemini API.
---

# Claude Opus 5.5 Video Director & Studio Playbook

> **Claude-Exclusive Master Skill** · Strictly for **Claude Code / Claude Opus 5.5**. (Antigravity uses its own `GEMINI.md` + `.agents/skills/` stack.)

## 1. Mandatory Startup Ritual (New Session / Episode Kickoff)
Whenever a session begins (or when the user asks you to inspect the workspace before starting), execute these steps BEFORE writing any production code:

1. **Read Studio & Completed Episodes Context:**
   - `CLAUDE.md`, `AGENTS.md`, `workflow/WORKFLOW.md`, and `config/themes/optical-lab-fusion.json`
   - Scan `projects/` and any local channel workspace folders (gitignored) for local brand guidelines (`BRAND_*.md`) and completed episodes (`ep01`..`epN`) so you understand the established visual standard and never repeat already-covered topics!
2. **Audit the 12/13 Workflow Agents (`workflow/WORKFLOW.md` & `workflow/agents/01..13-*.md`):**
   - Inspect for real structural gaps, contradictions, outdated rules (e.g., old off-center safe zones vs centered symmetric 9:16, 60fps vs 30fps mismatches, missing ElevenLabs manual-MP3 forced-alignment step, unused mandatory stages like `08-image-generation` on code-only videos, or Antigravity-only Gemini QC assumptions).
   - Present a crisp, actionable audit summary (what works well, what has gaps/contradictions, and specific improvements you can apply if approved).
3. **Discover Helpful Extra Skills (`find-skills`):**
   - When requested or when the audit spots capability gaps, invoke `.claude/skills/find-skills/SKILL.md` (`npx skills find ...`) and recommend only verified, high-quality skills (wait for user approval before installing).
4. **Pitch Fresh Ideas/Concepts & Ask the User What Direction to Take Next:**
   Proactively propose **3–5 fresh episode ideas or new concepts** (each paired with a recommended Lemo-Opuscar template + Claude engine), then ask the user to choose:
   - **A. Fix/upgrade the 12/13 agent workflow first** (and optionally install curated skills found via `find-skills`)
   - **B. Launch the next episode** on the active channel from the pitched new ideas (or user's own topic)
   - **C. Create a Brand-New Series / Format** (new niche/concept + custom template from 99 Lemo-Opuscar styles)
   - **D. Design a New Character / Mascot** (using `claude-animation-base` p5.js + p5.brush with 31 emotions & model sheet)
   - **E. Other direction** specified by the user.

## 2. Claude-Exclusive Skill & Engine Routing Matrix

| Jenis Video / Kebutuhan | Claude Skill Wajib (`.claude/skills/`) | Engine & Render Pipeline |
|---|---|---|
| **3D Hardware Teardown / Tech / Optics / Documentary** | `lemo-opuscar-templates` + `opus55-video-prompts` + `storytelling-craft` + `cinematography-transitions` + `img2threejs` + `remotion-best-practices` + `hyperframes-ffmpeg-pipeline` | **Remotion + Three.js (`@remotion/three`)** + `lib/motion-engine/` + `scripts/local_render.mjs` (NVENC `h264_nvenc`, 30 FPS default, 9:16 `1080×1920`) |
| **Animasi Karakter 2D Hand-Painted / Maskot / Series Kartun Baru** | `claude-animation-base` + `lemo-opuscar-templates` + `storytelling-craft` | **`tools/claude-animation-base/` (`p5.js` + `p5.brush`)** + `render.mjs` (`--sheet`, `--strip`, `--crop`, `--frames`, `--encode`) |
| **Motion Graphics Viral / Explainer HTML+SVG+GSAP / GLSL Shader** | `opus55-video-prompts` + `lemo-opuscar-templates` + `cinematography-transitions` + `hyperframes-ffmpeg-pipeline` | Single-HTML deterministic `seek(t)` or **HyperFrames** / **Remotion** + Playwright/FFmpeg NVENC |

## 3. Non-Negotiable Production Rules (Studio Laws)
1. **Zero-Dash Copywriting:** Never use `—`, `–`, or ` - ` in narration scripts, hooks, subtitles, or social captions.
2. **Audio-First Heartbeat (ElevenLabs Manual Web or API):**
   - Respect **Human Gate 1** after writing `05_script.md` and `audio/elevenlabs_ready_script.md` when the user records/generates `audio/vo_master.mp3` manually in ElevenLabs Web (do NOT run `edge-tts` unless user asks for a draft).
   - Once `audio/vo_master.mp3` is ready, measure exact duration via `ffprobe`, generate word-level `audio/words.json`, `audio/subtitles.srt`, and `audio/envelope.json` (`npm run audio:envelope`), and lock `keys.json` to the real audio clock before animating!
3. **80%+ Visual-First & Symmetric Centered 9:16:**
   - Center everything symmetrically on `X = 540 px` (`X: 60..1020 px`, width `960 px`). Never shift layouts off-center for TikTok/Shorts rails unless explicitly requested.
   - Ban bulky header boxes, bullet cards, and text walls. Let 3D/2D animation dominate >80% of the frame; use only crisp 1–3 word micro-callouts + clean centered word-highlighted captions.
4. **High-Fidelity Hardware & Anti-Slop Motion:**
   - Never use plain primitive cylinders/boxes for complex objects. Build authentic multi-part silhouettes (`LatheGeometry`, engraved `CanvasTexture`, mechanical details).
   - 100% deterministic frame-driven code (`useCurrentFrame()` or `seek(t)`). Zero CSS transitions, zero `Date.now()`, zero unseeded `Math.random()`, zero R3F `useFrame()`.
   - Frame 0 must be a strong visual thumbnail (never fade from black!).
5. **Skip Unnecessary Stages Cleanly:**
   - On 100% code-rendered episodes (Three.js / SVG / Canvas / p5.brush), mark `image_generation: "skipped"` unless using real photos in `references/` or a Lemo-Opuscar `✦` image-gen style.

## 4. Claude-Native Visual QC Protocol (Replaces Gemini `watch_loop.py`)
Claude Code does NOT need `watch_loop.py` / Gemini API for visual QC. Run this 4-step self-review loop (capped at 3 rounds):
1. **Automated Technical & Motion Audit:**
   ```bash
   npm run qc:video -- <episode>/out/<video>.mp4
   npm run qc:motion -- <episode>/out/<video>.mp4
   ```
   Verify: `1080×1920`, `30 FPS` (or `60 FPS`), `-14 LUFS`, `0` black frames, max static span `< 1.5s`, pacing contrast `>= 1.4x`.
2. **Whole-Episode 1 FPS Contact Sheet + Frame 0 Poster:**
   Extract `out/poster.jpg` (frame 0) and `out/sheet.png` (1 fps grid via FFmpeg `fps=1,scale=270:480,tile=5xN`) and inspect BOTH directly with Claude's native vision!
3. **High-Density Beat Strips (`5–10 FPS`) + Detail Crops:**
   For every hero transition, mechanical reveal, or character reaction beat, extract a 6–12 frame strip (via FFmpeg `-ss <start> -to <end> -vf "fps=8,scale=320:-1,tile=6x2"` or `render.mjs --strip / --crop`) and inspect directly with vision to catch clipping, overlap, stiff linear timing, or jitter!
4. **Strict Verdict (`SHIP` or `FIX <beat_ids>`):**
   Log each round in `<episode>/out/review.md`. Patch timing in `keys.json` first before rewriting scene geometry. After `SHIP`, generate the zero-dash social publishing pack (`outputs/social/<slug>-social-pack.md`).
