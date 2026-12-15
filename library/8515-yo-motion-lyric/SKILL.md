---
name: yo-motion-lyric
description: >-
  Creates original, song-specific 60fps kinetic motion-lyric videos in Remotion
  from a single audio file. Automatically detects duration, BPM, beats, vocal
  onsets, and lyrics (plus title/artist when recognized), directs bespoke visual
  worlds and varied continuous 7-DOF Steadicam camera choreography matched to
  the song's meaning and mood (zero beat-pumping, zero repetitive transitions),
  and exports a social-media-ready H.264 BT.709 MP4. Use whenever the user
  provides an audio file and asks to create a motion lyric video or kinetic
  typography video.
---

# YO Motion Lyric (`yo-motion-lyric`)

Create fluid, **song-specific** 60fps motion-lyric videos in Remotion from **a single audio file** (for example: *"Create a motion lyric video from this song: example.mp3"*).

Every song receives its own original visual worlds, color palette, varied camera choreography, and bespoke transitions — driven by a smooth **7-DOF Continuous C¹ Hermite Steadicam engine** (`SmoothCameraRig.tsx`) and dual kinetic lyric renderers (`KaraokeLine.tsx` and `KineticText.tsx`).

## Inputs

- **Required:** One audio file (`.mp3`, `.wav`, `.m4a`, `.flac`) of any duration (`8s` to `90s+`).
- **Optional:** User-supplied lyrics, title/artist override, `cover.jpg`, visual style preference, or aspect ratio (`1080×1350` 4:5 vertical by default; `1080×1920` 9:16 Reels/Shorts if requested).
- **No personal logo or closing outro by default:** Only add a logo or outro card when the user explicitly requests one.

## Step-by-Step Workflow

### Step 1: Scaffold the Remotion Project
If the target project folder is not yet a Remotion project (if another song already exists in the workspace, create a clean subfolder for the new song so existing work is never overwritten):
1. Copy the starter files from [resources/](./resources/) into the project (`package.json`, `tsconfig.json`, `remotion.config.ts`, `public/fonts/*`, `src/index.ts`, `src/index.css`, `src/Root.tsx`, `src/components/*`, `src/config/*`, `src/styles/theme.ts`).
2. Locate the user's audio file — attached in chat, stored inside the workspace, or given as a local path — and copy it to `public/audio.mp3` (and optional cover art to `public/cover.jpg`).
3. Install dependencies (`npm install`). On Windows PowerShell 5.1, use `npx.cmd` instead of `npx` and `;` instead of `&&`.

### Step 2: Analyze Song, Lyrics, Tempo & Exact Vocal Timing
Run [analyze_audio.py](./scripts/analyze_audio.py) (install Python packages once via `pip install -r ./scripts/requirements.txt` if available):

```bash
python "<skill_dir>/scripts/analyze_audio.py" "public/audio.mp3" "src/data/timing.json" --cover-out "public/cover.jpg"
```

What the script detects:
1. **Identity (`recognized`, `title`, `artist`, `cover.jpg`):** Checks audio metadata (`mutagen`) and free audio fingerprinting (`shazamio`).
2. **Official Lyrics (`officialLyrics`):** Fetches official spelling from `lrclib.net` when recognized and uses it to guide `faster-whisper`.
3. **Timing (`words`, `vocalOnsets`, `beats`, `bpm`, `durationInSeconds`, `totalFrames`):** Word timestamps, harmonic vocal onsets (HPSS), and percussive beats.
4. **Unrecognized Track Rule (`recognized: false` — extreme remix, mashup, unreleased song, or offline):**
   - Never guess a fake title/artist or render raw filenames (`example.mp3`) or `"Unknown Artist"` in the video.
   - Omit song title and artist chrome cleanly and focus entirely on the sung lyrics.
5. **Fallback When Python Audio Libraries Are Unavailable:**
   - Read exact `durationInSeconds` with `ffprobe`.
   - Split `public/audio.mp3` into short `4-second` clips with `ffmpeg` (`-ss <start> -t 4`) and combine vocal-band RMS energy peaks (`highpass=f=300,lowpass=f=3000`) with direct audio listening (or user-provided lyrics) to lock every syllable's exact onset within `±0.05s`.
6. **Zero-Early Vocal Sync:** Cross-check every line against actual vocal onsets so no word appears before it is sung. Encode held notes with smooth cascading tails (`tailChar`/`tailCount` in `KaraokeLine` or `stretch()` in `KineticText`).

### Step 3: Direct a Custom Visual & Motion Plan for THIS Song
**Mandatory:** Read [creative-direction.md](./references/creative-direction.md) before writing any scene code.
- **Original visuals tailored to the lyrics:** Translate the literal meaning, verbs, objects, and emotion of every lyric phrase into rich, tactile visual worlds (never bare abstract gradient boxes, never unrelated placeholder text, and never clone the same scene lineup across different songs).
- **Custom 3–4 color palette & typography:** Choose colors and font pairings that fit this song's mood.
- **Varied camera choreography per scene:** Assign each scene a **distinct continuous camera movement style** matched to its lyrics (e.g., horizontal tracking, 3D Z-corridor fly-through, diagonal ascent, constant-speed 3D orbital revolve, close-up pull-back crane curve) — **never repeat the exact same camera direction or spatial layout in two consecutive scenes**.
- **Unique physical transitions:** Connect every scene boundary with a distinct, physically motivated transition matching the two worlds (e.g., 3D app-sheet rise, Z-flythrough portal, 3D perspective carousel swing, radial iris bloom, horizon aperture curtain) — **never repeat identical opacity cross-fades across every cut**.
- **Flexible scene count:** Match the song's exact length (`8–16s`: 2 scenes; `16–26s`: 3 scenes; `26–36s`: 4–5 scenes; `36–60s+`: 5–8 scenes) so the final scene extends smoothly to `TOTAL_FRAMES` with **zero trailing blank frames**.

### Step 4: Build Fluid 60fps Scenes & Transitions
Read [motion-and-sync-rules.md](./references/motion-and-sync-rules.md) (and optionally [scene-archetypes.md](./references/scene-archetypes.md)) before coding:
- **Primary camera engine (`SmoothCameraRig.tsx`):** Wrap each scene in `<SmoothCameraRig waypoints={...} />` using global frames (`useCurrentFrame()`). Waypoints interpolate through a **non-uniform C¹ Cubic Hermite spline** across all 7 DOFs (`x, y, z, log(scale), rotateX, rotateY, rotateZ`) so the camera **flows continuously without stopping between phrases** (`max/min speed ratio ≤ 3.5×`).
- **No beat-pumping ("jedag-jedug"):** Never scale cards, icons, or the camera up and down repeatedly on every beat. Create energy through expressive 3D arcs, Z-depth parallax, light sheens, and crisp lyric timing.
- **Dual lyric engines:** Use `<KaraokeLine />` (`resources/src/components/KaraokeLine.tsx`) for smooth per-letter color sweeps, soft focus entrances, and optical DOF on previous lines; use `<KineticText />` (`resources/src/components/KineticText.tsx`) when a scene calls for per-letter pop-up or live typing with a blinking caret.
- **Full-bleed lighting & backgrounds:** Every backdrop gradient, sunbeam, lens flare, or vignette must extend well beyond the canvas (`inset: -500` to `-2600`) so tilted 3D cameras never expose edges or cut-off rectangles.
- **60fps live preview performance:** Avoid animating CSS `filter: blur()` on large full-screen or hero containers during camera sweeps; rely on GPU `transform` + `opacity` + Z-depth for smooth 60fps playback.
- **Bundled local fonts:** Keep `public/fonts/*.woff2` loaded via `FontFace` + `staticFile()` in `src/styles/theme.ts` so preview and rendering never time out on external font servers.

### Step 5: Verify Visually Before Rendering MP4
Do **NOT** render the final MP4 until the user approves the preview:
1. Run `npx tsc --noEmit` (`npx.cmd tsc --noEmit` on Windows) and fix every error.
2. Launch Remotion Studio (`npx remotion studio` / `npx.cmd remotion studio`) in the background so the user can preview live at `http://localhost:3000`.
3. Render **8–12 verification frames** via [render_preview_sheet.mjs](./scripts/render_preview_sheet.mjs), stitch them into a contact sheet with `ffmpeg`, and inspect the image carefully:
   ```bash
   node "<skill_dir>/scripts/render_preview_sheet.mjs" "<project_dir>" "<temp_dir>" "<f1,f2,...>" MotionLirik 0.5
   ```
   **Must include:** every scene's main lyric peak, **every mid-transition frame**, AND **~0.3s before each scene ends** (to prove zero text clipping, zero cut-off lighting effects, and zero black transition seams!). Fix any flaw before presenting to the user.
4. Present a brief summary of the custom storyboard (why each visual world and camera move fits its lyric), the detected lyrics, and invite the user to review the preview at `http://localhost:3000`.

### Step 6: Export Social-Media-Optimized 60fps MP4
Only after the user approves the preview, render a crisp master and run the FFmpeg social-media mastering pass (`1080×1350`, `60fps` CFR, `H.264 High@L4.2`, `yuv420p`, explicit `BT.709` color tags, `GOP 120`, `AAC 320 kbps` 48 kHz stereo, `+faststart`):

```bash
# 1. Render high-quality master from Remotion (use npx.cmd on Windows)
npx remotion render MotionLirik "out/master_raw.mp4" \
  --codec=h264 --crf=14 --pixel-format=yuv420p \
  --audio-codec=aac --audio-bitrate=320k --color-space=bt709

# 2. Optimize for Instagram Reels / TikTok / YouTube Shorts & move moov atom to front
ffmpeg -y -i "out/master_raw.mp4" \
  -c:v libx264 -profile:v high -level:v 4.2 -pix_fmt yuv420p \
  -preset slow -crf 17 -r 60 -g 120 -bf 2 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart \
  "out/motion-lirik-60fps.mp4"
```

Remove temporary `out/master_raw.mp4`, then verify the final MP4 with `ffprobe` (`60/1` CFR, `yuv420p`, `bt709`, `High@4.2`, `aac 48000 Hz stereo ~320k`) before sharing the finished file.

## Cloud & Headless Environment Notes
- **No browser / port forwarding:** Skip Remotion Studio and share the stitched PNG contact sheet from `render_preview_sheet.mjs` for user review before rendering MP4.
- **Low-RAM containers (2–4 GB):** Pass `--concurrency=2` to `remotion render` to prevent Chromium out-of-memory crashes.
- **Offline / restricted networks:** Bundled local fonts in `public/fonts/` work completely offline; if online song recognition is blocked, use the 4-second audio slice audit and omit title/artist chrome cleanly.
