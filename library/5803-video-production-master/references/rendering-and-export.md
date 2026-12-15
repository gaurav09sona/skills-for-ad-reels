# Rendering, Export Presets & Post-Render Verification Protocol

Never mark a video production task complete until the output has been rendered, inspected with `ffprobe`, and visually verified via frame extraction.

---

## 1. Gate 4: Low-Res Preview & Still Frame Checks

Always verify layout, typography, and motion timing with a fast preview before running a full-resolution production render.

### Remotion Preview & Stills
```powershell
# 1. Extract key still frames (fast, verifies layout & fonts at exact frames)
npx.cmd remotion still src/index.ts <CompId> out/preview_f000.png --frame=0
npx.cmd remotion still src/index.ts <CompId> out/preview_f045.png --frame=45
npx.cmd remotion still src/index.ts <CompId> out/preview_f120.png --frame=120

# 2. Render a half-resolution (540p) fast draft video
npx.cmd remotion render src/index.ts <CompId> out/draft_preview.mp4 --scale=0.5 --crf=26
```

### HyperFrames Preview & Stills
```powershell
# Validate contract and capture test frames
npx.cmd hyperframes check
npx.cmd hyperframes capture --frame 0,45,120 --out out/stills
```

---

## 2. Production Render & Export Settings

### Remotion Production Renders
```powershell
# Standard 1080p H.264 MP4 (Universal web/social compatibility)
npx.cmd remotion render src/index.ts <CompId> out/final.mp4 --codec=h264 --crf=18 --pixel-format=yuv420p

# Transparent Overlay (ProRes 4444 .mov for NLE compositing)
npx.cmd remotion render src/index.ts <CompId> out/overlay_alpha.mov --codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le

# Transparent WebM (VP9 with Alpha)
npx.cmd remotion render src/index.ts <CompId> out/overlay_alpha.webm --codec=vp9 --image-format=png --pixel-format=yuva420p

# High-Quality Animated GIF
npx.cmd remotion render src/index.ts <CompId> out/animation.gif --codec=gif
```

### FFmpeg Production Encoding Presets

| Target Use Case | Codec & Flags | Pixel Format | Container |
| :--- | :--- | :--- | :--- |
| **Web / Social / Universal MP4** | `-c:v libx264 -preset slow -crf 18 -movflags +faststart -c:a aac -b:a 192k` | `-pix_fmt yuv420p` | `.mp4` |
| **Archival / Master Quality** | `-c:v libx264 -preset veryslow -crf 14 -c:a aac -b:a 320k` | `-pix_fmt yuv420p` | `.mp4` |
| **Alpha Channel Master (macOS/NLE)** | `-c:v prores_ks -profile:v 4444 -alpha_bits 16 -c:a pcm_s16le` | `-pix_fmt yuva444p10le` | `.mov` |
| **Two-Pass High-Quality GIF** | `fps=15,scale=800:-1:flags=lanczos,split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse` | Palette | `.gif` |

---

## 3. Gate 5: Mandatory Post-Render Verification Protocol

Every final render MUST pass both **Automated Stream Verification (`ffprobe`)** and **Visual Frame Inspection** before reporting completion.

### Step 3A: `ffprobe` Technical Audit
Run `ffprobe` on the rendered output file and verify every field against the Production Brief:

```powershell
ffprobe -v error `
  -select_streams v:0 `
  -show_entries stream=codec_name,profile,width,height,pix_fmt,r_frame_rate,avg_frame_rate,nb_frames,duration,bit_rate `
  -show_entries format=filename,format_name,duration,size,bit_rate `
  -of json "out/final.mp4"
```

**Pass Criteria Checklist:**
- [ ] File exists and `size` > 0 bytes.
- [ ] `width` and `height` exactly match the brief (e.g., `1920` and `1080`).
- [ ] `r_frame_rate` matches target FPS (e.g., `30/1` or `60/1`).
- [ ] `nb_frames` and `duration` match target length (e.g., `150` frames / `5.000000` seconds for a 5s 30fps video).
- [ ] `codec_name` is `h264` (or requested codec) and `pix_fmt` is `yuv420p` (prevents black-screen playback bugs on QuickTime, iOS, and browsers).
- [ ] If audio is expected, run `ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate,channels,duration -of json "out/final.mp4"` and verify audio `duration` matches video duration within $\pm 0.05\text{s}$.

### Step 3B: Visual Frame Extraction & Inspection
Extract a diagnostic strip of frames across the timeline from the **actual rendered `.mp4`** (not just the pre-render preview) and inspect them with the `read_file` image viewer tool:

```powershell
# Extract 5 evenly spaced frames from a 5-second video (e.g., frames 5, 35, 75, 115, 145)
ffmpeg -y -i "out/final.mp4" `
  -vf "select='eq(n\,5)+eq(n\,35)+eq(n\,75)+eq(n\,115)+eq(n\,145)'" `
  -fps_mode vfr "out/qa_frame_%02d.png"
```

Inspect each extracted `qa_frame_*.png` image using `read_file` and check for:
1. **Clipping & Safe Margins**: Are any letters descenders (`g`, `j`, `p`, `q`, `y`), ascenders, badges, or shadows clipped by container `overflow: hidden` or canvas borders?
2. **Flicker / Unstyled Frames**: Does any frame show a white flash, missing background, or sudden opacity jump?
3. **Missing Assets / Font Fallback**: Did custom fonts render properly (check letterforms), and did all images/SVGs load without broken icons?
4. **Contrast & Legibility**: Is the title text clearly legible against the background at standard viewing size?

### Step 3C: Audio Peak & Silence Audit (When Audio Is Present)
Check that audio is neither unexpectedly silent nor heavily clipping:

```powershell
ffmpeg -i "out/final.mp4" -af "volumedetect" -f null NUL
```
- Verify `max_volume` is below `0.0 dB` (ideally `-1.0 dB` to `-3.0 dB`) and `mean_volume` is reasonable (e.g., `-14 dB` to `-24 dB`, not `-91.0 dB` silence).

### Step 3D: Failure Recovery Loop & Windows/FFmpeg 9 Notes
If any check in Steps 3A–3C fails:
1. Log the exact failure (e.g., `"Frame 35 shows subtitle orphan wrap"`, `"pix_fmt was yuvj420p instead of yuv420p"`, or `"Node 22 Windows execa kill EBADF during audio stitch"`).
2. Fix the root cause in the composition code or encoding command:
   - **FFmpeg 8+/9+ Flag Note**: `-vsync vfr` is removed in FFmpeg 9+; always use `-fps_mode vfr` when extracting selected frames.
   - **Windows `EBADF` Audio Stitch & `yuv420p` Normalization**: If Remotion's internal `execa` audio stitcher throws `Error: kill EBADF` on Windows or outputs `yuvj420p` (full-range JPEG), render the video stream cleanly via `npx.cmd remotion render` and mux audio + normalize color/pixel format with FFmpeg:
     ```powershell
     ffmpeg -y -i "out/video-raw.mp4" -i "public/audio.wav" `
       -c:v libx264 -preset fast -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_range tv `
       -c:a aac -b:a 192k -ar 48000 -shortest -movflags +faststart "out/final.mp4"
     ```
3. Re-render and re-run the full verification protocol until 100% of checks pass.
