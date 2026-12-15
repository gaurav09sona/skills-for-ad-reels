---
name: "professional-video-editing-studio"
description: "Professional video editing studio for creating, editing, and enhancing video content with advanced tools, color grading, audio synchronization, visual effects, and export profiles for all major platforms."
version: "1.0.0"
author: "JARVIS"
license: "MIT"
category: "media"
tags: ["video", "editing", "moviepy", "ffmpeg", "color-grading", "audio", "effects", "transitions"]
---

# Professional Video Editing Studio

## Overview

A comprehensive video editing pipeline for transforming raw footage into professional-quality content. Supports multi-track editing, audio synchronization, color grading, visual effects, transitions, and export profiles optimized for YouTube, social media, and broadcast.

## Capabilities

- **Multi-Track Editing**: Layer-based video and audio tracks with trim, cut, splice, and splice operations
- **Audio Synchronization**: Sync external audio with video using waveform alignment and timecode
- **Audio Processing**: Noise reduction, equalization, compression, loudness normalization
- **Color Grading**: Correct lighting, balance shadows/highlights, cinematic LUTs, saturation control
- **Visual Effects**: Stabilization, green screen/chroma key, motion graphics, particle effects
- **Transitions**: 50+ transition types with customizable duration and easing
- **Text Overlays**: Animated subtitles, titles, captions with styling and safe zone protection
- **Multi-Cam Editing**: Sync and switch between multiple camera angles
- **Stabilization**: Smooth shaky footage with advanced stabilization algorithms
- **Export Profiles**: YouTube, Vimeo, TikTok, Instagram, Facebook, broadcast formats

## Installation

```bash
# 1. Copy to skills directory
cp -r professional-video-editing-studio ~/.claude/skills/

# 2. Install Python dependencies
pip install -r professional-video-editing-studio/requirements.txt --break-system-packages

# 3. Install FFmpeg (required)
# On Ubuntu/Debian: sudo apt install ffmpeg
# On macOS: brew install ffmpeg
# On Windows: Download from ffmpeg.org and add to PATH

# 4. Verify installation
python professional-video-editing-studio/scripts/verify_install.py

# 5. Test with demo
python professional-video-editing-studio/scripts/create_demo.py --output ~/edited_video.mp4
```

## Quick Start

### Basic Edit and Export
```bash
videoclip edit \
  --input raw_footage.mp4 \
  --cutpoints 00:00:05,00:02:30,00:05:15 \
  --transition crossfade \
  --output edited_video.mp4

videoclip export \
  --preset youtube-1080p \
  --bitrate 8000k \
  --output final_video.mp4
```

### Audio Sync Workflow
```bash
videoclip sync-audio \
  --video primary_footage.mov \
  --audio external_recording.wav \
  --clap-point 00:00:15 \
  --output synced_video.mp4
```

### Color Grading Workflow
```bash
videoclip color-grade \
  --input raw_video.mp4 \
  --preset cinematic \
  --saturation 1.2 \
  --contrast 15 \
  --output graded_video.mp4
```

### Multi-Track Composition
```bash
videoclip compose \
  --background background.mp4 \
  --overlay lower_third.mp4 \
  --audio music.mp3 \
  --sfx sound_effects.wav \
  --output composite.mp4
```

### Add Subtitles
```bash
videoclip add-captions \
  --video interview.mp4 \
  --subtitles captions.srt \
  --style "professional" \
  --output subtitled.mp4
```

## CLI Commands

```
videoclip edit              Edit and trim video clips
videoclip sync-audio        Sync external audio with video
videoclip add-captions      Add subtitles/caption tracks
videoclip color-grade       Apply color correction/grading
videoclip add-transition    Insert transitions between clips
videoclip stabilize         Stabilize shaky footage
videoclip composite         Layer multiple video tracks
videoclip export            Export final video with settings
videoclip list-presets      Show available export presets
videoclip preview           Preview edit before full render
videoclip analyze           Analyze video properties/metrics
videoclip convert           Convert between formats
videoclip split             Split video into segments
videoclip merge             Merge multiple videos
videoclip thumbnail         Generate thumbnail from video
videoclip metadata          Read/edit video metadata
```

## Configuration

### config.yaml
```yaml
# Rendering defaults
defaults:
  resolution: "1920x1080"
  fps: 30
  aspect_ratio: "16:9"
  pixel_aspect: "square"

# Audio settings
audio:
  sample_rate: 48000
  channels: 2
  master_volume: 0.8
  normalize_loudness: true
  target_lufs: -14

# Export profiles
export_profiles:
  youtube-1080p:
    resolution: "1920x1080"
    bitrate: "8000k"
    fps: 30
    codec: "h264"
    preset: "medium"
    audio_bitrate: "128k"

  youtube-4k:
    resolution: "3840x2160"
    bitrate: "45000k"
    fps: 60
    codec: "h264"
    preset: "slow"
    audio_bitrate: "192k"

  tiktok:
    resolution: "1080x1920"
    bitrate: "4000k"
    fps: 30
    codec: "h264"
    audio_bitrate: "128k"

  instagram:
    resolution: "1080x1080"
    bitrate: "4000k"
    fps: 30
    codec: "h264"
    audio_bitrate: "128k"

  facebook:
    resolution: "1920x1080"
    bitrate: "8000k"
    fps: 30
    codec: "h264"
    audio_bitrate: "128k"

  vimeo-1080p:
    resolution: "1920x1080"
    bitrate: "10000k"
    fps: 30
    codec: "h264"
    preset: "quality"
    audio_bitrate: "128k"

  broadcast:
    resolution: "1920x1080"
    bitrate: "50000k"
    fps: 25
    codec: "prores"
    audio_bitrate: "256k"

# Stabilization settings
stabilization:
  method: "euclidean"  # or "subpixel"
  crop: 1.0
  skew: 1.0
  rolling_shutter: false

# Effect settings
effects:
  vignette_intensity: 0.5
  grain_intensity: 0.3
  sharpen_intensity: 0.5

# Color grading defaults
color_grade:
  contrast: 0
  saturation: 0
  highlights: 0
  shadows: 0
  temperature: 0
  tint: 0

# Watermark settings
watermark:
  enabled: false
  file: "assets/watermark.png"
  position: "bottom-right"
  opacity: 0.5
```

## Python API

```python
from videoeditor import VideoEditor, Composition, ExportProfile, Stabilization

# Initialize editor
editor = VideoEditor()

# Load and edit video
editor = VideoEditor.load("raw_footage.mp4")

# Trim the clip
trimmed = editor.trim(start=5, end=120)  # 5s to 2m

# Add transition
with_transition = editor.add_transition(trimmed, "crossfade", duration=1)

# Color grade
graded = editor.color_grade({
    "contrast": 15,
    "saturation": 1.2,
    "highlights": -0.3,
    "shadows": 0.2
})

# Add text overlay
with_text = editor.add_text("Title Here", position=(960, 1000), font_size=64, color="#ffffff")

# Export
editor.export(with_text, "output.mp4", preset="youtube-1080p")

# Multi-track composition
comp = Composition(width=1920, height=1080, fps=30)
comp.add_track("video", "main_footage.mp4", position=(0, 0))
comp.add_track("video", "lower_third.mp4", position=(50, 1000))
comp.add_audio("music.mp3", volume=0.3, fade_in=2, fade_out=5)
comp.add_audio("sfx.wav", volume=0.8, sync_point=0)
comp.render("final_composition.mp4")
```

## Effect Library

### Available Color Grading Effects

| Effect | Description | Parameters |
|--------|-------------|------------|
| Exposure | Adjust brightness | -5.0 to +5.0 |
| Contrast | Increase/decrease contrast | 0.0 to 3.0 |
| Saturation | Color intensity | 0.0 to 2.0 |
| Highlights | Brighten highlights | -100 to 100 |
| Shadows | Adjust shadows | -100 to 100 |
| Temperature | Color temperature (Kelvin) | 2000 to 10000 |
| Tint | Green-magenta shift | -100 to 100 |
| Vignette | Darkened edges | 0.0 to 1.0 |
| Sharpen | Enhance edge detail | 0.0 to 2.0 |

### Available Creative Effects

| Effect | Description | Usage |
|--------|-------------|-------|
| Film Grain | Add analog film texture | Vintage aesthetics |
| VHS | CRT monitor effect | Nostalgic style |
| Bloom | Glowing highlights | Dreamy look |
| Vignette | Darkened edges | Focus enhancement |
| Chromatic Aberration | Color fringing | Glitch effect |
| Motion Blur | Smear fast movement | Simulation |

### Chroma Key (Green Screen)
```python
# Remove green background and replace with new background
graded = editor.chroma_key(
    video="green_screen.mp4",
    color="#00ff00",  # Green to remove
    replacement="background.jpg",  # New background
    tolerance=0.1,  # Color tolerance
    edge_feather=2.0  # Edge softness
)
```

### Stabilization
```python
# Smooth shaky footage
stable = editor.stabilize(
    video="shaky_footage.mp4",
    method="euclidean",
    crop=1.0
)
```

### Particle Effects
```python
# Add particle system
with_particles = editor.add_particles(
    video="clean_video.mp4",
    particle_type="sparkles",
    position="center",
    emission_rate=20,
    lifetime=2.0,
    color="#ffd700"
)
```

## Transition Library

| Transition Type | Description | Parameters |
|----------------|-------------|------------|
| Crossfade | Classic crossfade | duration |
| Wipe | Directional wipe | direction, duration |
| Push | Push transition | direction, duration |
| Zoom | Zoom in/out | direction, duration |
| Glitch | Creative glitch effect | intensity, duration |
| Slide | Slide between clips | direction, duration |
| Fade | Simple fade | direction (in/out), duration |
| Slide-in | Slide from edge | direction, duration |
| Slide-out | Slide to edge | direction, duration |
| Morph | Morph between clips | duration |

## Template Structure

```
templates/
├── presets/
│   ├── youtube-1080p.json      # YouTube HD export preset
│   ├── youtube-4k.json          # YouTube 4K export preset
│   ├── tiktok.json            # TikTok optimization preset
│   ├── instagram.json         # Instagram Reels preset
│   ├── vimeo.json             # Vimeo high-quality preset
│   └── broadcast.json         # Broadcast standard preset
├── transitions/
│   ├── crossfade.json         # Classic crossfade
│   ├── wipe.json              # Directional wipes
│   ├── push.json              # Push transitions
│   ├── zoom.json              # Zoom transitions
│   └── glitch.json            # Creative glitch effects
├── effects/
│   ├── cinematic.json         # Film-like color grading
│   ├── vintage.json           # Retro film effect
│   ├── neon.json              # Neon glow effect
│   └── monochrome.json        # Black and white conversion
└── text_overlays/
    ├── lower_third.json       # Standard lower third
    ├── title_card.json        # Episode title card
    └── call_to_action.json    # End screen CTA
```

## Quick Start Examples

### Simple Cut and Export
```python
from videoeditor import VideoEditor

editor = VideoEditor()
clip = editor.load("raw_footage.mp4")

# Trim the clip
trimmed = editor.trim(clip, start=5, end=120)  # 5s to 2m

# Add transition
with_transition = editor.add_transition(trimmed, "crossfade", duration=1)

# Export
editor.export(with_transition, "output.mp4", preset="youtube-1080p")
```

### Professional Color Grade
```python
from videoeditor import VideoEditor

video = VideoEditor.load("raw_video.mp4")

# Apply LUT and adjustments
graded = video.color_grade({
    "lut": "cinematic_cube.cube",
    "exposure": -0.3,
    "contrast": 1.2,
    "saturation": 0.9
})

# Add film grain
final = graded.add_effect("film_grain", intensity=0.15)

VideoEditor.export(final, "color_graded.mp4")
```

### Multi-Layer Composition
```python
from videoeditor import VideoEditor, Composition, ExportProfile

# Create professional composition
comp = Composition(width=1920, height=1080, fps=30)

# Add background video
comp.add_track("background", "main_interview.mp4", position=(0, 0))

# Add lower third
comp.add_track("overlay", "lower_third.mp4", position=(50, 1000))

# Add music track
comp.add_audio("music.mp3", volume=0.3, fade_in=2, fade_out=5)

# Add SFX
comp.add_audio("sfx.wav", volume=0.8, sync_point=0)

comp.render("final_composition.mp4")
```

## Directory Structure

```
professional-video-editing-studio/
├── SKILL.md                    # This file
├── README.md                   # Installation and quick start guide
├── LICENSE.txt                 # MIT License
├── requirements.txt            # Python dependencies
├── config.yaml                 # Configuration file
├── scripts/
│   ├── __init__.py
│   ├── video_editor.py        # Core VideoEditor class
│   ├── composition.py         # Multi-track composition
│   ├── effects.py             # Color grading and effects
│   ├── transitions.py         # Transition library
│   ├── audio_sync.py          # Audio synchronization
│   ├── stabilize.py           # Footage stabilization
│   ├── chroma_key.py          # Green screen keying
│   ├── captions.py            # Subtitle/caption generation
│   ├── utils.py               # Shared utilities
│   ├── presets.py             # Export presets
│   └── validate.py            # Validation scripts
├── templates/
│   ├── presets/               # Export presets
│   ├── transitions/           # Transition definitions
│   ├── effects/               # Effect configurations
│   └── text_overlays/         # Text overlay templates
├── tests/
│   ├── test_video_editor.py
│   ├── test_composition.py
│   ├── test_effects.py
│   ├── test_transitions.py
│   ├── test_audio_sync.py
│   └── test_integration.py
├── data/
│   ├── sample_clips/          # Sample video clips for testing
│   └── reference_audios/      # Reference audio files
└── docs/
    ├── INSTALLATION.md
    ├── USAGE.md
    ├── API.md
    └── TROUBLESHOOTING.md
```

## Best Practices

### Performance Optimization

1. **Proxy Workflow**: Edit with lower-res proxies, render with full res
2. **Rendering Order**: Apply CPU-intensive effects before GPU ones
3. **Cache Management**: Clear temp files between large renders
4. **Parallel Processing**: Use multiple cores for batch exports

### Quality Guidelines

1. **Bitrate**: Use 1.5x the resolution for bitrate (1080p = 8Mbps)
2. **Codec**: H.264 for compatibility, H.265 for smaller files
3. **Frame Rate**: Match source footage or use standard (24/30/60fps)
4. **Audio**: Keep -3dB headroom, normalize peaks

### Creative Guidelines

1. **One Message per Clip**: Don't cram multiple concepts into one shot
2. **Lead with the Hook**: First 3 seconds determine retention
3. **Pacing**: Match edit pace to content energy and audience expectations
4. **Safe Zones**: Keep critical content within title-safe and action-safe zones
5. **Consistent Color**: Maintain color consistency across cuts in the same scene

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| FFmpeg not found | Install FFmpeg or use bundled version |
| Memory errors | Close other apps, use proxy workflow |
| Export fails | Check codec compatibility, increase bitrate |
| Audio sync issues | Use timecode, clap sync, or waveform matching |
| Color shifts | Check input/output color spaces, apply LUTs |
| Text cut off | Increase safe zone, reduce font size, split text |

### Debug Mode
Enable debug logging:
```bash
export VIDEOEDIT_LOG_LEVEL=DEBUG
videoclip edit --input test.mp4 --cutpoints 0,10 --output out.mp4
```

## License

MIT License - Feel free to modify and distribute.

## Known Limitations

- **Tested**: Basic editing, trimming, transitions, color grading, audio sync, export profiles
- **Untested**: Real-time preview, GPU-accelerated effects, 360° video, VR180
- **Requires**: FFmpeg installed system-wide for all encoding operations
- **Performance**: Full HD rendering takes ~1-3x realtime depending on complexity
- **Format Support**: Some codec combinations may not be supported by system FFmpeg

## Supported Formats

### Input
MP4, MOV, AVI, MKV, WEBM, ProRes, DNxHD

### Output
MP4 (H.264, H.265), MOV, AVI

### Audio
MP3, WAV, AAC, AIFF, FLAC

### Subtitles
SRT, VTT, ASS

### Codecs
H.264 (libx264), H.265 (libx265), ProRes, DNxHD, MPEG-2

---