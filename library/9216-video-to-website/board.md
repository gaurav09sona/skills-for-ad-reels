# FlowLink.us — Agent Board

> **Project**: FlowLink.us — A premium scroll-driven sales page for automation services. Video (`gear.mp4`) plays forward/backward as user scrolls. Glassmorphism overlays for readable copy. Welding animation draws "flowlink.us" in blue flame at the bottom. CTA animates up from behind the text and reverses on scroll-up.
>
> **Tech Stack**: Vanilla HTML/CSS/JS + GSAP + Lenis + Canvas frame rendering. No bundler.
> **Skill Reference**: `SKILL.md` — scroll-driven video-to-website technique
> **Project Root**: `c:\flowlink\`

---

## Full Plan

### Concept
FlowLink.us is a single-page sales site for automation consulting. The page uses a scroll-driven video background (extracted from `gear.mp4` as webp frames) with overlaid sales copy using glassmorphism panels. Content follows proven sales-page techniques: problem → agitation → solution → proof → CTA. At the bottom, "flowlink.us" is drawn letter-by-letter with a blue welding-flame SVG animation, and the CTA slides up from behind it. **All animations are fully bidirectional** — scrolling back up reverses everything including the video playback.

### Sales Copy Architecture
1. **Hero** (0-15%): Bold headline — "Automate the Friction Away" with subtle tagline. No glassmorphism here, clean text on dark.
2. **Problem Section** (15-30%): Slide-left entry. Glassmorphism card. "Your team wastes 12+ hours/week on tasks a machine should handle."
3. **Agitation Section** (30-45%): Slide-right entry. Glassmorphism card. "Every manual handoff is a revenue leak."
4. **Solution Section** (45-60%): Fade-up entry. Glassmorphism card. "FlowLink connects your tools, people, and processes — seamlessly."
5. **Proof/Stats Section** (60-72%): Stagger-up with dark overlay. Counter animations: "3x faster", "87% fewer errors", "2 weeks to deploy".
6. **Welding Reveal + CTA** (72-100%): "flowlink.us" draws via SVG stroke animation styled as blue welding flame. CTA panel rises from behind. `data-persist="true"` keeps it once fully revealed.

### Key Technical Features
- **Bidirectional scroll**: Video frames map to scroll position — scrolling up plays video in reverse naturally.
- **Glassmorphism overlay panels**: `backdrop-filter: blur(16px); background: rgba(10,10,30,0.45); border: 1px solid rgba(255,255,255,0.08);` — readable, premium, transparent enough to see video.
- **SVG welding animation**: Each letter of "flowlink.us" is an SVG path. `stroke-dasharray` + `stroke-dashoffset` animate on scroll. Blue glow via SVG filters (`feGaussianBlur` + `feFlood` with blue color). Spark particles via CSS keyframes.
- **CTA reveal**: CTA container is positioned behind the welding text via `z-index` layering. As welding completes, CTA `translateY` animates from 100% to 0. On scroll-up, it reverses back down.
- **All section animations bidirectional**: GSAP timelines use `progress()` tied to scroll position — they reverse naturally.

### File Map (for all agents)
```
c:\flowlink\
  index.html          ← Full page markup (hero, sections, welding SVG, CTA)
  css\style.css       ← All styles (tokens, glass, welding, responsive)
  js\app.js           ← All JS (preloader, canvas, scroll, welding, CTA)
  frames\             ← 300 webp frames (frame_0001.webp to frame_0300.webp)
  SKILL.md            ← Reusable skill doc for scroll-driven video sites
  .agents\workflows\  ← Workflow skills (board.md already exists)
  gear.mp4            ← Source video (1280×704, 30fps, 10s)
```

---

## Board Rules

1. **Pick a Lane**: An agent picks ONE unblocked lane with the heaviest workload available. Mark tasks `🔵 IN PROGRESS` with a timestamp when you begin.
2. **Dependencies**: A task is **blocked** if ANY task it depends on (noted in the `Depends` column) is not `✅ DONE`. Only pick unblocked tasks.
3. **One agent per lane at a time**: Do not pick tasks from a lane another agent is actively working in.
4. **Mark completion**: When a task is finished, mark it `✅ DONE` with a completion timestamp. Move to the next unblocked task in the same lane, or switch lanes.
5. **Atomic commits**: Each task completion should result in working, testable code. Don't leave partial implementations.
6. **Escalate blockers**: If you're stuck for >10 minutes on a task, add a `⚠️ BLOCKED` status with a note explaining the issue.
7. **Follow dependency order**: Numeric order is a guideline; take any task whose dependencies are complete, and do not take blocked tasks.

---

## Lane A — Infrastructure & Preloader Fixes

**Files you will edit**: `js/app.js`, `index.html`, `frames/manifest.json`, `poster.webp`
**Goal**: Make the preloader non-blocking so users see the site faster, and generate a frame manifest + poster image for fallbacks.

### Context for Agent
The preloader in `js/app.js` currently works like this:
1. Lines 56-83: `preloadFrames()` loads frames in two phases — first 10, then batches of 20.
2. Lines 515-527: `init()` does `await preloadFrames()` — this means **nothing happens** until ALL 300 frames load. The loader overlay stays visible the whole time.

The fix for **A.4** is: After phase 1 (first 10 frames), hide the loader and start the scroll systems immediately. Continue loading remaining frames in the background. The user can start scrolling right away — any frame not yet loaded will just show the nearest loaded frame.

For **A.5**: Use ffmpeg (installed at `C:\Users\wyrms\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.0.1-full_build\bin\ffmpeg`) to extract a single poster frame. Create a simple JSON manifest listing all frame filenames.

| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| A.1 | Analyze `gear.mp4` with ffprobe | ✅ DONE 17:21 | — | 1280×704, 30fps, 10s, 300 frames. |
| A.2 | Extract frames as webp | ✅ DONE 17:22 | A.1 | 300 frames extracted. |
| A.3 | Scaffold project structure | ✅ DONE 17:21 | — | Directories created. |
| A.4 | Make preloader non-blocking | ✅ DONE 17:52 | A.2, A.3 | **Edit `js/app.js`**. In `init()` (line 521): replace `await preloadFrames()` with a two-step approach: (1) await only first 10 frames, (2) hide loader and start scroll systems, (3) load remaining frames in background with `preloadFrames()` (no await). In `preloadFrames()`: split into `preloadFirstBatch()` (returns Promise, loads frames 0-9) and `preloadRemaining()` (no await needed, fires and forgets batches). |
| A.5 | Generate manifest + poster | ✅ DONE 17:52 | A.2 | Run: `ffmpeg -i gear.mp4 -vf "select=eq(n\,0),scale=1920:-1" -frames:v 1 poster.webp`. Create `frames/manifest.json` with `{"totalFrames": 300, "path": "frames/frame_", "ext": ".webp", "width": 1920}`. Add a `<noscript><img src="poster.webp">` fallback in `index.html` after the canvas. |

---

## Lane B — HTML Metadata & Fallback Contact

**Files you will edit**: `index.html`, `css/style.css`
**Goal**: Add SEO metadata and a non-animated fallback contact link.

### Context for Agent
The `index.html` currently has a basic `<title>` and `<meta name="description">` but is missing Open Graph, Twitter Card, and canonical tags. The only contact path is the CTA button at the bottom (which requires scrolling all the way down and relies on JS animations working). We need a simple fallback.

**What the `<head>` currently looks like** (lines 5-13 of `index.html`):
```html
<title>FlowLink — Automate the Friction Away</title>
<meta name="description" content="FlowLink connects your tools...">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2..." rel="stylesheet">
<link rel="stylesheet" href="css/style.css">
```

| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| B.1-B.7 | All HTML structure | ✅ DONE 17:26 | — | Full page markup complete. |
| B.8 | Metadata + fallback contact | ✅ DONE 17:52 | B.1 | **In `index.html` `<head>`**: Add `<link rel="canonical" href="https://flowlink.us/">`, `<meta property="og:title" content="FlowLink — Automate the Friction Away">`, `<meta property="og:description" content="...">`, `<meta property="og:type" content="website">`, `<meta property="og:url" content="https://flowlink.us/">`, `<meta name="twitter:card" content="summary_large_image">`, plus matching twitter title/description. **At the bottom of `index.html`** (before the `</body>` scripts): Add a `<footer>` with a simple mailto link: `<footer class="site-footer"><p>© 2026 FlowLink · <a href="mailto:hello@flowlink.us">hello@flowlink.us</a></p></footer>`. Style it in `css/style.css` with `position: relative; z-index: 10; text-align: center; padding: 24px; color: var(--text-muted); font-size: 0.8rem;`. |

---

## Lane C — CSS Fallbacks & Contrast

**Files you will edit**: `css/style.css` (add new rules at the end of the file, after the responsive section around line 310+)
**Goal**: Add fallback styles for browsers that don't support `backdrop-filter`, and ensure text contrast is sufficient over moving video.

### Context for Agent
The glassmorphism panels use `backdrop-filter: blur(20px)` (line ~193 in `style.css`). Safari needs `-webkit-backdrop-filter` (already added). But older browsers and some Android WebViews don't support it at all — the glass panel becomes nearly invisible since the background is `rgba(10,10,30,0.55)` with no blur.

The `.glass-panel` CSS is currently (around line 190-204 of `style.css`):
```css
.glass-panel {
  background: var(--glass-bg);              /* rgba(10,10,30,0.55) */
  backdrop-filter: blur(20px) saturate(1.2);
  -webkit-backdrop-filter: blur(20px) saturate(1.2);
  border: 1px solid var(--glass-border);    /* rgba(255,255,255,0.08) */
  border-radius: 20px;
  padding: clamp(28px, 3vw, 48px);
  position: relative;
  overflow: hidden;
}
```

The `.section-body` text color is `var(--text-secondary)` which is `#a0a0b0`. Over dark glass this is fine, but if the blur fails, this might not have enough contrast against brighter video frames.

| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| C.1-C.7 | All core CSS | ✅ DONE 17:27 | — | Design system complete. |
| C.8 | Glass fallback & contrast guards | ✅ DONE 17:48 | C.3 | **Add these rules at the end of `css/style.css`**: (1) Use `@supports not (backdrop-filter: blur(1px))` to detect lack of support. Inside it, set `.glass-panel { background: rgba(10, 10, 30, 0.88); }` — make it nearly opaque so text is always readable. (2) Add a text-shadow safety net to `.section-body` and `.section-heading` inside glass panels: `text-shadow: 0 1px 3px rgba(0,0,0,0.5);`. (3) Bump `.section-body` minimum contrast: change `color: var(--text-secondary)` to `color: #c8c8d4;` inside `.glass-panel .section-body` specifically. (4) Add `.glass-panel strong { color: #ffffff; }` for emphasis text. |

---

## Lane D — JavaScript Bug Fixes & Enhancements

**Files you will edit**: `js/app.js`, `css/style.css`, `index.html`
**Goal**: Fix three bugs (canvas resize, welding visibility, CTA visibility) and add two enhancements (reduced-motion, analytics).

### Context for Agent

**The three files in this project are**: `index.html`, `css/style.css`, `js/app.js`. All JS is in one file. The file is 546 lines long and organized into numbered sections (1-11) plus an `init()` function at the bottom.

**Libraries loaded via CDN** (in `index.html`):
- Lenis v1 — smooth scroll
- GSAP v3 — animation
- GSAP ScrollTrigger — scroll-linked animations

**How scroll sections work**: Each `<section class="scroll-section">` in `index.html` has `data-enter`, `data-leave`, and `data-animation` attributes. The CSS starts them hidden (`opacity: 0; pointer-events: none`). The JS `setupSections()` function (line 210) loops through all sections, reads these attributes, and creates a GSAP ScrollTrigger that adds/removes the `.visible` class based on scroll progress.

### Bug Details

**BUG D.2 — Canvas resize transform accumulation**
- **File**: `js/app.js`, function `resizeCanvas()`, lines 94-102
- **Current broken code**:
  ```js
  function resizeCanvas() {
    const dpr = window.devicePixelRatio || 1;
    canvas.width = window.innerWidth * dpr;
    canvas.height = window.innerHeight * dpr;
    canvas.style.width = window.innerWidth + "px";
    canvas.style.height = window.innerHeight + "px";
    ctx.scale(dpr, dpr);  // ← BUG: this accumulates on every resize call!
    drawFrame(currentFrame);
  }
  ```
- **Problem**: Every time the window resizes, `ctx.scale(dpr, dpr)` multiplies the existing transform. After 3 resizes at 2x DPR, the scale is 8x instead of 2x.
- **Fix**: Add `ctx.setTransform(1, 0, 0, 1, 0, 0);` BEFORE `ctx.scale(dpr, dpr);`. This resets the transform matrix to identity first. The fixed code should be:
  ```js
  ctx.setTransform(1, 0, 0, 1, 0, 0);  // reset transform
  ctx.scale(dpr, dpr);
  ```

**BUG D.6 — Welding section never becomes visible**
- **File**: `js/app.js`, function `setupSections()`, line 224
- **Current broken code**:
  ```js
  if (type === "none") return; // welding section handled separately
  ```
- **Problem**: The welding section in `index.html` has `data-animation="none"`. This `return` skips creating a ScrollTrigger for it, which means the `.visible` class is NEVER added. The CSS has `.scroll-section { opacity: 0; pointer-events: none; }` — so the welding section stays invisible and unclickable forever.
- **Fix**: Instead of `return`, add a dedicated ScrollTrigger for sections with `data-animation="none"` that just manages visibility based on `enter`/`leave`/`persist`. Something like:
  ```js
  if (type === "none") {
    // No animation timeline, just toggle visibility
    ScrollTrigger.create({
      trigger: scrollContainer,
      start: "top top",
      end: "bottom bottom",
      scrub: true,
      onUpdate: (self) => {
        const p = self.progress;
        if (p >= enter && (persist || p <= leave)) {
          section.classList.add("visible");
        } else {
          section.classList.remove("visible");
        }
      },
    });
    return;
  }
  ```

**BUG D.7 — CTA shares welding visibility issue**
- This is fixed automatically by fixing D.6 above. The CTA container is a child of the welding `.scroll-section`, so once that section gets `.visible`, the CTA becomes interactable. The existing `initCTAReveal()` function (lines 485-510) handles the CTA's `translateY` animation correctly — it just can't work when the parent is `opacity: 0`.
- **Verify**: After fixing D.6, scroll to 86-95% and confirm the CTA slides up and the "Let's Talk" button is clickable. Scrolling back up should reverse it.

| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| D.1 | Lenis smooth scroll init | ✅ DONE 17:28 | — | |
| D.2 | Canvas renderer (padded cover) | ✅ DONE 17:50 | — | Fixed: added `ctx.setTransform(1,0,0,1,0,0)` before `ctx.scale`. Transform no longer accumulates on resize. |
| D.3 | Frame-to-scroll binding | ✅ DONE 17:28 | — | |
| D.4 | Section animation system | ✅ DONE 17:28 | — | |
| D.5 | Dark overlay controller | ✅ DONE 17:28 | — | |
| D.6 | Welding SVG visibility | ✅ DONE 17:50 | D.1 | Fixed: replaced bare `return` with a ScrollTrigger that adds/removes `.visible` on the welding section at 74-100% scroll. |
| D.7 | CTA panel reveal | ✅ DONE 17:50 | D.6 | Verified: parent section now gets `.visible` at 74% scroll. `initCTAReveal()` animates CTA from `translateY(100%)` to 0 at 86-95%. Fully reversible on scroll-up. |
| D.8 | Hero circle-wipe | ✅ DONE 17:28 | — | |
| D.9 | Marquee text | ✅ DONE 17:28 | — | |
| D.10 | Counter animations | ✅ DONE 17:28 | — | |
| D.11 | Reduced-motion + No JS | ✅ DONE 17:50 | — | Implemented: JS guard at top of `init()` hides loader and returns early. CSS `@media (prefers-reduced-motion: reduce)` block makes all sections static, hides canvas, resets scroll container. `<noscript>` poster from A.5 covers no-JS. |
| D.12 | Funnel analytics events | ✅ DONE 17:50 | D.7 | Implemented: `trackEvent()` stubs to `console.log` (swap for Plausible/GA4). ScrollTrigger fires `scroll_25`, `scroll_50`, `scroll_75`, `welding_start`, `cta_visible`. CTA button click fires `cta_click`. |

---

## Lane E — Skills & Documentation

**Files you will edit**: `SKILL.md` (the existing file at `c:\flowlink\SKILL.md`, currently 383 lines)
**Goal**: Add four new optional modules to the end of `SKILL.md` documenting the new patterns we've established.

### Context for Agent
`SKILL.md` is a reusable skill document that describes how to turn a video into a scroll-driven website. It currently covers: video analysis, frame extraction, HTML structure, CSS styling, JS animation engine (Lenis, canvas, ScrollTrigger, section animations, dark overlay, marquee, counters, hero wipe).

It does NOT yet cover:
1. Glassmorphism overlays (we used them on FlowLink for readable text over video)
2. SVG welding text animation (stroke-dashoffset + blue glow filter + sparks)
3. Bidirectional scroll (the frame binding is naturally bidirectional, but this isn't documented)
4. CTA "reveal from behind" (z-index layering + translateY animation)

**Each new module should follow the same format as the existing sections**: a heading, a brief explanation, and a code recipe that can be copy-pasted into future projects. Look at the existing "Step 6" subsections (6a through 6i) for the format to follow.

**Important**: Do NOT change any existing content. Only APPEND new sections. Add them as Steps 6j, 6k, 6l, 6m or as a new "## Optional Modules" section at the end.

| # | Task | Status | Depends | Notes |
|---|------|--------|---------|-------|
| E.1 | Add glassmorphism module | ✅ DONE 17:48 | — | **Append to `SKILL.md`**. Add an "Optional Module: Glassmorphism Overlays" section. Include the CSS recipe: `background: rgba(10,10,30,0.55); backdrop-filter: blur(20px) saturate(1.2); -webkit-backdrop-filter: blur(20px) saturate(1.2); border: 1px solid rgba(255,255,255,0.08); border-radius: 20px;`. Include the `::before` highlight gradient. Note: this overrides the "No glassmorphism" rule (#4 in Premium Checklist) — explain that glassmorphism IS appropriate when text needs to be readable over a moving video background. Include the `@supports not` fallback pattern. |
| E.2 | Add welding text animation module | ✅ DONE 17:48 | — | **Append to `SKILL.md`**. Add an "Optional Module: SVG Welding Text Animation" section. Include: SVG markup with `<text>` and `<filter>` elements for blue glow (`feGaussianBlur` stdDeviation 4-8, `feFlood` color `#3b8eea`). CSS for `stroke-dasharray: 3000; stroke-dashoffset: 3000;`. JS ScrollTrigger pattern that maps scroll progress to `strokeDashoffset`. Spark particle spawning function with CSS `@keyframes spark-fly`. Note the welding enters at ~74% scroll and completes at ~88%. |
| E.3 | Add bidirectional scroll notes | ✅ DONE 17:48 | — | **Append to `SKILL.md`**. Add an "Optional Module: Bidirectional Scroll" section. Explain that the frame-to-scroll binding in Step 6d is ALREADY bidirectional — `self.progress` decreases when scrolling up, so frame index decreases, playing the video backward. No extra code needed. For section animations: use `timeline.progress(value)` instead of `play()`/`reverse()` — binding progress directly to scroll position makes them naturally reversible. For the CTA: use `translateY(100 * (1 - progress))%` and set opacity to progress — scrolling up reduces progress, which reverses the animation. |
| E.4 | Add CTA reveal pattern | ✅ DONE 17:48 | — | **Append to `SKILL.md`**. Add an "Optional Module: CTA Reveal From Behind" section. The pattern: (1) A "foreground" element (welding text, logo, etc.) with `z-index: 2`. (2) A CTA container behind it with `z-index: 1` and initial `transform: translateY(100%); opacity: 0;`. (3) A scroll-triggered animation that slides it up after the foreground animation completes. Include the JS pattern from `initCTAReveal()` and the CSS for `.cta-container`. Note the enter/complete scroll percentages (86%→95% in our case). |
| E.5 | Board skill workflow | ✅ DONE 17:21 | — | Already at `.agents/workflows/board.md`. |

---

## Execution Order

```
ALL TASKS COMPLETE ✅

Lane A: A.1 ✅  A.2 ✅  A.3 ✅  A.4 ✅  A.5 ✅
Lane B: B.1-B.7 ✅  B.8 ✅
Lane C: C.1-C.7 ✅  C.8 ✅
Lane D: D.1 ✅  D.2 ✅  D.3 ✅  D.4 ✅  D.5 ✅  D.6 ✅  D.7 ✅
         D.8 ✅  D.9 ✅  D.10 ✅  D.11 ✅  D.12 ✅
Lane E: E.1 ✅  E.2 ✅  E.3 ✅  E.4 ✅  E.5 ✅

NOTE: A silent ReferenceError was found and patched — init() was calling
`preloadFrames()` which no longer exists after A.4 split it into
`preloadFirstBatch()` + `preloadRemaining()`. Fixed in js/app.js.
```

**Critical path complete**: D.6 → D.7 → D.12 all done. Site is fully functional.
