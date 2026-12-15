# Changelog

All notable changes to **`video-production-master`** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-10-22

### Added
- **`SKILL.md` Master Router**:
  - Single-engine selection matrix routing tasks cleanly between **FFmpeg/FFprobe**, **Remotion**, **HyperFrames**, and **Blender** (with mandatory user approval gate).
  - Automatic Sub-Skill Dispatcher Table mapping user intents to 24 specialized supporting skills (`remotion-*`, `hyperframes-*`, `explainer-*`, `motion-design`, `animate`, `object-separation`, `motion-broll`, `media-use`, and more).
  - Strict 5-Gate Production Workflow: Creative & Technical Brief → Frame-Indexed Storyboard → Deterministic Implementation → Low-Res Preview → Final Render & 2-Step Verification.
- **Reference Documentation (`references/`)**:
  - `references/editing-workflows.md`: Non-destructive FFmpeg trimming, stream-copy vs. frame-accurate cuts, EBU R128 loudness normalization (`loudnorm`), audio-video muxing, subtitle burn-in, and headless Blender sequence rendering.
  - `references/motion-graphics.md`: Deterministic frame-driven animation rules, Remotion `spring()` and `interpolate()` presets, kinetic typography hierarchy, staggered choreography, and audio-reactive sync.
  - `references/rendering-and-export.md`: Export profile matrix (`H.264 MP4 yuv420p`, `H.265`, `ProRes 422 HQ`, `ProRes 4444` with alpha, `VP9 WebM`), `bt709` color space configuration, and the mandatory `ffprobe` + 5-frame PNG visual inspection protocol.
- **Verified Demo Showcase (`examples/demo-frames/`)**:
  - 5 extracted verification frames (`qa_frame_01.png` through `qa_frame_05.png`) from the 5-second `1920x1080` `30fps` deterministic Remotion title composition.
- **Release Packages**:
  - `video-production-master-v1.0.0.zip`: Standalone master skill package.
  - `video-production-master-full-bundle-v1.0.0.zip`: Complete 25-skill ecosystem bundle (master skill + 24 supporting skills + verified 1080p MP4 render).
