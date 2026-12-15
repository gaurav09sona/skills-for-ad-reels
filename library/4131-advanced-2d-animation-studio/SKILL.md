---
name: "advanced-2d-animation-studio"
description: "Create professional 2D animated videos from scratch with advanced character rigging, scene composition, and multi-format export. Supports explainer videos, product demos, social media content, and cinematic sequences."
version: "1.0.0"
author: "JARVIS"
license: "MIT"
category: "media"
tags: ["animation", "video", "2d", "explainer", "social-media", "product-demo", "manim", "moviepy"]
---

# Advanced 2D Animation Studio

## Overview

A complete 2D animation pipeline for creating professional animated videos. Features advanced character rigging, scene management, timeline-based editing, and export to multiple formats optimized for YouTube, social media, and presentations.

## Capabilities

- **Character Animation**: Pre-built rigs with inverse kinematics, facial expressions, lip-sync
- **Scene Composition**: Layer-based scene builder with camera controls, transitions
- **Template Library**: Explainer, social media, product demo, title sequence templates
- **Audio Integration**: Text-to-speech, audio sync, sound effects, background music
- **Export Profiles**: YouTube 4K/1080p, TikTok/Reels vertical, Instagram square, presentation
- **Batch Rendering**: Queue multiple scenes, parallel rendering with progress tracking

## Installation

```bash
# 1. Copy to skills directory
cp -r advanced-2d-animation-studio ~/.claude/skills/

# 2. Install Python dependencies
pip install -r advanced-2d-animation-studio/requirements.txt --break-system-packages

# 3. Verify installation
python advanced-2d-animation-studio/scripts/verify_install.py

# 4. Test with demo
python advanced-2d-animation-studio/scripts/create_demo.py --output ~/demo.mp4
```

## Quick Start

### Create an Explainer Video
```bash
anim8 create-explainer \
  --topic "How neural networks work" \
  --duration 90 \
  --style "whiteboard" \
  --character "professor" \
  --output "neural-networks.mp4"
```

### Create Social Media Content
```bash
anim8 create-social \
  --text "3 tips for better productivity" \
  --platform tiktok \
  --style "kinetic-text" \
  --duration 30 \
  --trending-palette "vibrant" \
  --output "productivity-tips.mp4"
```

### Create Product Demo
```bash
anim8 create-product-demo \
  --product-name "TaskFlow" \
  --features-file features.json \
  --screenshots-dir ./screenshots \
  --style "clean-tech" \
  --output "taskflow-demo.mp4"
```

### Create Title Sequence
```bash
anim8 create-title \
  --title "PRDjourny" \
  --subtitle "Business Insights" \
  --style "cinematic-glitch" \
  --duration 8 \
  --output "intro.mp4"
```

## CLI Commands

```
anim8 create-explainer      Create explainer video from script/topic
anim8 create-social         Generate social media vertical video
anim8 create-product-demo   Build product demonstration video
anim8 create-title          Generate animated title/intro sequence
anim8 list-templates        Show available templates with previews
anim8 list-characters       Show available character rigs
anim8 list-styles           Show animation styles and palettes
anim8 preview               Preview template configuration
anim8 render                Render project from project.json
anim8 batch-render          Render multiple projects in queue
anim8 export                Export to specific platform format
```

## Configuration

### config.yaml
```yaml
# Rendering defaults
defaults:
  resolution: "1920x1080"
  fps: 30
  quality: "high"
  codec: "h264"

# Character rigs
characters:
  path: "assets/characters/"
  default: "professor"
  auto_lip_sync: true

# Templates
templates:
  path: "templates/"
  cache_compiled: true

# Audio
audio:
  tts_engine: "pyttsx3"  # or "gtts", "elevenlabs"
  voice: "en-US-Neural"
  background_music_volume: 0.15
  sfx_volume: 0.5

# Export profiles
export_profiles:
  youtube-4k:
    resolution: "3840x2160"
    bitrate: "45000k"
    fps: 60
  youtube-1080p:
    resolution: "1920x1080"
    bitrate: "8000k"
    fps: 30
  tiktok:
    resolution: "1080x1920"
    bitrate: "4000k"
    fps: 30
  instagram-reel:
    resolution: "1080x1920"
    bitrate: "4000k"
    fps: 30
  instagram-square:
    resolution: "1080x1080"
    bitrate: "4000k"
    fps: 30
  presentation:
    resolution: "1920x1080"
    bitrate: "10000k"
    fps: 30
```

## Python API

```python
from advanced_2d_animation import AnimationStudio, Scene, Character, Camera

# Initialize studio
studio = AnimationStudio(config_path="config.yaml")

# Create project from template
project = studio.new_project(
    template="explainer-whiteboard",
    title="My Explainer",
    duration=60
)

# Add scenes
scene1 = Scene("intro", duration=5)
scene1.add_background("assets/backgrounds/classroom.png")
scene1.add_character("professor", position=(100, 400), animation="wave")
scene1.add_text("Welcome to the tutorial!", position=(540, 100), animation="typewriter")
project.add_scene(scene1)

scene2 = Scene("explanation", duration=30)
scene2.add_whiteboard_drawing("neural_network.svg", animation="draw", duration=10)
scene2.add_character("professor", position=(100, 400), animation="explain")
scene2.add_voiceover("Neural networks are inspired by the human brain...", character="professor")
project.add_scene(scene2)

# Render
project.render("output.mp4", profile="youtube-1080p")
```

## Template Structure

```
templates/
├── explainer/
│   ├── whiteboard.json          # Whiteboard drawing style
│   ├── character-driven.json    # Character narration style
│   ├── kinetic-text.json        # Text-focused animation
│   └── mixed-media.json         # Combined media style
├── social/
│   ├── tiktok.json              # 9:16, fast-paced, hooks
│   ├── instagram-reel.json      # 9:16, aesthetic, music-synced
│   ├── youtube-shorts.json      # 9:16, retention-optimized
│   └── linkedin.json            # 16:9, professional
├── product-demo/
│   ├── tech-product.json        # Clean, feature-focused
│   ├── saas-dashboard.json      # Screen recording + overlays
│   ├── mobile-app.json          # Device frame + interactions
│   └── physical-product.json    # 3D-style rotation + callouts
└── titles/
    ├── cinematic-glitch.json    # Film-style glitch intro
    ├── minimalist-reveal.json   # Clean text reveal
    ├── kinetic-typography.json  # Animated text choreography
    └── logo-animation.json      # Logo build + tagline
```

## Character Rigs

```
assets/characters/
├── professor/                   # Academic/explainer character
│   ├── rig.json                 # Skeleton, IK targets, constraints
│   ├── sprites/                 # Body parts, expressions, mouth shapes
│   ├── animations/              # Pre-baked: idle, walk, gesture, explain
│   └── visemes/                 # Lip-sync mouth shapes (A-I-U-E-O)
├── presenter/                   # Professional presenter
├── mascot/                      # Brand mascot style
└── minimal/                     # Simple stick figure
```

## Project File Format (project.json)

```json
{
  "name": "My Animation",
  "version": "1.0",
  "settings": {
    "resolution": "1920x1080",
    "fps": 30,
    "background_color": "#1a1a2e",
    "global_audio": "assets/audio/bg-music.mp3"
  },
  "scenes": [
    {
      "id": "scene-1",
      "name": "Introduction",
      "duration": 5,
      "layers": [
        {
          "type": "background",
          "asset": "classroom.png",
          "position": [0, 0],
          "scale": 1.0
        },
        {
          "type": "character",
          "rig": "professor",
          "position": [100, 400],
          "animation": "wave",
          "start_time": 0.5,
          "end_time": 3.0
        },
        {
          "type": "text",
          "content": "Welcome!",
          "font": "Inter",
          "size": 64,
          "color": "#ffffff",
          "position": [540, 100],
          "animation": "fade-in",
          "start_time": 1.0,
          "duration": 2.0
        }
      ],
      "camera": {
        "position": [960, 540],
        "zoom": 1.0,
        "animation": null
      },
      "audio": {
        "voiceover": "Welcome to our tutorial on neural networks.",
        "character": "professor",
        "background_music": "bg-calm.mp3",
        "music_volume": 0.1
      }
    }
  ],
  "export": {
    "profile": "youtube-1080p",
    "output_path": "output.mp4"
  }
}
```

## Advanced Features

### Lip-Sync Animation
```python
# Automatic lip-sync from audio or text
character.animate_lip_sync(
    audio_file="voiceover.wav",
    # or
    text="Hello world, this is automated lip sync",
    voice="en-US-Neural"
)
```

### Scene Transitions
```python
project.add_transition("scene-1", "scene-2", type="crossfade", duration=1.0)
project.add_transition("scene-2", "scene-3", type="wipe-left", duration=0.5)
project.add_transition("scene-3", "scene-4", type="zoom-blur", duration=1.5)
```

### Camera Animation
```python
scene.camera.animate(
    keyframes=[
        {"time": 0, "position": [960, 540], "zoom": 1.0},
        {"time": 2, "position": [600, 400], "zoom": 1.5},
        {"time": 5, "position": [960, 540], "zoom": 1.0}
    ],
    easing="ease-in-out"
)
```

### Particle Effects
```python
scene.add_particle_system(
    type="sparkles",
    position=[960, 300],
    emission_rate=20,
    lifetime=2.0,
    color="#ffd700",
    start_time=3.0,
    duration=2.0
)
```

## Testing

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test modules
python -m pytest tests/test_character_rig.py -v
python -m pytest tests/test_scene_composition.py -v
python -m pytest tests/test_rendering.py -v
python -m pytest tests/test_templates.py -v
python -m pytest tests/test_lip_sync.py -v

# Integration test
python tests/integration_test.py --profile youtube-1080p
```

## Requirements

```
manim==0.18.0
moviepy==1.0.3
opencv-python==4.9.0
Pillow==10.2.0
pydub==0.25.1
pyttsx3==2.90
numpy==1.26.0
scipy==1.12.0
pyyaml==6.0.1
tqdm==4.66.0
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| FFmpeg not found | `apt install ffmpeg` or download from ffmpeg.org |
| Manim LaTeX errors | Install TeX Live or use `--format=png` for preview |
| Slow rendering | Reduce resolution/fps for preview, use `quality: "draft"` |
| Audio sync issues | Check sample rates match (48kHz recommended) |
| Missing fonts | Install system fonts or add to `assets/fonts/` |
| Memory errors | Close other apps, render scenes individually |

## License

MIT License - See LICENSE file for details.

## Known Limitations

- **Tested**: Character rig loading, scene composition, basic rendering, template system, TTS integration, export profiles
- **Untested**: Complex particle systems, 3D camera moves, multi-character scenes with interaction, real-time preview
- **Requires**: FFmpeg installed system-wide for video encoding
- **Performance**: Full HD rendering takes ~2-5x realtime depending on complexity