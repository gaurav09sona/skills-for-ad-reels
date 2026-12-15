---
name: doc-to-video
description: >-
  End-to-end pipeline to turn any document (PDF, Markdown, text file, URL, notes,
  or topic) into a 2D flat-vector animated Vietnamese educational video using
  Remotion and VieNeu-TTS-v3-Turbo, saving all artifacts to the paths configured
  in studio.config.json. Use whenever the user provides a document or topic and
  asks to create, script, illustrate, voice, or render a video.
---

# Document-to-Video Pipeline (Multi-Mode Remotion + VieNeu-TTS-v3-Turbo)

Follow this exact workflow to transform a source document or topic into a polished, voice-synced Vietnamese video in **any of 5 supported visual modes** (`2d-svg`, `ai-storybook`, `3d-motion`, `broll-footage`, `25d-lottie`) while keeping `C:` drive clean.

## Supported Video Modes (`storyboard.videoMode`)

1. **`2d-svg` (default):** Classic 2D flat-vector cartoon explainer (`intro-hook`, `title-hero`, `narrative`, `timeline-flow`, `split-compare`, `showcase-swatches`, `milestone-trophy`, `outro-poll` + custom SVG components in `illustrations.tsx`).
2. **`ai-storybook`:** AI-generated artwork scenes (`type: "media-story"`, `media: { kind: "image", prompt: "<detailed English visual prompt, no text>", artStyle, motion: "zoom-in"|"zoom-out"|"pan-left"|"pan-right"|"pan-up"|"drift", overlay: "warm-dust"|"vignette"|"light-leak"|"film-grain", layout: "fullscreen"|"framed", dim: 0.34 }`). Run `npm run video:media -- <slug>` before TTS/stills/render to generate images automatically.
3. **`3d-motion`:** WebGL / Three.js 3D Motion Graphics (`type: "scene-3d"`, `scene3d: { preset: "bar-chart-3d"|"globe-network-3d"|"floating-cards-3d"|"solar-orbit-3d"|"cube-matrix-3d"|"isometric-blocks-3d"|"dna-helix-3d"|"product-showcase-3d", cameraMotion: "orbit"|"dolly-in"|"crane-up"|"pendulum"|"static", wireframe?: boolean, items?: [{ label, value, color }] }`). Zero external API needed!
4. **`broll-footage`:** Real video B-Roll & Screen Recording (`type: "media-story"`, `media: { kind: "video", src?: "media/<file>.mp4", stockQuery?: "<English stock search query>", layout: "fullscreen"|"framed"|"phone-frame"|"browser-frame"|"split-top", startFromSec?, playbackRate?, muted: true, loop: true }`). Run `npm run video:media -- <slug>` when `stockQuery` is used.
5. **`25d-lottie`:** CSS 3D perspective + Lottie vector motion (`type: "parallax-25d"`, `motion25d: { variant: "flip-cards"|"tilt-deck"|"parallax-layers"|"kinetic-3d", cards?: [{ badge, title, subtitle, backTitle?, backText?, color?, icon? }], lottie?: "sparkles"|"pulse-rings"|"orbit-dots"|"check-burst"|"wave-bars" }`).

You may also **mix scene types freely** inside a single storyboard (e.g., `scene-3d` opener + `parallax-25d` flip-cards + `media-story` B-roll + `outro-poll` closer)!

## Step 1: Read Config & Source Document

1. Read `studio.config.json` to know the active `paths.projectsDir`, `paths.outputDir`, `tts.defaultVoice`, `branding.channelName`, and `branding.defaultAspect`.
2. Ingest the user's source material:
   - Local PDF / Markdown / TXT / image: read using `read_file`.
   - Web link or topic: gather facts using `search_web` (or the user's pasted text).
3. If the user didn't specify preferences, use sensible defaults from `studio.config.json` (default `9:16` TikTok/Shorts vertical, ~55–90s across 6–8 scenes, voice `Hải Đăng`). If the user asked for a long landscape YouTube explainer, use `aspect: "16:9"` and 8–14 scenes.

## Step 2: Distill Into a Storytelling Script

Design a crisp, engaging Vietnamese script modeled on high-retention 2D explainer channels:
- **Scene 1 (`intro-hook`)**: 1 punchy curiosity hook (`theme: "night-mystery"` or dramatic contrast), 15–25 words.
- **Scene 2 (`title-hero`)**: Introduce the channel & topic title (`theme: "sunburst-amber"`, `background: "sunburst"`), 15–25 words.
- **Scenes 3–N (mix of `narrative`, `timeline-flow`, `split-compare`, `showcase-swatches`, `milestone-trophy`)**:
  - Break the document into 3–6 clear visual beats. Vary scene types and themes so every 8–12 seconds feels fresh!
  - Keep each scene's `narration` concise (20–45 Vietnamese words, 1–3 crisp sentences) so `VieNeu-TTS-v3-Turbo` delivers lively pacing.
  - Use `pill` with `·` separators (e.g., `"Đà Lạt · Lâm Đồng · 1.500m"`) and `stats` or `stamp` badges to anchor key numbers/facts from the document.
- **Final Scene (`outro-poll`)**: End with a fun 2-option question (`theme: "royal-finale"`) encouraging viewers to comment.

## Step 3: Scaffold Project & Write Storyboard + Custom SVG Illustrations

1. Pick a clean lowercase slug (e.g., `lich-su-pho-ha-noi`, `ai-agent-la-gi`) and run:
   ```powershell
   npm run video:new -- <slug>
   ```
2. Read the references as needed:
   - [Storyboard JSON Schema](./references/storyboard-schema.md)
   - [2D Flat-Vector SVG Style Guide](./references/style-guide.md)
   - Style cards in `styles/*.md` (`warm-folk-2d`, `paper-editorial`, `tech-blueprint`, `night-mystery-doc`, `bold-poster-ads`) to pick matching `defaultTheme`, `fontPreset`, `bgm.preset`, and `sfx`.
3. Write `<projectsDir>/<slug>/storyboard.json` with validated scene data (set `fontPreset`, `bgm: { preset, volume }`, `sfx: true`, `normalizeLoudness: true`).
4. Author **bespoke flat-vector cartoon SVG illustrations** in `<projectsDir>/<slug>/illustrations.tsx` tailored specifically to the document's subject (characters, objects, diagrams, mini-scenes) using the `IllustrationRenderProps` signature (`frame`, `fps`, `accentColor`, `variant`) and subtle motion helpers (`floatY`, `gentleTilt`) from `../../src/lib/motion`.
5. Run `npm run typecheck` and `npm run video:check -- <slug>` to verify TypeScript compilation, Vietnamese typography, illustration keys, and 9:16 safe-zone budgets with zero errors.

## Step 4: Synthesize Vietnamese Voiceover & Auto-Sync Timeline

Run:
```powershell
npm run video:tts -- <slug>
```
- Uses the configured `tts.provider` in `studio.config.json` (default `"auto"`): tries `https://nam194-vieneu-tts-v3-turbo.hf.space` first, and **automatically falls back to the local offline ONNX `vieneu` engine** (stored in `.venv` & `.cache/huggingface` on Drive D) if Hugging Face is unreachable or unstable.
- Force 100% offline synthesis with `npm run video:tts -- <slug> --offline` (or `--online` for cloud only).
- Caches WAVs under `<cacheDir>/tts/`, writes `<projectsDir>/<slug>/public/audio/<sceneId>.wav`, reads exact WAV lengths, and generates `<projectsDir>/<slug>/timeline.json` with frame-accurate subtitle cues.
- If the user asks to change voice, pass `--voice="Ngọc Huyền"` (or update `voice` in `storyboard.json`). Run `npm run tts:voices` to list all online and offline voices.

## Step 5: Visual QA (Inspect Keyframe Stills & Contact Sheet)

Run:
```powershell
npm run video:stills -- <slug>
```
- Runs automated QA (`video:check`), renders per-scene PNGs, and generates a single tiled contact sheet at `<projectsDir>/<slug>/previews/preview-sheet.jpg`.
- Inspect `preview-sheet.jpg` (and individual PNGs if needed) using `read_file`.
- Check for:
  - Text overflow or cramped subtitle cards.
  - SVG proportions, contrast against background, and safe zones (keep bottom 18% and top 8% unobstructed on `9:16`).
  - Vietnamese diacritics rendering cleanly.
- If anything looks off, fix `storyboard.json` or `illustrations.tsx` and re-run `video:stills` to verify.

## Step 6: Render Final MP4 Video (or Fast Audio Remix)

Run:
```powershell
npm run video:render -- <slug>
```
(Or run Steps 4–6 together with `npm run video:build -- <slug>` when doing quick re-builds.)
- Automatically normalizes final audio loudness to **−14 LUFS (−1.5 dBTP)** and saves a silent master cache (`<cacheDir>/silent/<slug>.silent.mp4`).
- To change BGM preset, SFX, or loudness later **without re-rendering frames**, run:
  ```powershell
  npm run video:audio -- <slug> --bgm=editorial --save
  ```
- Outputs `<outputDir>/<slug>.mp4` (default `./output/<slug>.mp4`) and auto-cleans `<tempDir>`.
- Report back to the user with:
  - Clickable `file:///` link to the rendered `.mp4`.
  - Total duration, aspect ratio, voice used, and brief scene summary.
  - Mention they can open the interactive visual editor anytime with `npm run studio -- <slug>`.
