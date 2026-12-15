---
name: video-to-website
description: Turn a video into a premium scroll-driven animated website with GSAP, canvas frame rendering, and layered animation choreography.
---

# Video to Premium Scroll-Driven Website

Turn a video file into a scroll-driven animated website with **animation variety and choreography** — multiple animation types working together, not one repeated effect.

## Input

The user provides: a video file path (MP4, MOV, etc.) and optionally:
- A theme/brand name
- Desired text sections and where they appear
- Color scheme preferences
- Any specific design direction

If the user doesn't specify these, ask briefly or use sensible creative defaults.

## Premium Checklist (Non-Negotiable)

1. **Lenis smooth scroll** — native scroll feels "web page," Lenis feels "experience"
2. **4+ animation types** — never repeat the same entrance animation consecutively
3. **Staggered reveals** — label → heading → body → CTA, never all at once
4. **No glassmorphism cards** — text on clean backgrounds, hierarchy via font size/weight/color
5. **Direction variety** — sections enter from different directions (left, right, up, scale, clip)
6. **Dark overlay for stats** — 0.88-0.92 opacity, counters animate up, only time center text is OK
7. **Horizontal text marquee** — at least one oversized text element sliding on scroll (12vw+)
8. **Counter animations** — all numbers count up from 0, never appear statically
9. **Massive typography** — hero 12rem+, section headings 4rem+, marquee 10vw+
10. **CTA persists** — `data-persist="true"` keeps final section visible, never disappears
11. **Hero prominence + generous scroll** — hero gets 20%+ scroll range, 800vh+ total for 6 sections
12. **Side-aligned text ONLY** — all text in outer 40% zones (`align-left`/`align-right`), never center. Exception: stats with full dark overlay
13. **Circle-wipe hero reveal** — hero is standalone 100vh section, canvas reveals via `clip-path: circle()` as hero scrolls away
14. **Frame speed 1.8-2.2** — product animation completes by ~55% scroll. Below 1.8 feels sluggish

## Workflow

**FFmpeg and FFprobe are already installed at `C:\Users\nateh\bin\` and on PATH. Do NOT reinstall.**

### Step 1: Analyze the Video

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,duration,r_frame_rate,nb_frames -of csv=p=0 "<VIDEO_PATH>"
```

Determine resolution, duration, frame rate, total frames. Decide:
- **Target frame count**: 150-300 frames for good scroll experience
  - Short video (<10s): extract at original fps, cap at ~300
  - Medium (10-30s): extract at 10-15fps
  - Long (30s+): extract at 5-10fps
- **Output resolution**: Match aspect ratio, cap width at 1920px

### Step 2: Extract Frames

```bash
mkdir -p frames
ffmpeg -i "<VIDEO_PATH>" -vf "fps=<CALCULATED_FPS>,scale=<WIDTH>:-1" -c:v libwebp -quality 80 "frames/frame_%04d.webp"
```

After extraction, count frames: `ls frames/ | wc -l`

### Step 3: Scaffold

```
project-root/
  index.html
  css/style.css
  js/app.js
  frames/frame_0001.webp ...
```

No bundler. Vanilla HTML/CSS/JS + CDN libraries.

### Step 4: Build index.html

Required structure (in this order):

```html
<!-- 1. Loader: #loader > .loader-brand, #loader-bar, #loader-percent -->
<!-- 2. Fixed header: .site-header > nav with logo + links -->
<!-- 3. Hero: .hero-standalone (100vh, solid bg, word-split heading) -->
<!--    Contains: .section-label, .hero-heading (words in spans), .hero-tagline -->
<!--    Scroll indicator with arrow -->
<!-- 4. Canvas: .canvas-wrap > canvas#canvas (fixed, full viewport) -->
<!-- 5. Dark overlay: #dark-overlay (fixed, full viewport, pointer-events:none) -->
<!-- 6. Marquee(s): .marquee-wrap > .marquee-text (fixed, 12vw font) -->
<!-- 7. Scroll container: #scroll-container (800vh+) -->
<!--    Content sections with data-enter, data-leave, data-animation -->
<!--    Stats section with .stat-number[data-value][data-decimals] -->
<!--    CTA section with data-persist="true" -->
```

Content section example:
```html
<section class="scroll-section section-content align-left"
         data-enter="22" data-leave="38" data-animation="slide-left">
  <div class="section-inner">
    <span class="section-label">002 / Feature</span>
    <h2 class="section-heading">Feature Headline</h2>
    <p class="section-body">Description text here.</p>
  </div>
</section>
```

Stats section example:
```html
<section class="scroll-section section-stats"
         data-enter="54" data-leave="72" data-animation="stagger-up">
  <div class="stats-grid">
    <div class="stat">
      <span class="stat-number" data-value="24" data-decimals="0">0</span>
      <span class="stat-suffix">hrs</span>
      <span class="stat-label">Cold retention</span>
    </div>
  </div>
</section>
```

CDN scripts (end of body, this order):
```html
<script src="https://cdn.jsdelivr.net/npm/lenis@1/dist/lenis.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/ScrollTrigger.min.js"></script>
<script src="js/app.js"></script>
```

### Step 5: Build css/style.css

Use the **frontend-design skill** for creative, distinctive styling. Key technical patterns:

```css
:root {
  --bg-light: #f5f3f0;
  --bg-dark: #111111;
  --text-on-light: #1a1a1a;
  --text-on-dark: #f0ede8;
  --font-display: '[DISPLAY FONT]', sans-serif;
  --font-body: '[BODY FONT]', sans-serif;
}

/* Side-aligned text zones — product occupies center */
.align-left { padding-left: 5vw; padding-right: 55vw; }
.align-right { padding-left: 55vw; padding-right: 5vw; }
.align-left .section-inner,
.align-right .section-inner { max-width: 40vw; }
```

- **Hero-first layout**: Hero is standalone 100vh with solid bg. Canvas starts hidden, reveals via circle-wipe as hero scrolls away.
- **Scroll sections**: `position: absolute` within scroll container, positioned at midpoint of enter/leave range, `transform: translateY(-50%)`.
- **Mobile (<768px)**: Collapse side alignment to centered text with dark backdrop overlays. Reduce scroll height to ~550vh.
- **Text contrast**: Never use `#999` for important text on light backgrounds. Use `#666` minimum for body, `var(--text-on-light)` for headings.

### Step 6: Build js/app.js

#### 6a. Lenis Smooth Scroll (MANDATORY)

```js
const lenis = new Lenis({
  duration: 1.2,
  easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
  smoothWheel: true
});
lenis.on("scroll", ScrollTrigger.update);
gsap.ticker.add((time) => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);
```

#### 6b. Frame Preloader

Two-phase loading: load first 10 frames immediately (fast first paint), then load remaining frames in background. Show progress bar during load. Hide loader only after all frames are ready.

#### 6c. Canvas Renderer — Padded Cover Mode

```js
const IMAGE_SCALE = 0.85; // 0.82-0.90 sweet spot
function drawFrame(index) {
  const img = frames[index];
  if (!img) return;
  const cw = canvas.width, ch = canvas.height;
  const iw = img.naturalWidth, ih = img.naturalHeight;
  const scale = Math.max(cw / iw, ch / ih) * IMAGE_SCALE;
  const dw = iw * scale, dh = ih * scale;
  const dx = (cw - dw) / 2, dy = (ch - dh) / 2;
  ctx.fillStyle = bgColor; // sampled from frame corners
  ctx.fillRect(0, 0, cw, ch);
  ctx.drawImage(img, dx, dy, dw, dh);
}
```

- Auto-sample background color from frame edge pixels with `sampleBgColor()` every ~20 frames
- Fill canvas with sampled color BEFORE drawing (fills the thin padded border seamlessly)
- Apply devicePixelRatio scaling for crisp rendering
- Optional: edge feathering gradients for smoother blend (camera project uses this)

#### 6d. Frame-to-Scroll Binding

```js
const FRAME_SPEED = 2.0; // 1.8-2.2, higher = product animation finishes earlier
ScrollTrigger.create({
  trigger: scrollContainer,
  start: "top top",
  end: "bottom bottom",
  scrub: true,
  onUpdate: (self) => {
    const accelerated = Math.min(self.progress * FRAME_SPEED, 1);
    const index = Math.min(Math.floor(accelerated * FRAME_COUNT), FRAME_COUNT - 1);
    if (index !== currentFrame) {
      currentFrame = index;
      requestAnimationFrame(() => drawFrame(currentFrame));
    }
  }
});
```

#### 6e. Section Animation System

Each section reads `data-animation` and gets a different entrance. Sections with `data-persist="true"` stay visible once animated in. Position sections absolutely at the midpoint of their enter/leave range with `translateY(-50%)`.

```js
function setupSectionAnimation(section) {
  const type = section.dataset.animation;
  const persist = section.dataset.persist === "true";
  const enter = parseFloat(section.dataset.enter) / 100;
  const leave = parseFloat(section.dataset.leave) / 100;
  const children = section.querySelectorAll(
    ".section-label, .section-heading, .section-body, .section-note, .cta-button, .stat"
  );

  const tl = gsap.timeline({ paused: true });

  switch (type) {
    case "fade-up":
      tl.from(children, { y: 50, opacity: 0, stagger: 0.12, duration: 0.9, ease: "power3.out" });
      break;
    case "slide-left":
      tl.from(children, { x: -80, opacity: 0, stagger: 0.14, duration: 0.9, ease: "power3.out" });
      break;
    case "slide-right":
      tl.from(children, { x: 80, opacity: 0, stagger: 0.14, duration: 0.9, ease: "power3.out" });
      break;
    case "scale-up":
      tl.from(children, { scale: 0.85, opacity: 0, stagger: 0.12, duration: 1.0, ease: "power2.out" });
      break;
    case "rotate-in":
      tl.from(children, { y: 40, rotation: 3, opacity: 0, stagger: 0.1, duration: 0.9, ease: "power3.out" });
      break;
    case "stagger-up":
      tl.from(children, { y: 60, opacity: 0, stagger: 0.15, duration: 0.8, ease: "power3.out" });
      break;
    case "clip-reveal":
      tl.from(children, { clipPath: "inset(100% 0 0 0)", opacity: 0, stagger: 0.15, duration: 1.2, ease: "power4.inOut" });
      break;
  }

  // Play/reverse based on scroll position via ScrollTrigger onUpdate
  // If persist is true, never reverse when scrolling past the leave point
}
```

#### 6f. Counter Animations

```js
document.querySelectorAll(".stat-number").forEach(el => {
  const target = parseFloat(el.dataset.value);
  const decimals = parseInt(el.dataset.decimals || "0");
  gsap.from(el, {
    textContent: 0,
    duration: 2,
    ease: "power1.out",
    snap: { textContent: decimals === 0 ? 1 : 0.01 },
    scrollTrigger: { trigger: el.closest(".scroll-section"), start: "top 70%", toggleActions: "play none none reverse" }
  });
});
```

#### 6g. Horizontal Text Marquee

```js
document.querySelectorAll(".marquee-wrap").forEach(el => {
  const speed = parseFloat(el.dataset.scrollSpeed) || -25;
  gsap.to(el.querySelector(".marquee-text"), {
    xPercent: speed,
    ease: "none",
    scrollTrigger: { trigger: scrollContainer, start: "top top", end: "bottom bottom", scrub: true }
  });
  // Fade marquee in/out based on scroll range using opacity transitions
});
```

#### 6h. Dark Overlay

```js
function initDarkOverlay(enter, leave) {
  const overlay = document.getElementById("dark-overlay");
  const fadeRange = 0.04;
  ScrollTrigger.create({
    trigger: scrollContainer,
    start: "top top",
    end: "bottom bottom",
    scrub: true,
    onUpdate: (self) => {
      const p = self.progress;
      let opacity = 0;
      if (p >= enter - fadeRange && p <= enter) opacity = (p - (enter - fadeRange)) / fadeRange;
      else if (p > enter && p < leave) opacity = 0.9;
      else if (p >= leave && p <= leave + fadeRange) opacity = 0.9 * (1 - (p - leave) / fadeRange);
      overlay.style.opacity = opacity;
    }
  });
}
```

#### 6i. Circle-Wipe Hero Reveal

```js
function initHeroTransition() {
  ScrollTrigger.create({
    trigger: scrollContainer,
    start: "top top",
    end: "bottom bottom",
    scrub: true,
    onUpdate: (self) => {
      const p = self.progress;
      // Hero fades out as scroll begins
      heroSection.style.opacity = Math.max(0, 1 - p * 15);
      // Canvas reveals via expanding circle clip-path
      const wipeProgress = Math.min(1, Math.max(0, (p - 0.01) / 0.06));
      const radius = wipeProgress * 75; // 0% to 75% of viewport
      canvasWrap.style.clipPath = `circle(${radius}% at 50% 50%)`;
    }
  });
}
```

### Step 7: Test

1. Serve locally: `npx serve .` (or `python -m http.server 8000`)
2. Scroll through fully — verify each section has a DIFFERENT animation type
3. Confirm: smooth scroll, frame playback, staggered reveals, marquee slides, counters count up, dark overlay fades, CTA persists at end

## Animation Types Quick Reference

| Type | Initial State | Animate To | Duration |
|------|--------------|-----------|----------|
| `fade-up` | y:50, opacity:0 | y:0, opacity:1 | 0.9s |
| `slide-left` | x:-80, opacity:0 | x:0, opacity:1 | 0.9s |
| `slide-right` | x:80, opacity:0 | x:0, opacity:1 | 0.9s |
| `scale-up` | scale:0.85, opacity:0 | scale:1, opacity:1 | 1.0s |
| `rotate-in` | y:40, rotation:3, opacity:0 | y:0, rotation:0, opacity:1 | 0.9s |
| `stagger-up` | y:60, opacity:0 | y:0, opacity:1 | 0.8s |
| `clip-reveal` | clipPath:inset(100% 0 0 0) | clipPath:inset(0% 0 0 0) | 1.2s |

All types use stagger (0.1-0.15s) and ease `power3.out` (except scale-up: `power2.out`, clip-reveal: `power4.inOut`).

## Anti-Patterns

- **Cycling feature cards in a pinned section** — each card gets too little scroll time. Give each feature its own scroll-triggered section (8-10% range) with its own animation type
- **Pure cover mode** (`Math.max` at 1.0) — product clips into header. Use `IMAGE_SCALE` 0.82-0.90
- **Pure contain mode** (`Math.min`) — leaves visible border that doesn't match page bg
- **FRAME_SPEED < 1.8** — product animation feels sluggish, use 1.8-2.2
- **Hero < 20% scroll range** — first impression needs breathing room
- **Same animation for consecutive sections** — never repeat the same entrance type back-to-back
- **Wide centered grids over canvas** — redesign as vertical lists in the 40% side zone
- **Scroll height < 800vh** for 6 sections — everything feels rushed

## Clip-Path Variations

- Circle reveal: `circle(0% at 50% 50%)` → `circle(75% at 50% 50%)`
- Wipe from left: `inset(0 100% 0 0)` → `inset(0 0% 0 0)`
- Wipe from bottom: `inset(100% 0 0 0)` → `inset(0% 0 0 0)`
- Custom polygon: `polygon(50% 0%, 50% 0%, 50% 100%, 50% 100%)` → `polygon(0% 0%, 100% 0%, 100% 100%, 0% 100%)`

## Troubleshooting

- **Frames not loading**: Must serve via HTTP, not `file://`
- **Choppy scrolling**: Increase `scrub` value, reduce frame count
- **White flashes**: Ensure all frames loaded before hiding loader
- **Blurry canvas**: Apply `devicePixelRatio` scaling to canvas dimensions
- **Lenis conflicts**: Ensure `lenis.on("scroll", ScrollTrigger.update)` is connected
- **Counters not animating**: Verify `data-value` attribute exists and snap settings match decimal places
- **Memory issues on mobile**: Reduce frames to <150, resize to 1280px wide

---

## Optional Modules

The following modules document patterns that extend the base skill. Each is self-contained and opt-in — use them when the project calls for it.

---

### Optional Module: Glassmorphism Overlays

> **When to use**: When copy sections need to overlay a moving video background and remain readable. This intentionally overrides Premium Checklist rule #4 ("No glassmorphism cards") — glassmorphism IS appropriate here because the alternating opacity allows the video to remain visible while guaranteeing text contrast.

#### CSS Recipe

```css
/* Core glass panel */
.glass-panel {
  background: rgba(10, 10, 30, 0.55);
  backdrop-filter: blur(20px) saturate(1.2);
  -webkit-backdrop-filter: blur(20px) saturate(1.2);
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 20px;
  padding: clamp(28px, 3vw, 48px);
  position: relative;
  overflow: hidden;
}

/* Top-edge highlight gradient — gives the panel depth */
.glass-panel::before {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: inherit;
  background: linear-gradient(
    135deg,
    rgba(255, 255, 255, 0.06) 0%,
    transparent 60%
  );
  pointer-events: none;
}

/* Text contrast guards inside glass */
.glass-panel .section-body {
  color: #c8c8d4; /* brighter than --text-secondary for contrast over video */
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.5);
}
.glass-panel .section-heading {
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.5);
}
.glass-panel strong {
  color: #ffffff;
}
```

#### Fallback for Browsers Without `backdrop-filter`

Some older Android WebViews and non-Chromium browsers don't support `backdrop-filter`. Without blur the panel's `rgba(10,10,30,0.55)` background is semi-transparent over the video — potentially unreadable. Fix by making it nearly opaque when the feature isn't available:

```css
@supports not (backdrop-filter: blur(1px)) {
  .glass-panel {
    background: rgba(10, 10, 30, 0.88);
  }
}
```

#### Usage Pattern

Wrap any copy section's inner content with `.glass-panel`. The `.scroll-section` itself should remain full-viewport so alignment classes (`.align-left` / `.align-right`) still work. Only the inner text card gets the glass treatment.

```html
<section class="scroll-section section-content align-left"
         data-enter="22" data-leave="38" data-animation="slide-left">
  <div class="section-inner glass-panel">
    <span class="section-label">002 / Problem</span>
    <h2 class="section-heading">Headline here.</h2>
    <p class="section-body">Body copy with <strong>emphasis</strong>.</p>
  </div>
</section>
```

---

### Optional Module: SVG Welding Text Animation

> **When to use**: For a dramatic final-reveal of a brand name or URL at the bottom of the page. The text appears to be drawn with a blue welding flame — stroke fills in from left to right while glowing sparks fly off. Enters at ~74% scroll, completes at ~88%.

#### SVG Markup

```html
<svg class="welding-svg" viewBox="0 0 1000 200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <!-- Blue glow filter -->
    <filter id="weld-glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="4" result="blur" />
      <feFlood flood-color="#3b8eea" flood-opacity="0.8" result="color" />
      <feComposite in="color" in2="blur" operator="in" result="glow" />
      <feGaussianBlur in="glow" stdDeviation="8" result="outerGlow" />
      <feMerge>
        <feMergeNode in="outerGlow" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <!-- One <text> element per word/brand — use SVG text or individual path elements -->
  <text class="weld-text"
        x="50%" y="60%"
        text-anchor="middle"
        dominant-baseline="middle"
        filter="url(#weld-glow)">
    flowlink.us
  </text>
</svg>
```

#### CSS

```css
.welding-svg {
  width: 100%;
  max-width: 900px;
  display: block;
  margin: 0 auto;
}

.weld-text {
  font-family: var(--font-display);
  font-size: 96px;
  font-weight: 700;
  fill: none;
  stroke: #3b8eea;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
  /* Set these to the actual path length of your text — measure with JS or use a generous value */
  stroke-dasharray: 3000;
  stroke-dashoffset: 3000;
  letter-spacing: -2px;
}
```

#### JS — Scroll-Driven Stroke Animation

```js
function initWeldingAnimation() {
  const weldText = document.querySelector(".weld-text");
  if (!weldText) return;

  // Measure actual path length at runtime for accuracy
  const totalLength = weldText.getTotalLength?.() ?? 3000;
  weldText.style.strokeDasharray = totalLength;
  weldText.style.strokeDashoffset = totalLength;

  // Welding enters at 74% scroll, completes at 88%
  const ENTER = 0.74;
  const COMPLETE = 0.88;

  ScrollTrigger.create({
    trigger: scrollContainer,
    start: "top top",
    end: "bottom bottom",
    scrub: true,
    onUpdate: (self) => {
      const p = self.progress;
      const weldProgress = Math.min(1, Math.max(0, (p - ENTER) / (COMPLETE - ENTER)));
      weldText.style.strokeDashoffset = totalLength * (1 - weldProgress);

      // Spawn sparks at the tip of the drawn stroke
      if (weldProgress > 0 && weldProgress < 1 && Math.random() < 0.3) {
        spawnSpark(weldProgress);
      }
    }
  });
}
```

#### Spark Particles

```js
function spawnSpark(progress) {
  const container = document.querySelector(".welding-section");
  if (!container) return;
  const spark = document.createElement("div");
  spark.className = "spark";
  // Rough horizontal position based on progress
  spark.style.left = `${10 + progress * 80}%`;
  spark.style.top = "50%";
  container.appendChild(spark);
  spark.addEventListener("animationend", () => spark.remove());
}
```

```css
.spark {
  position: absolute;
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #3b8eea;
  box-shadow: 0 0 6px 2px rgba(59, 142, 234, 0.8);
  pointer-events: none;
  animation: spark-fly 0.6s ease-out forwards;
}

@keyframes spark-fly {
  0%   { transform: translate(0, 0) scale(1); opacity: 1; }
  100% { transform: translate(var(--sx, 20px), var(--sy, -40px)) scale(0); opacity: 0; }
}
```

> **Tip**: Set `--sx` and `--sy` as randomised inline CSS custom properties before appending the spark element for varied trajectories.

---

### Optional Module: Bidirectional Scroll

> **When to use**: When you want all animations to reverse naturally as the user scrolls back up — including video playback, section reveals, and the CTA. This requires no separate "reverse" logic if done correctly from the start.

#### Video Playback is Already Bidirectional

The frame-to-scroll binding in **Step 6d** is inherently reversible. `self.progress` from ScrollTrigger is a `[0, 1]` value that increases scrolling down and **decreases scrolling up**. Because the frame index is derived directly from `self.progress`, the video plays backward when scrolling up — no additional code needed.

```js
// This is already bidirectional — progress falls as user scrolls up
onUpdate: (self) => {
  const index = Math.floor(self.progress * FRAME_SPEED * FRAME_COUNT);
  drawFrame(Math.min(Math.max(index, 0), FRAME_COUNT - 1));
}
```

#### Section Animations — Use `timeline.progress()` Not `play()`/`reverse()`

The default `play()` / `reverse()` pattern is NOT reliably bidirectional on scrub-based triggers. Instead, bind the GSAP timeline progress **directly** to the scroll progress value:

```js
ScrollTrigger.create({
  trigger: scrollContainer,
  start: "top top",
  end: "bottom bottom",
  scrub: true,
  onUpdate: (self) => {
    const p = self.progress;
    // Map scroll range [enter, leave] to timeline progress [0, 1]
    const normalized = Math.min(1, Math.max(0, (p - enter) / (leave - enter)));
    tl.progress(normalized); // ← scroll up = normalized decreases = animation reverses
  }
});
```

This works for any GSAP timeline — fade-up, slide-left, stagger-up, etc. The animation state is always exactly in sync with scroll position in both directions.

#### CTA Bidirectionality

The CTA uses a simple `translateY` driven by progress. As scroll decreases the CTA slides back down:

```js
onUpdate: (self) => {
  const p = self.progress;
  const ctaProgress = Math.min(1, Math.max(0, (p - CTA_ENTER) / (CTA_COMPLETE - CTA_ENTER)));
  ctaContainer.style.transform = `translateY(${100 * (1 - ctaProgress)}%)`;
  ctaContainer.style.opacity = ctaProgress;
}
```

Scrolling back up will naturally reduce `ctaProgress` → the CTA slides back behind the welding text.

#### Summary of Bidirectional Patterns

| Element | Pattern | Reverses on scroll-up? |
|---------|---------|------------------------|
| Video frames | `progress * FRAME_SPEED * FRAME_COUNT` | ✅ Automatically |
| Section animations | `tl.progress(normalized)` | ✅ Automatically |
| Dark overlay opacity | `opacity = f(progress)` | ✅ Automatically |
| CTA translateY | `translateY(100 * (1 - progress)%)` | ✅ Automatically |
| SVG stroke dashoffset | `dashoffset = length * (1 - weldProgress)` | ✅ Automatically |

---

### Optional Module: CTA Reveal From Behind

> **When to use**: When you want a call-to-action to appear to slide up from *behind* a foreground element (such as the welding text or a logo) after it finishes rendering. This creates a dramatic "here's what to do next" payoff moment at the bottom of the page.

#### The Z-Index Stack

```
z-index: 2  ← .welding-section  (foreground: SVG text, sparks)
z-index: 1  ← .cta-container    (behind: slides up into view)
```

The CTA is visually hidden *below* the welding text until the scroll animation moves it up. Once fully revealed it stays visible (`data-persist="true"`).

#### HTML Structure

```html
<section class="scroll-section welding-section" data-animation="none"
         data-enter="72" data-leave="100" data-persist="true">
  <!-- Foreground: welding SVG lives here -->
  <div class="welding-wrap">
    <svg class="welding-svg">...</svg>
    <div class="spark-container"></div>
  </div>

  <!-- Background layer: CTA slides up from behind -->
  <div class="cta-container">
    <p class="cta-eyebrow">Ready to automate?</p>
    <h2 class="cta-heading">Let's Talk</h2>
    <a href="mailto:hello@flowlink.us" class="cta-button">Get in Touch</a>
  </div>
</section>
```

#### CSS

```css
/* Foreground welding layer */
.welding-section {
  position: fixed;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 2;
}

.welding-wrap {
  position: relative;
  z-index: 2;
  width: 100%;
  text-align: center;
}

/* CTA sits behind the welding text */
.cta-container {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  z-index: 1;
  padding: 48px clamp(20px, 5vw, 80px);
  text-align: center;
  /* Initial hidden state — JS drives this */
  transform: translateY(100%);
  opacity: 0;
  /* Hardware-accelerate the transform */
  will-change: transform, opacity;
}

.cta-button {
  display: inline-block;
  padding: 18px 48px;
  background: var(--accent);
  color: #fff;
  border-radius: 50px;
  font-weight: 700;
  font-size: 1.1rem;
  text-decoration: none;
  letter-spacing: 0.04em;
  transition: transform 0.2s, box-shadow 0.2s;
}
.cta-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 12px 40px rgba(var(--accent-rgb), 0.4);
}
```

#### JS — `initCTAReveal()`

```js
function initCTAReveal() {
  const ctaContainer = document.querySelector(".cta-container");
  if (!ctaContainer) return;

  // CTA starts sliding up at 86% scroll, fully visible at 95%
  const CTA_ENTER    = 0.86;
  const CTA_COMPLETE = 0.95;

  ScrollTrigger.create({
    trigger: scrollContainer,
    start: "top top",
    end: "bottom bottom",
    scrub: true,
    onUpdate: (self) => {
      const p = self.progress;
      const ctaProgress = Math.min(1, Math.max(0, (p - CTA_ENTER) / (CTA_COMPLETE - CTA_ENTER)));
      ctaContainer.style.transform = `translateY(${100 * (1 - ctaProgress)}%)`;
      ctaContainer.style.opacity   = ctaProgress;
    }
  });
}
```

#### Scroll Percentage Guide

Adjust `CTA_ENTER` and `CTA_COMPLETE` to match your page layout. These are the values used for FlowLink:

| Event | Scroll % | Notes |
|-------|----------|-------|
| Welding section enters viewport | 72% | `data-enter="72"` on welding section |
| Welding stroke begins drawing | 74% | Hardcoded in `initWeldingAnimation()` |
| Welding stroke fully drawn | 88% | Hardcoded in `initWeldingAnimation()` |
| CTA begins sliding up | 86% | `CTA_ENTER = 0.86` |
| CTA fully visible | 95% | `CTA_COMPLETE = 0.95` |

> The CTA starts rising before the weld fully completes — this overlap is intentional and creates a more dynamic payoff. Adjust the overlap to taste.
