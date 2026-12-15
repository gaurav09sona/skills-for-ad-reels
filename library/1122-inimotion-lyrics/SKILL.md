---
name: inimotion-lyrics
description: >-
  Studio-grade Remotion AI Agent Skill for creating 1080x1920 @ 60fps "Found Lyrics / Hidden in Plain Sight"
  multi-world kinetic lyric videos synced to any song. Every lyric line is discovered inside a different dense,
  authentic real-world text environment (screenplay, aged newspaper, clinical report, midnight notes, poetry book,
  LED billboard, WhatsApp chat, sports standings, RAB receipt, handwritten notebook, search engine with skeleton
  shimmer, vinyl player, or custom worlds) with 3D macro camera choreography, Dark <-> Light editorial contrast,
  tactile optical FX, and 60fps audio reactivity. Use whenever the user asks to create a creative multi-world
  music lyric video in Remotion.
---

# IniMotion Lyrics — Multi-World "Found Lyrics" Kinetic Video Engine

Production skill & modular Remotion kit (`src/kits/inimotion-lyrics/`) for turning any song segment (35–55s vertical `1080×1920 @ 60fps`) into an unpredictable, high-taste **Found Lyrics** video where **each lyric line is typed or highlighted inside a different dense, real-world text environment**—never floating words on an empty black screen.

---

## Bundled Architecture

- **Modular Remotion Kit (`src/kits/inimotion-lyrics/`):**
  - `CameraRig`, `Layer3D` — 3D perspective virtual camera with Graph-Editor easing (`smooth`, `whip`, `snapOut`), handheld organic weave, automatic motion blur on fast whips, and musical bass micro-punch.
  - `OpticalFX` — 35mm film grain, floating atmospheric dust, audio-reactive Pro-Mist halation, OLED vignette.
  - `FoundText` — `TypedSpan` (live typing + glowing caret) & `Stabilo` (left-to-right marker sweep).
  - `TactileFX` — `TiltShiftLens`, `ReadingSpotlight`, `PaperTexture`, `LedDotMatrix`, `HandCircle`, `HandStrike`, `MouseCursor`, `SkeletonBar`, `WhipBridge`, `LyricWatermark`.
  - `palettes.ts` — Curated `LYRIC_FONTS` (`InstrumentSerif`, `SpaceGrotesk`, `JetBrainsMono`, `Caveat`) & `LYRIC_PALETTES` (`dark` vs `lightPrint`).
- **Audio Prep Script:** `scripts/prep-lyric-audio.mjs` (slices `.mp3`/`.mp4`/`.wav` via FFmpeg + generates 60fps `AUDIO_RMS` & `AUDIO_BASS`).
- **Deep References (READ BEFORE BUILDING A NEW SONG):**
  - [Found Lyrics Worlds Catalog (15+ Tested Worlds)](./references/worlds-catalog.md)
  - [Battle-Tested Visual & Engineering Laws](./references/visual-laws.md)

---

## End-to-End Production Workflow

### Step 0 — Environment & Remotion Preflight (ALWAYS RUN FIRST!)
Before fetching lyrics or writing any scene, inspect the user's current workspace:
1. **Check Node.js (`node -v`) & FFmpeg (`ffmpeg -version`):**
   - Require `Node.js >= 20.19.0`.
   - If `ffmpeg` is missing from `PATH`, pause and give the user the exact 1-line install command for their OS (`winget install Gyan.FFmpeg` on Windows, `brew install ffmpeg` on macOS, `sudo apt install ffmpeg` on Ubuntu/Debian) before continuing.
2. **Check for an existing Remotion project (`package.json`):**
   - **If no `package.json` exists or `remotion` is NOT installed:** Inform the user clearly that Remotion is not yet set up in this workspace, and ask for permission to bootstrap it automatically. Once confirmed, copy the bundled starter files (`package.json`, `tsconfig.json`, `remotion.config.ts`, `src/index.ts`, `src/Root.tsx`, `src/kits/inimotion-lyrics/`, and `scripts/`) from this skill folder into the workspace and run `npm install`.
   - **If Remotion IS installed, check for required packages** (`@remotion/media`, `@remotion/google-fonts`, `@remotion/whisper-webgpu`, `@remotion/captions`, `mediabunny`, `@mediabunny/server`): if any are missing, install them (`npm install ...`).
3. **Ensure the Modular Kit & Scripts exist in the workspace:**
   - If `src/kits/inimotion-lyrics/` or `scripts/prep-lyric-audio.mjs` / `scripts/transcribe.mjs` are missing from the workspace, copy them directly from this skill folder so all imports and CLI tools work out of the box.

### Step 1 — Fetch Official Lyrics & Segment Selection (**Approval Gate 1**)
1. Inspect the source audio/video duration with `ffprobe`.
2. Fetch exact official lyrics from LRCLIB (`node scripts/fetch-lyrics.mjs "<title> <artist>"`) so Whisper never mishears words.
3. **STOP FOR APPROVAL GATE 1 (Song Segment & Watermark):**
   - If the source file is a full song (`> 65s`) and the user has NOT specified which section to cut, present **2–3 strong 35–55s segment options** (showing the exact lyrics of each option; if it's a duet/collab, ensure both vocalists get screen time) and ask which option they want + their preferred bottom watermark handle (e.g., `created by @username | Song — Artist`, or no watermark).
   - *(Auto-skip Gate 1 only if the audio is already trimmed `<= 60s` AND the user explicitly said to skip approval / already specified their segment & watermark.)*

### Step 2 — Direct the Multi-World Storyboard (**Approval Gate 2**)
Before slicing audio or writing any Remotion scene code, read [`references/worlds-catalog.md`](./references/worlds-catalog.md) and design a **Multi-World Storyboard** for the approved lyrics:
- Assign **a DIFFERENT dense textual world to every 1–2 lyric lines** matching the meaning of the words.
- Alternate **Dark ↔ Light** materials for visual pacing (never 50 seconds of uniform dark boxes, and never pure `#FFFFFF` flashbangs).
- Invent 1–3 fresh custom worlds whenever a song's theme calls for it (e.g. boarding pass, wedding RAB receipt, courtroom transcript, Instagram comments).
- Plan a crisp **0.16s `#000000` OLED blackout** right before the main chorus drop if transitioning from a Light Paper world into a Dark Neon chorus.
- **STOP FOR APPROVAL GATE 2 (Storyboard Sign-Off):** Present a concise scene-by-scene table (`Line / Lyrics` → `World Environment` → `DARK / LIGHT` → `Typing / Highlight / Tactile Props`) and wait for the user to approve or tweak any world before writing code!

### Step 3 — Slice Audio, Verify Whisper Sync & Extract 60fps Envelope
Once the user approves the segment & storyboard:
1. **CRITICAL — Verify real timestamps against the actual audio file:** Music videos (`.mp4`) and live recordings often have a `+3s` to `+10s` intro offset compared to studio LRCLIB timestamps. Always verify the exact offset with Whisper (`node scripts/transcribe.mjs lyric/<slug> --audio audio.wav --model small --lang id`) and re-slice if needed so every single line hits dead-on beat.
2. Run the bundled zero-dep prep script:
   ```bash
   node scripts/prep-lyric-audio.mjs <slug> --input "<path/to/audio.mp3|mp4>" --start <exactStartSec> --duration <durSec>
   ```
   This outputs:
   - `public/lyric/<slug>/audio.wav` (clean fade-in/out)
   - `src/videos/lyric/<slug>/audioEnvelope.ts` (`AUDIO_RMS` & `AUDIO_BASS` arrays @ 60fps)

### Step 4 — Build Scenes Using `src/kits/inimotion-lyrics`
Create `src/videos/lyric/<slug>/` with:
- `scenes/Scene1....tsx` through `SceneN....tsx`
- `<Slug>Lyric.tsx` assembling overlapping `<Sequence>` blocks (`OVERLAP = 12` frames = `0.2s` cross-whip transitions), `<WhipBridge>`, `<OpticalFX>`, and `<LyricWatermark songTitle="..." artist="..." creator="@userhandle" />` (using the user's chosen creator handle, or omit if they opted out).
- Register the composition in `src/Root.tsx` under `<Folder name="lyric">` (`1080×1920`, `60fps`).

Follow **every rule** in [`references/visual-laws.md`](./references/visual-laws.md):
- Zero empty voids — surround active lyrics with authentic, genre-accurate context copy.
- Safe macro framing (`z: 170–235`; positive `x` shifts right to keep left-aligned text centered).
- Zero layout shift on physical paper/receipts/notebooks (fixed `height` / `minHeight`).
- Print-authentic ink (`#9B1B24` Oxblood, `rgba(214,168,62,0.56)` Vintage Ochre) on Light Paper — zero neon LED glow on paper!
- No `HandUnderline` clutter stacked underneath `Stabilo` boxes.
- Authentic UI realism (normal font sizes in WhatsApp, `SkeletonBar` shimmer before Search results resolve).

### Step 5 — Typecheck & Preview-First Handoff
Run TypeScript verification:
```bash
npx tsc --noEmit
```
**Do NOT run `npx remotion render` automatically unless the user explicitly asks.** Stop once `tsc --noEmit` passes cleanly so the user can preview, tweak, and render the final MP4 directly inside **Remotion Studio** (`npm run dev` → folder `lyric`).
