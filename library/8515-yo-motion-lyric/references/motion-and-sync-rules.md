# Motion Physics, Sync, Performance & Render Standards

These engineering rules guarantee liquid-smooth 60fps camera movement, accurate lyric timing, zero visual artifacts, and crisp social-media MP4 exports.

---

## 1. Continuous 7-DOF Steadicam Camera (`SmoothCameraRig.tsx`)

- **Default camera engine:** Wrap every scene in `<SmoothCameraRig waypoints={...} />` (`resources/src/components/SmoothCameraRig.tsx`) driven directly by **global frames** (`useCurrentFrame()`).
- **Why C¹ Non-Uniform Cubic Hermite Splines beat piecewise ease-in-out:**
  - Piecewise ease-in-out slows velocity to `0` at every keyframe, making the camera look stop-start ("moves once, freezes, then moves again").
  - `SmoothCameraRig` computes time-weighted continuous tangents across all 7 DOFs (`x, y, z, log(scale), rotateX, rotateY, rotateZ`) so position AND velocity flow continuously across every waypoint with **zero dead stops**.
- **Constant-Flow Speed Rule (Anti Stop-Start):**
  - Never pair a fast `5–8 px/frame` dash with a sluggish `0.15 px/frame` crawl inside the same scene (a `20×` speed drop looks like a dead stop to the human eye!).
  - Keep every scene's primary travel smooth and monotonic along its chosen axis so `maxSpeed / minSpeed <= 3.5×` and `stoppedFrames = 0`.
  - When building a new song, verify waypoint spacing mathematically (or with a quick Node velocity check) so velocity never drops near zero mid-scene.
- **Camera Centering Formula (`1080×1350`, viewport center `540, 675`):**
  - `screenX = 540 + S * (px + cam.x - 540)`
  - `screenY = 675 + S * (py + cam.y - 675)`
  - To keep an element centered at `(px, py)`: set `cam.x = 540 - px`, `cam.y = 675 - py`.
  - Always check `screenX` of the leftmost character AND rightmost edge at **both** the word's onset AND `0.3s` before the scene ends so continuous camera motion never drifts text off-screen!
- **Zero Beat-Pumping ("Jedag-Jedug"):**
  - Never multiply card `scale` or camera `scale` by a repetitive BPM sine wave (`beatKick` / `grooveScale`).
  - Keep ambient sound bars / waveforms moving as calm organic waves; let real 3D camera arcs and typography timing carry the rhythm.
- **Legacy `CameraRig.tsx`:** Kept in `resources/src/components/CameraRig.tsx` only for reference when adapting older `examples/scenes/` patterns that require `solvePhysicsCamera`.

---

## 2. Zero-Early Vocal Sync & Dual Lyric Engines

- **Vocal timing accuracy:**
  - Never trust raw Whisper timestamps blindly — Whisper often anticipates vocals by `0.15s–0.45s` or compresses sustained vowels.
  - Cross-check against `vocalOnsets` (HPSS peaks). If Python audio libraries are unavailable, split `public/audio.mp3` into `4-second` clips via `ffmpeg`, inspect vocal-band energy (`300–3000 Hz`), and verify exact syllable onsets directly so every lyric lands within `±0.05s` of the voice.
- **Choose the right lyric component for each scene:**
  - **`KaraokeLine.tsx` (recommended for smooth editorial & glass UI):** Feather-soft optical entrance (`translateY` + subtle initial blur pull) with **zero horizontal layout jitter**, liquid per-letter RGB color sweep, cascading harmonic stretched vowel tails (`tailChar`/`tailCount`), and gentle optical DOF dimming (`dimAtSec`) when the next line becomes active.
  - **`KineticText.tsx` (great for tactile pop-ups & live typing):** Per-letter `smoothGrow` width expansion (`1.18em` over 11f `EXPO_OUT`, `+4px → 0` slide to prevent wide-glyph overlap) and optional blinking typing caret (`mode="type"`).

---

## 3. Visual Polish & 60fps Live Performance Rules

- **100% Full-Bleed Lighting, Backdrops & Flares:**
  - Any background gradient inside a 3D `<SmoothCameraRig>` MUST use oversized negative bleed (`inset: -2000` to `-2600`) so tilted 3D cameras and deep pans never expose canvas edges.
  - Any diagonal sunbeam, lens streak, or glow overlay MUST also be **full-bleed** (`inset: -500` with feathered gradient stops) — never use a fixed-height rectangle (`height: 780`) whose top/bottom cutoff edges show inside the frame!
  - During 3D perspective carousel transitions (`rotateY`), set the outer stage background to a matching color gradient so angled edges never expose harsh black triangles.
- **Keep Live Remotion Studio Preview at 60fps:**
  - Avoid animating CSS `filter: blur(...)` every frame on huge `800px+` cards or full-screen wrappers while the camera is sweeping — heavy per-frame software blur causes browser frame drops that feel like camera stutter.
  - Instead, use pure GPU-composited `transform: translate3d(...) scale(...) rotate(...)`, `opacity`, and `translateZ` parallax for transitions and background depth; restrict light `blur` to compact text lines (`KaraokeLine` `dimBlurPx: 2–3px`) or static background layers.
- **Offline-Safe Bundled Local Fonts:**
  - Keep `.woff2` font files locally inside `public/fonts/` and load them via `FontFace` + `staticFile('fonts/...')` in `src/styles/theme.ts`.
  - Local bundled fonts load in `<5ms` with zero internet dependency and completely prevent Chromium `delayRender()` 30s timeouts from `fonts.gstatic.com`.
  - If adding an extra font via `@remotion/google-fonts/*`, either download its `.woff2` into `public/fonts/` or keep total simultaneous Google Font files `<= 5`.
- **Proportional Chat Bubble Tail (if building a chat scene):**
  - Scale tail geometry proportionally from `fontSize` (`cornerRadius = 0.68*fs`, `tailW = 0.72*fs`, `tailH = 0.54*fs`, `tailOutset = -0.14*fs`, `viewBox="0 0 56 42"`, path `M12 14 H37 C36 27 43 36 54 41 C40 42 27 39 17 32 L12 14 Z`) so large text bubbles never detach from their tail.
- **Resilient Cover Artwork:** Use native `<img>` with `onError` fallback (`CoverArtwork.tsx`) so missing `public/cover.jpg` never breaks rendering.

---

## 4. Mandatory Visual Verification Before Final MP4

**Never render a full MP4 before the user approves the preview.**
1. Run `npx tsc --noEmit` (`npx.cmd tsc --noEmit` on Windows) — must exit `0`.
2. Start Remotion Studio (`npx remotion studio` / `npx.cmd remotion studio`) at `http://localhost:3000`.
3. Render an **8–12 frame verification contact sheet** via `scripts/render_preview_sheet.mjs` + `ffmpeg` `xstack` and inspect it visually:
   - Include each scene's primary lyric moment,
   - Include **mid-transition frames** for every scene boundary (confirm zero black seams or cut-off boxes),
   - Include **~0.3s before every scene ends** (confirm continuous camera travel never pushes text out of frame).
4. Fix any visual or framing flaw and re-verify before asking the user to review.

---

## 5. Social-Media 60fps MP4 Mastering Standard

After user approval, produce a clean master optimized for Instagram Reels, TikTok, and YouTube Shorts (preserves sharpness, smooth 60fps motion, and accurate colors after platform re-encoding):

```bash
# Step 1: Render near-lossless 60fps master from Remotion (use npx.cmd on Windows PowerShell)
npx remotion render MotionLirik "out/master_raw.mp4" \
  --codec=h264 --crf=14 --pixel-format=yuv420p \
  --audio-codec=aac --audio-bitrate=320k --color-space=bt709

# Step 2: Social-media FFmpeg mastering pass (High@L4.2, explicit BT.709, 2s GOP, AAC 320k, faststart)
ffmpeg -y -i "out/master_raw.mp4" \
  -c:v libx264 -profile:v high -level:v 4.2 -pix_fmt yuv420p \
  -preset slow -crf 17 -r 60 -g 120 -bf 2 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart \
  "out/motion-lirik-60fps.mp4"
```

Delete `out/master_raw.mp4` once finished and verify the final MP4 with `ffprobe`:
- `width=1080`, `height=1350` (or `1080×1920`), `r_frame_rate=60/1`, `avg_frame_rate=60/1`
- `codec_name=h264`, `profile=High`, `level=42`, `pix_fmt=yuv420p`
- `color_space=bt709`, `color_transfer=bt709`, `color_primaries=bt709`
- `codec_name=aac`, `sample_rate=48000`, `channels=2`, `bit_rate~320000`
- `moov` atom moved to start (`+faststart`)
