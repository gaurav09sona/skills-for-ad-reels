# ffmpeg Composition Pipeline — Reference

## The 4 core recipes

### 1. Normalize clip to 720×1280 9:16 @ 24fps

```bash
ffmpeg -y -i in.mp4 \
  -vf "scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1" \
  -r 24 -c:v libx264 -pix_fmt yuv420p -preset fast -crf 22 -an out.mp4
```

Why: Kling outputs are 716×1284 or 768×1344. Letterboxing into a fixed 720×1280 frame keeps the entire content visible AND prevents concat from failing on resolution mismatch.

### 2. Extend video by freezing the last frame (tpad)

```bash
ffmpeg -y -i in.mp4 -vf "tpad=stop_mode=clone:stop_duration=3.0" out.mp4
```

`stop_mode=clone` repeats the last frame. Use when narration audio exceeds the longest possible clip duration (Kling max 15s).

### 3. Fit audio to a target duration

**Speed up** (audio longer than video):
```bash
ffmpeg -y -i in.mp3 -af "atempo=1.27" out.wav
```

`atempo` range is 0.5–2.0. For ratios outside that, chain: `atempo=2.0,atempo=1.3` etc.

Speed-up >1.4x sounds rushed for Korean narration. Prefer extending video with tpad instead.

**Silence pad** (audio shorter than video):
```bash
ffmpeg -y -i in.mp3 -af "apad,atrim=0:5.04" out.wav
```

`apad` adds infinite silence; `atrim` cuts to the target duration. The combination produces an exact-length WAV.

**Silence prepend** (delay narration start):
```bash
ffmpeg -y -i in.mp3 -af "adelay=800|800,apad,atrim=0:5.04" out.wav
```

`adelay=800|800` prepends 800ms silence on both channels. Useful for hooks where the visual needs ~1s breathing room before the voice hits.

### 4. Concat + ASS subtitle burn-in + audio mux

```bash
# Concat videos via demuxer
cat > concat.txt <<EOF
file 'clip1.mp4'
file 'clip2.mp4'
file 'clip3.mp4'
EOF
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy concat.mp4

# Final mux with ASS subtitles burned in
ffmpeg -y \
  -i concat.mp4 \
  -i full-audio.wav \
  -vf "ass=subs.ass:fontsdir=$HOME/Library/Fonts" \
  -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 192k \
  -shortest -movflags +faststart \
  final.mp4
```

**Critical**: `fontsdir=...` is mandatory if your ASS uses Pretendard or any font not in macOS system fonts. Without it, libass falls back to a generic font and Korean text often renders as boxes.

## Common gotchas

| Symptom | Cause | Fix |
|---------|-------|-----|
| `Failed to find two consecutive MPEG audio frames` on a .mp3 | TTS API returned JSON error (rate limit), saved into the .mp3 file | `head -c 200 file.mp3` to check; retry sequentially |
| `Auto-inserting h264_mp4toannexb bitstream filter` warning during concat | Different SPS/PPS between clips | Harmless if all clips were normalized via recipe #1 |
| Concat output has SAR mismatch | `setsar=1` missing from normalization | Re-encode with `setsar=1` in vf |
| Subtitle text is squares/missing | libass can't find Pretendard | Pass `fontsdir=~/Library/Fonts` to ass filter |
| Audio drift over long video | Variable framerate after tpad | Force `-r 24` after tpad |
| `atempo` rejects value | Out of range [0.5, 2.0] | Chain `atempo=2.0,atempo=X` |

## Concat audio (vs concat demuxer for video)

Audio concat is via `filter_complex`:
```bash
ffmpeg -y -i a1.wav -i a2.wav -i a3.wav -i a4.wav \
  -filter_complex "[0:a][1:a][2:a][3:a]concat=n=4:v=0:a=1[out]" \
  -map "[out]" full-audio.wav
```

This is more robust than demuxer-concat for audio because it re-encodes and reconciles sample rates.

## Verification commands

```bash
# Check final file integrity
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name \
        -show_entries format=duration,size -of default=noprint_wrappers=1 final.mp4

# Quick visual preview (macOS)
open final.mp4
```
