---
name: hyperframes-video
description: >
  Create and render video using HyperFrames ("Write HTML, Render Video").
  Triggers: /hyperframes, hyperframes, 用HTML做视频, 生成短视频, make a video with
  HyperFrames. This skill records the end-to-end workflow: init → code → preview
  → render, plus two critical macOS fixes (NODE_OPTIONS="" and Chrome path).
disable-model-invocation: true
---

# HyperFrames Video Creation & Rendering

## Quick Overview

HyperFrames = browser screenshots → FFmpeg encode. You write HTML + GSAP, it renders MP4.

## Workflow

### 1. Init project (first time only)

```bash
mkdir -p <project-dir>/renders && cd <project-dir>
```

### 2. Write index.html

Core anatomy:

```html
<div id="root"
  data-composition-id="main"
  data-start="0"
  data-duration="15"
  data-width="1080"
  data-height="1920">    <!-- 9:16 vertical -->
  <!-- your DOM elements -->
</div>

<script>
  window.__timelines = window.__timelines || {};
  const tl = gsap.timeline({ paused: true });
  // ... animate with tl.fromTo / tl.to ...
  window.__timelines["main"] = tl;
</script>
```

**Critical rules:**
- Timeline MUST be `paused: true` (HyperFrames controls playback)
- Timeline MUST register as `window.__timelines["<composition-id>"]`
- Time units are **seconds**, not milliseconds
- 9:16 vertical = `data-width="1080" data-height="1920"`
- 16:9 landscape = `data-width="1920" data-height="1080"`
- Include GSAP CDN: `<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js">`

### 3. Preview (optional, checks animation timing)

```bash
cd <project-dir>
NODE_OPTIONS="" npx --yes hyperframes@0.6.22 preview
```

Opens a local server (usually port 3002) where you can inspect the timeline.

### 4. Render to MP4

```bash
cd <project-dir>
NODE_OPTIONS="" \
  PUPPETEER_EXECUTABLE_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  npx --yes hyperframes@0.6.22 render --no-browser-gpu
```

Output: `renders/<name>_<timestamp>.mp4`

## macOS Fixes (MANDATORY)

### Fix 1: NODE_OPTIONS conflict
Environment has `--use-system-ca` which blocks Node.js. **Always** prefix with `NODE_OPTIONS=""`.

### Fix 2: Chrome Mach port permission
macOS sandbox blocks Chrome's `bootstrap_check_in`. Set `PUPPETEER_EXECUTABLE_PATH` to system Chrome path and pass `--no-browser-gpu` to force software rendering (SwiftShader).

If `--no-browser-gpu` alone fails, try without it. The renderer auto-probes; sometimes hardware mode works.

## Common Render Flags

| Flag | Effect |
|------|--------|
| `-f 30` | Frame rate (default 30) |
| `-q high` | Quality: draft / standard / high |
| `--docker` | Containerized render (requires Docker) |
| `--no-browser-gpu` | Force software GPU (SwiftShader) |
| `--format mp4` | Output format (mp4/webm/mov) |

## Design Patterns for Coherent Videos

1. **Unified visual metaphor** — one central element that persists and transforms across scenes (e.g. pipeline, flow, orbit)
2. **Continuous background motion** — particles/dots that never fully stop, creating living energy
3. **Morphing transitions** — elements transform (compress, expand, merge) rather than just fade in/out
4. **Same elements, different roles** — particles that converge for title → spread for content → re-converge for outro
5. **Directional flow** — for 9:16 vertical, use top→bottom flow. For 16:9, use left→right.

## Chinese Fonts

```html
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;700;900&display=swap" rel="stylesheet">
```
HyperFrames fetches and caches Google Fonts automatically (first render is slower, subsequent are fast).

## Known Issues

- `Math.random()` triggers lint warning — use seeded PRNG for production
- CSS `transform` conflicts with GSAP — use `xPercent` / `yPercent` instead of CSS transform for centering
- Large files (>300 lines) trigger composition_file_too_large warning — split into sub-compositions for production
