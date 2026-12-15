# Non-Destructive Editing Workflows (FFmpeg & Media Processing)

This reference covers non-destructive editing, pre-processing, audio mixing, and subtitle workflows using `ffmpeg` and `ffprobe`.

## Core Rule: Source Files Are Sacred
- **Never overwrite input files in place.**
- Always write outputs to a dedicated build/output directory (e.g., `out/`, `build/`, `renders/`) or append a descriptive suffix (`_trimmed.mp4`, `_normalized.mp4`).
- Inspect unknown input media with `ffprobe` **before** constructing an `ffmpeg` filtergraph so you know exact dimensions, frame rate, pixel format, color space, and audio stream presence.

---

## 1. Pre-Flight Media Inspection (`ffprobe`)

Always run `ffprobe` before editing existing footage:

```powershell
ffprobe -v error -show_Format -show_streams -of json "input.mp4"
```

Key fields to check:
- **Video stream**: `codec_name`, `width`, `height`, `r_frame_rate` / `avg_frame_rate`, `pix_fmt`, `duration`, `nb_frames`.
- **Audio stream**: `codec_name`, `sample_rate`, `channels`, `duration`. (If missing, any `concat` or `acrossfade` filter expecting audio will fail unless you synthesize silence with `anullsrc`.)
- **Rotation metadata**: Check `side_data_list` for displaymatrix rotation on mobile footage before cropping or scaling.

---

## 2. Trimming & Cutting

### Frame-Accurate Re-Encode Trim (Recommended for Compositing)
Stream copy (`-c copy`) cuts only on keyframes and often leaves black frames or audio drift. For clean cuts, re-encode with `-ss` before `-i` (fast seek + accurate decode in modern FFmpeg):

```powershell
ffmpeg -y -ss 00:00:05.500 -to 00:00:15.000 -i "source.mp4" `
  -c:v libx264 -preset fast -crf 18 -pix_fmt yuv420p `
  -c:a aac -b:a 192k -movflags +faststart "out/clip_trimmed.mp4"
```

### Lossless Rough Cut (Keyframe-Aligned Only)
Use only when exact frame accuracy is not required and speed is critical:

```powershell
ffmpeg -y -ss 00:01:00 -to 00:02:30 -i "source.mp4" -c copy "out/rough_cut.mp4"
```

---

## 3. Aspect Ratio Conversion, Cropping & Scaling

Never stretch video. Either **crop to fill** or **pad with blurred background / letterbox**.

### Center Crop 16:9 (`1920x1080`) to Vertical 9:16 (`1080x1920`)
```powershell
ffmpeg -y -i "source_16x9.mp4" `
  -vf "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos,setsar=1" `
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy "out/vertical_9x16.mp4"
```

### Blurred Background Pillar/Letterbox (16:9 into 9:16 Canvas)
```powershell
ffmpeg -y -i "source_16x9.mp4" -filter_complex `
  "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=40:20,eq=brightness=-0.15[bg]; `
   [0:v]scale=1080:-2:force_original_aspect_ratio=decrease[fg]; `
   [bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1[v]" `
  -map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy "out/vertical_blurred_bg.mp4"
```

---

## 4. Concatenation & Crossfade Transitions

### Concat Demuxer (Identical Codecs, Resolution, and FPS)
Create `concat_list.txt`:
```text
file 'clip1.mp4'
file 'clip2.mp4'
```
Run:
```powershell
ffmpeg -y -f concat -safe 0 -i "concat_list.txt" -c copy "out/joined.mp4"
```

### Filter Complex Concat (Mixed Resolution / FPS Normalization)
When clips differ in resolution or frame rate, normalize every input before `concat`:

```powershell
ffmpeg -y -i "clip1.mp4" -i "clip2.mp4" -filter_complex `
  "[0:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p[v0]; `
   [1:v]scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p[v1]; `
   [0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a0]; `
   [1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a1]; `
   [v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" `
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -c:a aac -b:a 192k "out/normalized_concat.mp4"
```

### Smooth Video & Audio Crossfade (`xfade` + `acrossfade`)
For a `0.5s` crossfade starting at `4.5s` (where `clip1` is `5.0s` long):

```powershell
ffmpeg -y -i "clip1.mp4" -i "clip2.mp4" -filter_complex `
  "[0:v][1:v]xfade=transition=fade:duration=0.5:offset=4.5[v]; `
   [0:a][1:a]acrossfade=d=0.5:c1=tri:c2=tri[a]" `
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k "out/crossfade.mp4"
```

---

## 5. Audio Normalization, Mixing & Ducking

### EBU R128 Loudness Normalization (`loudnorm`)
Standard targets: `-14 LUFS` (YouTube/social/web), `-16 LUFS` (podcasts/mobile), true peak `-1.5 dBTP`:

```powershell
ffmpeg -y -i "input.mp4" `
  -af "loudnorm=I=-14:TP=-1.5:LRA=11" `
  -c:v copy -c:a aac -b:a 192k "out/loudnorm.mp4"
```

### Mixing Background Music Under Voiceover (Auto-Ducking via `sidechaincompress`)
```powershell
ffmpeg -y -i "video_with_vo.mp4" -i "music.mp3" -filter_complex `
  "[1:a]volume=0.25[bgm]; `
   [bgm][0:a]sidechaincompress=threshold=0.03:ratio=6:attack=50:release=400[ducked_bgm]; `
   [0:a][ducked_bgm]amix=inputs=2:duration=first:dropout_transition=2[a]" `
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k "out/mixed_ducked.mp4"
```

### Adding a Silent Audio Track (When Downstream Tools Require an Audio Stream)
```powershell
ffmpeg -y -i "video_only.mp4" -f lavfi -i anullsrc=channel_layout=stereo:sample_rate=48000 `
  -c:v copy -c:a aac -shortest "out/video_with_silent_audio.mp4"
```

---

## 6. Speed Ramping & Frame Rate Conversion

### Simultaneous Video + Audio Speed Change (`2x` Speed)
Video PTS scales by `1/speed` (`0.5*PTS`); audio `atempo` scales by `speed` (`2.0`):

```powershell
ffmpeg -y -i "source.mp4" -filter_complex `
  "[0:v]setpts=0.5*PTS,fps=30[v];[0:a]atempo=2.0[a]" `
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k "out/speed_2x.mp4"
```

---

## 7. Subtitles & Captions

- **Programmatic Animated Captions (Word-by-word highlight / kinetic):** Route to **Remotion** (`remotion-captions`) or **HyperFrames** (`hyperframes-registry` caption blocks).
- **Standard SRT / ASS Burn-In via FFmpeg:**
  Note on Windows paths inside FFmpeg filter strings: escape colons (`C\:/path/subs.srt`) or run from the directory using a relative path (`subtitles=subs.srt`).

```powershell
ffmpeg -y -i "source.mp4" `
  -vf "subtitles='subs.srt':force_style='FontName=Inter,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,MarginV=40'" `
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy "out/subtitled.mp4"
```

---

## 8. Preparing Footage for Remotion / HyperFrames Ingestion

High-resolution GOP-heavy files (4K HEVC, long keyframe intervals, or VFR screen recordings) cause slow seeking or frame jitter inside browser-based renderers. Pre-transcode footage to **Constant Frame Rate (CFR)** H.264 with frequent keyframes (`-g 15`) before importing into Remotion or HyperFrames:

```powershell
ffmpeg -y -i "raw_screen_recording.mov" `
  -vf "fps=30,scale=1920:-2,format=yuv420p" `
  -c:v libx264 -preset fast -crf 16 -g 15 -keyint_min 15 -sc_threshold 0 `
  -c:a aac -ar 48000 -b:a 192k "public/assets/clean_cfr_footage.mp4"
```
