---
name: motion-design-studio
description: Use when asked to make a short product launch / feature demo video (e.g. a 20-second 1080x1080 clip from real product screens) with a coding agent such as Claude Opus 5.5, using a code-driven Remotion pipeline plus optional open-source design, animation, 3D and export libraries.
---

# Motion Design Studio

## When to Use

Use this skill when producing short product launch videos (such as a 20-second, 1080x1080 video) using a code-driven motion engineering pipeline with an AI coding agent (e.g., Claude Opus 5.5). Reach for it to compose, iterate, tune, and render video programmatically in React—enabling copy, colors, timing, and formatting to be adjusted directly in code and re-rendered deterministically.

## Toolchain by Stage

Start with Remotion + Remotion Skills; pick only the additional modules needed. Composition lives in code; change copy/colors/timing/format and re-render.
Loop: brief -> storyboard -> assets -> layout -> animate -> add depth -> preview -> refine -> render.

| Stage | Repo | URL | Use for | Reach for it when |
| :--- | :--- | :--- | :--- | :--- |
| DESIGN+STORYBOARD | Penpot | https://github.com/penpot/penpot | layouts, reusable components | Needing layout design and reusable UI components |
| DESIGN+STORYBOARD | Excalidraw | https://github.com/excalidraw/excalidraw | sketch storyboard | Sketching visual storyboards |
| DESIGN+STORYBOARD | Fontsource | https://github.com/fontsource/fontsource | self-host fonts | Self-hosting typography and fonts |
| DESIGN+STORYBOARD | Lucide | https://github.com/lucide-icons/lucide | consistent SVG icons | Requiring consistent SVG iconography |
| ASSETS+CHARACTER | SVGO | https://github.com/svg/svgo | clean vectors | Optimizing and cleaning vector graphics |
| ASSETS+CHARACTER | sharp | https://github.com/lovell/sharp | resize/crop images | Resizing and cropping raster images |
| ASSETS+CHARACTER | Lottie-web | https://github.com/airbnb/lottie-web | play vector animations | Playing vector animations in-engine |
| ASSETS+CHARACTER | Rive Web | https://github.com/rive-app/rive-wasm | character state machines | Embedding interactive character state machines |
| TIMELINES | Motion | https://github.com/motiondivision/motion | springs, layout transitions | Implementing spring physics and layout transitions |
| TIMELINES | GSAP | https://github.com/greensock/GSAP | complex timelines | Sequencing complex programmatic animation timelines |
| TIMELINES | Anime.js | https://github.com/juliangarnier/anime | SVG/object choreography | Choreographing SVG paths and object properties |
| TIMELINES | Theatre.js | https://github.com/theatre-js/theatre | visual motion tuning | Visually tweaking and tuning motion parameters |
| 3D+POLISH | Three.js | https://github.com/mrdoob/three.js | 3D rendering | Rendering 3D scenes and geometries |
| 3D+POLISH | React Three Fiber | https://github.com/pmndrs/react-three-fiber | React wrapper for Three.js | Building declarative 3D scenes in React |
| 3D+POLISH | Drei | https://github.com/pmndrs/drei | cameras, lighting, staging helpers | Adding cameras, lighting, and scene staging helpers |
| 3D+POLISH | Postprocessing | https://github.com/pmndrs/postprocessing | bloom, color grading | Applying bloom, color grading, and post-processing |
| PRODUCTION+EXPORT | Remotion | https://github.com/remotion-dev/remotion | compose+render video in React | Primary framework; composing and rendering video in React |
| PRODUCTION+EXPORT | Remotion Skills | https://github.com/remotion-dev/skills | agent playbook, install via `npx remotion skills add` | Equipping coding agents with Remotion rules and best practices |
| PRODUCTION+EXPORT | FFmpeg | https://github.com/FFmpeg/FFmpeg | encode/package, ffprobe | Extracting frames, encoding/packaging video, stream inspection |
| PRODUCTION+EXPORT | Mediabunny | https://github.com/Vanilagy/mediabunny | browser media pipelines | Processing browser-based media pipelines |

## Setup

Environment requirements: Node.js, Claude Code, FFmpeg/FFprobe.

Initialize project:
```bash
npx create-video --yes --blank launch-video
cd launch-video
npx remotion skills add
npm run dev
```

Run the agent in a second terminal.

Directory layout:
- `public/` - Project assets and `reference.mp4`
- `BRIEF.md` - Production brief and frame specifications
- `frames/` - Extracted analysis frames
- `out/` - Rendered stills and video exports

## Workflow

### 1. Reference Analysis

Extract reference video frames at low rate, then extract consecutive frames around critical action events:
```bash
ffmpeg -i reference.mp4 -vf "fps=2,scale=960:-2" frames/ref-%04d.jpg
```

Shot as an event follows this lifecycle:
`start state -> cursor to action -> press -> reveal result -> readable hold`

Example reference timeline (@30fps):
- Frame 120: Card settled
- Frame 150: Cursor approaches
- Frame 180: Cursor at button
- Frame 195: Button press
- Frame 210: Result appears
- Frame 234: Label readable
- Frame 420: Closing transition

Note: Agent spatial estimates are approximate; verify all coordinates against extracted images.

```text
Analyze reference.mp4. Report dimensions, fps, and duration. Extract frames to frames/ref-%04d.jpg. Generate REFERENCE.md documenting timestamps and frame numbers for entrance, landing, hold, and cut; bounding boxes; movement direction, duration, scale, opacity, and overshoot; reveal order; and reading hold duration. Label all values as measured, estimated, or creative. Propose one original shot using our assets. List missing assets. Return the plan before implementing.
```

### 2. Brief

Structure `BRIEF.md` with explicit coordinate and timing specifications:
- Composition: Launch comp 1080x1080, 30fps, 600 frames total (global inclusive frame numbers).
- Layout: Explicit pixel coordinates, palette (`#101318` background, `#F5F7FA` text, `#8AD8B0` accent), 64px margin, headline box maximum 2 lines, product card rectangle, explicit layer ordering.
- Opening (frames 0–119): Headline enters frames 0–18, card enters frames 18–42 (cubic ease-out clamped), hold.
- Product (frames 120–419): Cursor path clear of text, press scale 1 -> 0.92 -> 1 at frames 192/195/201, reveal frames 210–234, hold.
- Closing (frames 420–599).
- Implementation rules: Drive values from `useCurrentFrame`, expose constants, fixed seeds, align audio click at frame 195 and hit at frame 210.
- Staged review: Build opening first, render stills at frames 0, 18, 42, 60, 119 plus preview; report status and wait for feedback. Inspect frames 120, 195, 234, 419, 420, 540, 599 later.

```text
Read BRIEF.md and Remotion guidance. Inspect public/. Summarize layout coordinates, event frame numbers, and easing curves. Flag any conflicting specs or missing inputs. Implement only the first review stage (frames 0-119). Render stills at frames 0, 18, 42, 60, 119 and a preview clip. Report changed files, visual checks, and wait for feedback before proceeding.
```

### 3. Staged Build

Implement scene by scene according to the brief:
- Drive all dynamic values from `useCurrentFrame` using `interpolate` or `spring`.
- Never use CSS transitions (they cause render flickering).
- Use deterministic, seeded random values.
- Convert all timing from seconds to frames explicitly (e.g., 0.6s = 18 frames @ 30fps).
- Keep entrance parameters co-located in the code.
- Expose layout, timing, and motion parameters as constants.

### 4. Review Stills

Render key stills to verify visual composition:
```bash
npx remotion still Launch out/opening.png --frame=60
npx remotion still Launch out/product.png --frame=240
npx remotion still Launch out/closing.png --frame=540
```

Review checks:
- Readable text?
- Result visible?
- Crops or overlapping elements?
- Adequate closing space?

Render partial transitions across boundary frames:
```bash
npx remotion render Launch out/transition.mp4 --frames=90-149 --codec=h264
```

### 5. Corrections

Format all bug reports and adjustment requests using four explicit fields:
1. Location (frame numbers and component)
2. Observed problem
3. Change required
4. What stays fixed

Priority order: Missing information and unreadable text -> timing adjustments -> detail polish.
Run independent critiques in a separate session, limiting batches to up to 5 frame-specific corrections.
Correction execution loop: defect -> one scoped edit -> affected frames -> scene boundary -> normal-speed playback.
Distinguish between scene-local and global frame numbers (e.g., local frame 30 in a sequence starting at 120 is global frame 150).

```text
Fix defect: Cursor overlaps label at global frame 210.
Location: Product scene, frames 204-210.
Observed problem: Cursor path intersects the label text at frame 210.
Change: Adjust post-press cursor path between frames 204-210 to maintain 24px clearance from label.
What stays fixed: Preserve press keyframes (192/195/201), reveal timing (210-234), card geometry, copy, and audio alignment.
Render stills at frames 195, 210, 222, and 240, plus a moving preview of frames 180-249. Report updated coordinates.
```

### 6. Sound

- Synchronize audio click directly with visible button press (e.g., frame 195).
- Synchronize visual reveal hit with visual appearance (e.g., frame 210).
- Locate hit via audio waveform and apply necessary offset.
- Maintain an audio cue list placed alongside visual timeline events.
- Keep audio elements on separate tracks.
- Check final audio balance on both headphones and phone speaker.

### 7. Export

Render final video:
```bash
npx remotion render Launch out/launch.mp4 --codec=h264
```

Inspect video properties with ffprobe:
```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,avg_frame_rate,duration -of json out/launch.mp4
```
Expected output: 1080x1080 resolution, 30/1 frame rate, ~20s duration.
Watch the rendered file at normal playback speed. Keep the final render alongside `BRIEF.md`, timing data, and audio cue list.

### 8. Longer Films

- Define incoming and outgoing states per scene.
- Maintain shared settings across scenes for fonts, palette, and spacing.
- Build one scene at a time.
- Account for transition overlap between adjacent scenes.
- Verify both scene boundaries whenever a local edit is made.
- Extract and save reusable components.

## Quality Checklist

- **Copy & Typography**: Test the longest headline; if it reaches 3 lines, stop and shorten copy, widen container, or reposition. Check real font rendering in exported frames.
- **Reproducibility**: All values driven from `useCurrentFrame` with `interpolate` or `spring`. No CSS transitions (prevents flickering). Deterministic seeded randoms. Explicit seconds-to-frames conversion (0.6s = 18f @ 30fps). Entrance parameters kept co-located.
- **Motion Purpose**: Classify motion into entrance, hold, cursor, or transition. Tune spring damping and stiffness one parameter at a time with a fixed destination.
- **Choreography**: Stagger headline to label entrance by ~0.1s. Add subtle push scale 1.00 -> 1.03 over 3s. Ensure quiet supporting motion during holds.
- **Attention Ownership**: Direct focus to button until action response, then shift to result. Cursor path must avoid crossing headline text.
- **Reading Window**: Verify legibility; 8 frames (0.27s) is too short. Read text aloud at normal speed. Inspect labels at phone display size. Apply motion blur only on entrance; ensure frame is clear by reading hold.
- **Stills & Boundaries**: Check stills at frames 60, 240, 540 for readable text, visible results, crop/overlap defects, and closing space. Verify transition boundaries via partial renders.
- **Audio & Export**: Align click audio to visible press and hit audio to visual reveal. Review on headphones and phone speaker. Confirm 1080x1080, 30fps, ~20s duration with ffprobe, and watch at normal playback speed.

## Optional Paid Launch Clip Packaging (Price Illustrative)

Offer a "Launch Clip" pilot package at an illustrative price of $150:
- Scope: One feature, approved script, one 20-second 1080x1080 MP4, one cover image, one revision round.
- Preparation: Build a sample first using owned or permitted assets; time the production job.
- Engagement: Partner with a developer with an upcoming launch; agree upfront on script, assets, deadline, payment terms, revision scope, and usage/portfolio rights.
- Delivery cadence: Send 3 review stills first, then a preview clip, then final output.
- Revisions: Require client feedback to be strictly tied to frame numbers.
- Compliance: Check Remotion licensing requirements for commercial use.

## Sources

- Repo list: @beamnxw, https://x.com/beamnxw/status/2110408774737432738 (all 20 repos verified to exist on GitHub, 2026-10-15; the one-line purposes are the thread author's, not independently tested)
- Workflow, prompts, and offer: @beamnxw X article "Motion Engineering with Opus 5.5: Build Launch Videos You Can Sell", https://x.com/beamnxw/status/2108616740846420354 (paraphrased; frame numbers, colors and coordinates are the article's worked example, not requirements)
- Remotion docs: https://www.remotion.dev/docs/ai/coding-agents
