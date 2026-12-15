---
name: ffmpeg
description: Master toolkit for processing, transcoding, editing, filtering, and converting audio and video using FFmpeg. Use when trimming video, extracting audio, burning subtitles, applying complex filtergraphs, resizing/padding aspect ratios (16:9 to 9:16), concatenating clips, creating animated GIFs, normalizing loudness (EBU R128), or automating FFmpeg via CLI and Python scripts.
---

# FFmpeg Engineering & Automation Guide

FFmpeg is the universal multimedia framework. This skill provides battle-tested commands, filtergraphs, and programmatic recipes for audio/video engineering without common pitfalls like audio pops, out-of-sync captions, or unplayable files.

---

## 🛡️ Non-Negotiable Hard Rules

1. **Always specify `-pix_fmt yuv420p` for MP4/H.264**:
   Without this, FFmpeg may output `yuv444p` or `yuv422p`, which fails to play on iOS Safari, QuickTime, Android, and many web browsers.

2. **Web Fast-Start**:
   Always include `-movflags +faststart` on MP4/MOV output. This moves the `moov` atom (metadata) to the beginning of the file, enabling instant playback before the full video downloads.

3. **Prevent Audio Pops at Cut Edges**:
   When slicing audio or video clips, abrupt waveform cuts cause audible clicks. Apply a 30ms fade-in/fade-out at segment boundaries:
   `afade=t=in:st=0:d=0.03,afade=t=out:st={duration-0.03}:d=0.03`

4. **Fast vs. Accurate Seeking**:
   - Fast seek (jumps to nearest keyframe): `ffmpeg -ss 00:01:30 -i input.mp4 ...` (place `-ss` *before* `-i`)
   - Exact frame-accurate seek: `ffmpeg -ss 00:01:30 -i input.mp4 -ss 00:00:02 ...` (combined seek) or decode first

5. **Subtitles must be the LAST filter in the filterchain**:
   If you apply overlays or transforms after burning subtitles, the overlays will occlude or distort the captions.

---

## 🎬 Core Command Recipes

### 1. Lossless Trimming (Fast Cut without Re-encoding)
```bash
ffmpeg -ss 00:00:10.000 -to 00:00:45.000 -i input.mp4 -c copy -avoid_negative_ts make_zero output.mp4
```

### 2. Studio-Grade Audio Extraction (48kHz Stereo)
Extract clean audio for Reels, sync engines, or transcription:
```bash
# 48kHz Stereo MP3 (320 kbps)
ffmpeg -i input.mp4 -vn -c:a libmp3lame -b:a 320k -ar 48000 -ac 2 output.mp3

# Lossless WAV (16-bit PCM 48kHz)
ffmpeg -i input.mp4 -vn -c:a pcm_s16le -ar 48000 -ac 2 output.wav
```

### 3. Convert 16:9 Landscape Video into 9:16 Vertical Reel (1080x1920)
Two primary approaches:

**Approach A: Centered Video with Blurred Background**
```bash
ffmpeg -i input.mp4 -filter_complex "\
[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20:5[bg]; \
[0:v]scale=1080:1920:force_original_aspect_ratio=decrease[fg]; \
[bg][fg]overlay=(W-w)/2:(H-h)/2" \
-c:v libx264 -crf 20 -preset fast -c:a copy -movflags +faststart output_vertical.mp4
```

**Approach B: Black Letterbox Padding**
```bash
ffmpeg -i input.mp4 -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black" \
-c:v libx264 -crf 20 -c:a copy -movflags +faststart output_letterbox.mp4
```

### 4. Lossless Clip Concatenation (Concat Demuxer)
When clips share the same codec, resolution, and audio parameters:

1. Create `concat.txt`:
```
file 'segment1.mp4'
file 'segment2.mp4'
file 'segment3.mp4'
```
2. Run demuxer:
```bash
ffmpeg -f concat -safe 0 -i concat.txt -c copy -movflags +faststart merged.mp4
```

### 5. Burn-in Subtitles (SRT or ASS)
```bash
# Basic SRT burn
ffmpeg -i input.mp4 -vf "subtitles=subtitles.srt:force_style='FontSize=24,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3'" \
-c:v libx264 -crf 19 -c:a copy -movflags +faststart output_subtitled.mp4
```

### 6. Professional Audio Loudness Normalization (EBU R128 / -14 LUFS)
Compliant with YouTube, Spotify, and Instagram Reels standards:
```bash
ffmpeg -i input.mp4 -af "loudnorm=I=-14:LRA=7:TP=-2.0" -c:v copy -c:a aac -b:a 192k output_normalized.mp4
```

### 7. Ultra High-Quality Animated GIF (Two-Pass Palette)
Never generate a GIF without `palettegen` (avoids severe banding and dithering):
```bash
ffmpeg -ss 00:00:02 -t 4 -i input.mp4 -filter_complex "\
[0:v]fps=15,scale=480:-1:flags=lanczos,split[s0][s1]; \
[s0]palettegen=max_colors=128[p]; \
[s1][p]paletteuse=dither=bayer:bayer_scale=3" \
output.gif
```

### 8. Frame Extraction & Thumbnail Generation
```bash
# Single high-res JPG poster frame at 00:02:15
ffmpeg -ss 00:02:15 -i input.mp4 -vframes 1 -q:v 2 poster.jpg

# Scene change detection (extracts key transition frames)
ffmpeg -i input.mp4 -vf "select='gt(scene,0.4)',scale=640:-1" -vsync vfr scene_%03d.jpg
```

---

## ⚙️ Codec, Preset & Quality Matrix

| Goal | Video Codec | Recommended Flags | Use Case |
|---|---|---|---|
| **Universal Web MP4** | `libx264` | `-crf 20 -preset slow -pix_fmt yuv420p` | Web, Instagram, YouTube, mobile |
| **High Efficiency 4K** | `libx265` | `-crf 26 -preset medium -pix_fmt yuv420p10le` | Archive, 4K streaming |
| **WebM Open Format** | `libvpx-vp9` | `-b:v 0 -crf 30 -deadline good` | Chrome, Web apps, lightweight |
| **Mastering / Editing** | `prores_ks` | `-profile:v 3 -vendor apl0` | DaVinci Resolve, Premiere Pro, Final Cut |
| **Universal Audio** | `aac` | `-b:a 192k -ar 48000` | Universal MP4 audio |
| **High-Fi Voice/Music** | `libmp3lame` | `-b:a 320k -ar 48000` | Podcast, standalone music tracks |

---

## 🐍 Python Subprocess Automation Template

```python
import subprocess
import json

def run_ffmpeg(cmd: list[str]) -> None:
    """Run an FFmpeg command safely with error capture."""
    process = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8"
    )
    if process.returncode != 0:
        raise RuntimeError(f"FFmpeg failed (code {process.returncode}):\n{process.stderr}")

def get_media_metadata(file_path: str) -> dict:
    """Probe media properties using ffprobe."""
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        file_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(res.stdout)
```
