# Motion Graphics Direction, Determinism & Scene Architecture

This reference defines the creative direction workflow, storyboard structure, and strict deterministic coding rules for **Remotion** and **HyperFrames**. Read the `motion-design` skill alongside this reference for full choreography and easing curves.

---

## 1. Template: Creative & Technical Brief

Every video job must begin by filling out this brief before writing scene code:

```markdown
### Production Brief
- **Goal**: [What single takeaway or action should the viewer have?]
- **Target Audience**: [Who is watching and in what context?]
- **Engine**: [Remotion | HyperFrames | FFmpeg-only] (Strictly ONE scene engine)
- **Specs**: [Width]x[Height] @ [FPS] fps | [Duration]s ([TotalFrames] frames)
- **Palette**:
  - Background: `#0B0F19` | Surface: `#151C2C`
  - Text Primary: `#F8FAFC` | Text Muted: `#94A3B8`
  - Accent Primary: `#38BDF8` | Accent Secondary: `#818CF8`
- **Typography**: Heading: `[Font, Weight]` | Body: `[Font, Weight]` | Mono: `[Font]`
- **Export Target**: `[MP4 H.264 yuv420p / ProRes / GIF]` -> `[Output Path]`
```

---

## 2. Template: Storyboard / Beat Sheet

Before coding components, write a frame-exact Beat Sheet:

| Beat | Time (s) | Frames (`@30fps`) | Visual & Focal Element | Motion / Physics Profile | Audio / SFX Cue |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Hook / Intro** | `0.0s – 1.5s` | `0 – 45` | Badge + Hero Title (`"..."`) | Spring scale `0.9 -> 1.0` + Y-slide `24px -> 0px`, staggered `6f` | Subtle low whoosh (`f=5`) |
| **2. Core Value / Reveal** | `1.5s – 3.8s` | `45 – 114` | Feature card / kinetic subtitle + accent line | Smooth spring (`damping: 200`), line width `0% -> 100%` | Soft UI click (`f=48`) |
| **3. Hold & Outro** | `3.8s – 5.0s` | `114 – 150` | Full lockup settles, subtle ambient glow | Hold readable state for $\ge 30$ frames; clean fade out `f=135..150` | Tail decay |

### Core Direction Principles
1. **One Focal Point Per Beat**: Viewers cannot read two moving texts simultaneously. Guide the eye sequentially.
2. **Staggered Choreography**: Offset related elements (eyebrow badge $\rightarrow$ headline $\rightarrow$ subtitle $\rightarrow$ accent bar) by `4–8` frames (`130ms–260ms`).
3. **Readable Holds**: Never animate text in and immediately animate it out. Hold key titles stationary (or with micro-drift only) for at least `1.0–1.5s` (`30–45` frames at 30fps) so the viewer can read them comfortably.
4. **Safe Margins**: Keep all typography and critical UI at least `8%–10%` inset from canvas edges (`>= 96px` horizontal, `>= 80px` vertical on `1920x1080`) to prevent edge clipping.

---

## 3. Deterministic Animation Rules in Remotion

Remotion renders frames in parallel across multiple headless browser workers and out of sequential order. Any animation tied to wall-clock time will break, jitter, or desynchronize.

### Forbidden vs. Required in Remotion

| Forbidden (Non-Deterministic) | Required (Frame-Deterministic) |
| :--- | :--- |
| CSS `transition: all 0.3s ease` | `interpolate(frame, [0, 10], [0, 1], { extrapolateRight: 'clamp' })` |
| CSS `@keyframes` / `animation:` | `spring({ frame, fps, config: { damping: 200 } })` |
| Tailwind `animate-spin`, `animate-pulse`, `transition-*` | Compute `transform` / `opacity` inline from `useCurrentFrame()` |
| `setTimeout`, `setInterval`, `requestAnimationFrame` | `<Sequence from={startFrame} durationInFrames={duration}>` |
| React Three Fiber `useFrame((state, delta) => ...)` | Read `const frame = useCurrentFrame()` directly inside the R3F component |
| `Math.random()` | `random('seed-string-' + index)` from `'remotion'` |
| Plain HTML `<img>`, `<video>`, `<audio>` | `<Img>`, `<OffthreadVideo>` (or `<Video>`), `<Audio>` from `'remotion'` |

### Standard Remotion Spring Presets

```tsx
import { spring, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';

// 1. Snappy UI / Badge Entrance (slight crisp settle, no heavy bounce)
const snappy = spring({
  frame: frame - delayFrames,
  fps,
  config: { damping: 20, stiffness: 200, mass: 0.8 },
});

// 2. Smooth Cinematic Reveal (critically damped, zero overshoot)
const smooth = spring({
  frame: frame - delayFrames,
  fps,
  config: { damping: 200, stiffness: 120, mass: 1 },
});

// 3. Playful Pop (controlled overshoot for icons/callouts)
const playful = spring({
  frame: frame - delayFrames,
  fps,
  config: { damping: 12, stiffness: 180, mass: 0.9 },
});

// Always clamp interpolations so values never overshoot outside [start, end]
const opacity = interpolate(frame, [0, 15], [0, 1], {
  extrapolateLeft: 'clamp',
  extrapolateRight: 'clamp',
});
```

### Exit Animations (Combined Enter + Exit)
Multiply or subtract an exit progress curve from the entrance spring:

```tsx
const enter = spring({ frame, fps, config: { damping: 200 } });
const exit = spring({
  frame: frame - (durationInFrames - 18),
  fps,
  config: { damping: 200 },
});
const progress = enter - exit; // 0 -> 1 -> 0
```

### Font & Asset Readiness in Remotion
- Prefer `@remotion/google-fonts` (which automatically calls `delayRender()` until font faces finish loading) or local `@font-face` loaded via `FontFace` API wrapped in `delayRender()` / `continueRender()`.
- Always use `<Img>` from `remotion` so frames wait for image decoding before screenshot capture.

---

## 4. Deterministic Rules in HyperFrames

When routing to **HyperFrames** (HTML/CSS/GSAP scenes):
1. Read `hyperframes` and `hyperframes-cli` `SKILL.md` first.
2. **Root Composition Attributes**: Every composition root must declare `data-composition-id`, `data-width`, `data-height`, `data-fps`, and `data-duration-in-frames`.
3. **Timeline Registration**: All animations (GSAP timelines, Web Animations API, or custom render callbacks) must be registered with the HyperFrames deterministic clock so `npx.cmd hyperframes capture` and `render` can seek deterministically to any frame $F$.
4. **Lint Before Capture**: Always run `npx.cmd hyperframes check` to validate composition contracts before rendering.

---

## 5. 3D & Simulation Policy

- **Three.js in Remotion (`@remotion/three`)**: Wrap scenes in `<ThreeCanvas width={width} height={height}>`. Drive all camera positions, mesh rotations, and shader uniforms (`uTime = frame / fps`) strictly from `useCurrentFrame()`. Never use `useFrame()` to mutate refs by `delta`.
- **Blender (3D / Physics / Simulations)**:
  - **Mandatory Approval Gate**: Stop and ask the user for explicit approval before invoking or installing Blender.
  - Once approved, run Blender headlessly (`blender -b scene.blend -P render_script.py -a`) and export transparent frames (`PNG` RGBA or `ProRes 4444` `.mov`) for final compositing.
