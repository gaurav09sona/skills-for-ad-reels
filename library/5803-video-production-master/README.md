# 🎬 `video-production-master` — Master Video & Motion Graphics Skill for Google Antigravity

[![Release](https://img.shields.io/badge/release-v1.0.0-00e5ff?style=flat-square)](https://github.com/mikmidhun123/video-production-master/releases/tag/v1.0.0)
[![Platform](https://img.shields.io/badge/platform-Google%20Antigravity-7c4dff?style=flat-square)](https://github.com/mikmidhun123/video-production-master)
[![Engines](https://img.shields.io/badge/engines-FFmpeg%20%7C%20Remotion%20%7C%20HyperFrames%20%7C%20Blender-ff6d00?style=flat-square)](#2-single-engine-selection-matrix)
[![License: MIT](https://img.shields.io/badge/license-MIT-22c55e?style=flat-square)](./LICENSE)

**`video-production-master`** is an authoritative master router and production pipeline skill for **Google Antigravity (AGY)**. It unifies existing footage processing (**FFmpeg**), programmatic React/TypeScript video composition (**Remotion**), deterministic HTML/CSS/GSAP/SVG timeline rendering (**HyperFrames**), and 3D VFX (**Blender**) under a single deterministic, verified workflow—dispatching automatically to **24 specialized sub-skills**.

---

## ✨ Key Capabilities

- **Single-Engine Routing**: Prevents conflicting rendering pipelines by locking onto exactly **one** primary engine per project based on the task and source media.
- **Automatic Sub-Skill Dispatcher**: Automatically routes user intent to 24 specialized supporting skills (`remotion-*`, `hyperframes-*`, `explainer-*`, `motion-design`, `animate`, `object-separation`, `motion-broll`, and more).
- **100% Frame-Deterministic Motion**: Enforces frame-driven animation (`useCurrentFrame()`, `spring()`, `interpolate()`, or HyperFrames timeline scrubbing) and bans non-deterministic `setTimeout`, `requestAnimationFrame`, CSS transitions inside Remotion, and R3F `useFrame()`.
- **Non-Destructive Media Hygiene**: Guarantees original camera footage and audio recordings are never overwritten in place.
- **5-Gate Production Pipeline**: Requires a Creative & Technical Brief, Frame-Indexed Storyboard, Low-Res Preview, Production Render, and mandatory **2-Step Verification** (`ffprobe` stream inspection + visual frame extraction).

---

## 🧭 Architecture & Routing Flow

```mermaid
flowchart TD
    User["User Video / Motion Request"] --> Master["video-production-master (SKILL.md)"]
    Master --> Brief["Gate 1 & 2: Creative Brief + Frame Storyboard"]
    Brief --> Router{"Engine Selection Router"}

    Router -->|"Existing MP4/MOV/MKV/Audio\nTrim, mux, loudnorm, encode"| FFmpeg["FFmpeg / FFprobe Pipeline\n(references/editing-workflows.md)"]
    Router -->|"React/TS, data-driven templates,\ncharts, captions, SaaS video"| Remotion["Remotion Pipeline\n(remotion-best-practices + 12 sub-skills)"]
    Router -->|"HTML/CSS/GSAP/SVG scenes,\nexplainers, promo reels"| HyperFrames["HyperFrames Pipeline\n(hyperframes + explainer-* + media-use)"]
    Router -->|"True 3D modeling, physics,\nraytracing (Requires User Approval)"| Blender["Blender Headless CLI\n(references/editing-workflows.md)"]

    FFmpeg --> Preview["Gate 4: Low-Res / Short Segment Preview"]
    Remotion --> Preview
    HyperFrames --> Preview
    Blender --> Preview

    Preview --> Render["Gate 5: Final Render & 2-Step QA"]
    Render --> Verify["1. ffprobe Stream & Duration Audit\n2. 5-Frame Visual PNG Inspection"]
```

---

## 1. When to Trigger (and When NOT to Trigger)

| Trigger `video-production-master` when... | Do NOT trigger when... |
| :--- | :--- |
| Editing, trimming, concatenating, or normalizing existing video/audio footage | Building interactive websites, landing pages, or web apps (use [`creative-web-master`](https://github.com/mikmidhun123/creative-web-master)) |
| Creating motion graphics, animated title cards, lower thirds, or kinetic typography for video | Styling static HTML/CSS pages or React UI components not rendered to video |
| Building product demos, launch promos, hype reels, explainers, or talking-head B-roll | Performing general backend, database, or non-media tasks |
| Generating animated captions/subtitles or data-driven video templates in React or HTML | Editing static raster/vector images without timeline export |
| Transcoding, re-framing (`16:9` / `9:16` / `1:1`), or verifying rendered MP4/MOV/WebM outputs | — |

---

## 2. Single-Engine Selection Matrix

> [!IMPORTANT]
> **One Render Engine Per Project**: Never mix Remotion and HyperFrames in the same project directory. FFmpeg is always permitted as a pre-processing or post-processing utility alongside any engine.

| Source / Project Intent | Primary Engine | Non-Negotiable Rules |
| :--- | :--- | :--- |
| **Existing Footage** (trimming, concat, re-encoding, audio normalization, proxy generation, frame extraction) | **FFmpeg + FFprobe** | **Never touch or overwrite source files.** Always write to a dedicated output path (`out/` or `*-processed.mp4`). Read [`references/editing-workflows.md`](./references/editing-workflows.md). |
| **React / Data-Driven / Template Videos** (dynamic props, JSON-driven videos, React UI mockups, captions, maps, 3D in React) | **Remotion** | **100% frame-driven (`useCurrentFrame()`).** Never use CSS transitions/keyframes, `requestAnimationFrame`, `setTimeout`, or `@react-three/fiber`'s `useFrame()`. |
| **HTML / CSS / GSAP / SVG Scenes & Explainers** (DOM/CSS layouts, GSAP timelines, P5/Canvas/Three.js HTML scenes, launch promos) | **HyperFrames** | Follow the HyperFrames render contract (`hyperframes` skill) and validate compositions via `hyperframes-cli`. |
| **3D / Physics / Simulation / Raytracing** (procedural geometry, fluid/cloth sims, Cycles/EEVEE renders) | **Blender (Headless CLI)** | **Explicit User Approval Gate:** Never install or run Blender without asking the user first. Render to a 16-bit PNG image sequence first, then encode via FFmpeg. |

---

## 3. Automatic Sub-Skill Dispatcher Table

Once `video-production-master` is active, it inspects the user's goal and automatically loads the corresponding supporting `SKILL.md` before writing code:

| User Intent / Specific Task | Supporting Skill(s) Loaded Automatically |
| :--- | :--- |
| **Scaffold a new Remotion video project** | `remotion-create` → `remotion-best-practices` |
| **Write Remotion components, springs, sequences, or layouts** | `remotion-markup` + `motion-design` |
| **Preview a Remotion video in the browser** | `remotion-studio` |
| **Export / render a Remotion video to MP4/WebM/ProRes** | `remotion-render` + [`references/rendering-and-export.md`](./references/rendering-and-export.md) |
| **Add, transcribe, or animate word-by-word captions** | `remotion-captions` (Remotion) or `media-use` (HyperFrames) |
| **Animate interactive states, cursors, or SaaS apps in Remotion** | `remotion-interactivity` / `remotion-saas` |
| **Animate geographic maps or routes in Remotion** | `remotion-maps` |
| **Process media with Mediabunny / upgrade Remotion** | `remotion-multimedia` / `remotion-upgrade` / `remotion-docs` |
| **Build an HTML/CSS/GSAP video or check the render contract** | `hyperframes` → `hyperframes-cli` |
| **Add ready-made visual blocks (glitch, CRT, grain, charts, 3D)** | `hyperframes-registry` |
| **Create a 45–90s clean SaaS product walkthrough video** | `explainer-default` + `hyperframes` |
| **Create a 10–30s continuous-shot camera-tracking explainer** | `explainer-engaging` + `hyperframes` |
| **Create a 12–20s fast beat-locked hype reel / launch promo** | `explainer-high-energy` + `hyperframes` |
| **Generate talking-head motion-graphic B-roll from a transcript** | `motion-broll` |
| **Isolate / cut out a person, hand, or product from video (SAM 2)** | `object-separation` |
| **Source or mix music, SFX, voiceover, cutouts, or color grades** | `media-use` |
| **Port Remotion / Lottie / Three.js / Canvas scenes to HyperFrames** | `remotion-to-hyperframes` |
| **Design easing curves, spring physics, or audit existing motion** | `motion-design` + `animate` + `review-animations` / `improve-animations` |
| **Look up the exact name for a motion effect** | `animation-vocabulary` |

---

## 4. The 5-Gate Production Workflow

Every video production task follows five strict gates:

1. **Gate 1 — Creative & Technical Brief**: Establish Goal, Audience, Resolution & Aspect Ratio (`1920x1080`, `1080x1920`, `3840x2160`), Frame Rate (`30` or `60` fps), Duration (seconds + exact frame count `durationInSeconds * fps`), Color Palette (hex codes + WCAG contrast), Typography, and Export Target (`H.264 MP4 yuv420p`, `ProRes 422 HQ`, or `WebM`).
2. **Gate 2 — Frame-Indexed Storyboard**: Map every scene with exact start/end frames, visual action, kinetic typography hierarchy, transition curves, and audio cues before writing component code.
3. **Gate 3 — Deterministic Implementation**:
   - **Remotion**: Animate strictly via `frame = useCurrentFrame()`, `spring({ frame, fps, config })`, and `interpolate(frame, [in, out], [from, to], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })`.
   - **HyperFrames**: Bind all GSAP/CSS/Canvas animations to the deterministic HyperFrames timeline clock.
   - **FFmpeg**: Preserve source files; output to a new file path.
4. **Gate 4 — Low-Res Preview Before Final Render**: Render a `0.5x` scale (`960x540`) preview or a short 60–90 frame segment first to verify timing and layout before running a full-resolution encode.
5. **Gate 5 — Final Render & Mandatory 2-Step Verification**:
   - **Step 5A (`ffprobe` Audit)**: Verify video codec, pixel format (`yuv420p`), exact resolution, frame rate, frame count (`nb_frames`), and audio sample rate (`48000 Hz`).
   - **Step 5B (Visual Frame Inspection)**: Extract 3–5 representative PNG frames (`10%`, `30%`, `50%`, `75%`, `95%` duration) and visually inspect them for text clipping, safe-margin violations, flicker, or missing fonts/assets.

---

## 5. Installation Guide

### Option A: Install via Release Archive (Fastest)

1. Download **`video-production-master-v1.0.0.zip`** (standalone master skill) or **`video-production-master-full-bundle-v1.0.0.zip`** (master skill + all 24 supporting skills + verified demo video) from the [**Latest Release**](https://github.com/mikmidhun123/video-production-master/releases/tag/v1.0.0).
2. Extract into your Google Antigravity skills directory:
   - **Global installation (All Workspaces)**:
     - **Windows**: `C:\Users\<YourUser>\.gemini\antigravity\skills\video-production-master` (and optionally `C:\Users\<YourUser>\.gemini\config\skills\video-production-master`)
     - **macOS / Linux**: `~/.gemini/antigravity/skills/video-production-master`
   - **Workspace-only installation**:
     - `<your-project>/.agent/skills/video-production-master`

### Option B: Clone Directly with Git

```bash
# Global Antigravity skills directory
git clone https://github.com/mikmidhun123/video-production-master.git ~/.gemini/antigravity/skills/video-production-master

# Or inside a specific project workspace
git clone https://github.com/mikmidhun123/video-production-master.git .agent/skills/video-production-master
```

### Option C: Install the 24 Supporting Skills from Upstream Repositories

If you installed only the standalone master skill (`Option B`), you can install the 24 supporting skills from their upstream repositories (or simply extract `video-production-master-full-bundle-v1.0.0.zip`):

| Upstream Repository | Supporting Skills Installed | License |
| :--- | :--- | :--- |
| [`remotion-dev/skills`](https://github.com/remotion-dev/skills) | `remotion-best-practices`, `remotion-captions`, `remotion-create`, `remotion-docs`, `remotion-interactivity`, `remotion-maps`, `remotion-markup`, `remotion-multimedia`, `remotion-render`, `remotion-saas`, `remotion-studio`, `remotion-upgrade` | MIT (Skill docs) / Remotion License (SDK) |
| [`heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes) | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `explainer-default`, `explainer-engaging`, `explainer-high-energy`, `media-use`, `motion-broll`, `object-separation`, `remotion-to-hyperframes` | Apache-2.0 |
| [`LottieFiles/motion-design-skill`](https://github.com/LottieFiles/motion-design-skill) | `motion-design` | MIT |
| [`Barty-Bart/motion-graphics`](https://github.com/Barty-Bart/motion-graphics) | `animate`, `animation-performance`, `animation-vocabulary`, `apple-design`, `find-animation-opportunities`, `improve-animations`, `review-animations` | MIT |

---

## 6. Repository Structure

```text
video-production-master/
├── SKILL.md                           # Master router skill (<300 lines, frontmatter + dispatcher + 5 gates)
├── references/
│   ├── editing-workflows.md           # Non-destructive FFmpeg patterns, loudnorm, captions, Blender gate
│   ├── motion-graphics.md             # Deterministic springs, interpolations, typography & choreography
│   └── rendering-and-export.md        # Codec matrix (H.264/H.265/ProRes), bt709 color, 2-step QA protocol
├── examples/
│   └── demo-frames/                   # Verified 1080p 30fps QA frames extracted via FFmpeg
│       ├── qa_frame_01.png            # Frame 15 (0.5s)  — Eyebrow badge & spring reveal
│       ├── qa_frame_02.png            # Frame 45 (1.5s)  — Hero kinetic title entrance
│       ├── qa_frame_03.png            # Frame 75 (2.5s)  — Full lockup + telemetry pills
│       ├── qa_frame_04.png            # Frame 112 (3.7s) — Ambient parallax hold
│       └── qa_frame_05.png            # Frame 142 (4.7s) — Clean deterministic exit
├── CHANGELOG.md                       # Version history & release notes
├── LICENSE                            # MIT License
└── README.md                          # Complete documentation
```

---

## 7. Verified 1080p Demo Showcase

Below are the extracted verification frames from the 5-second (`150` frames @ `30fps`) `1920x1080` deterministic Remotion composition built and verified with `video-production-master`:

| Frame 15 (`0.5s`) — Spring Entrance | Frame 75 (`2.5s`) — Full Title Lockup | Frame 112 (`3.7s`) — Telemetry Hold |
| :---: | :---: | :---: |
| ![Frame 15](./examples/demo-frames/qa_frame_01.png) | ![Frame 75](./examples/demo-frames/qa_frame_03.png) | ![Frame 112](./examples/demo-frames/qa_frame_04.png) |

### Verified `ffprobe` Telemetry
- **Video Stream**: `h264 (High)`, `yuv420p`, `tv, bt709`, `1920x1080` (`16:9`), `30/1 fps`, `150` frames (`5.000000s`)
- **Audio Stream**: `aac (LC)`, `48000 Hz`, `stereo`, `5.000000s`

---

## 8. Third-Party Engine Licensing Notice

While this skill repository (`video-production-master`) is licensed under the **MIT License**, the underlying video rendering engines have their own licensing terms:

1. **Remotion (`remotion`, `@remotion/*`)**: Governed by the **Remotion License** (Non-Compete Community License). Free for individuals and for companies with **3 or fewer people** (unless building a competing video-creation product). Companies with **4 or more people** require a paid Remotion Company License (`https://remotion.pro/license`).
2. **HyperFrames (`@hyperframes/*`)**: Open-source under the **Apache License 2.0** (`Copyright 2026 HeyGen`).
3. **FFmpeg / FFprobe**: Licensed under **LGPL v2.1+ / GPL v2+** depending on build flags (`--enable-gpl`).
4. **Blender**: Open-source under **GPL v2+**.

---

## 📄 License

Released under the [MIT License](./LICENSE).
