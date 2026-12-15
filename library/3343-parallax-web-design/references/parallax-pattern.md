# Parallax Pattern — Scroll-Scrubbed Frame Sequence

The default architecture for premium splash pages in this skill. Derived clean-room from inspection of terminal-industries.com. Use the structure, not the identity — never copy proprietary assets, copy, or brand design.

## Intake — ask before building

**Default for non-technical users:** ask ONE question, accept defaults, run `scripts/start.py`. Do NOT walk through this question bank unless the user explicitly asks for full control. See "User Communication Style" in SKILL.md for the canonical opener.

**The advanced bank below is for power users who say things like "give me all the options," "I want to tune frame count and codec," or "let me configure the loading strategy."** Stop after the user answers each block — don't dump all 17 at once. Skip any the user already answered.

### Block 1 — Source

1. Do you already have a finished animation or video for the splash sequence, or should the sequence be generated / rendered from scratch?
2. If you have a video or animation, what is the source format, duration, frame rate, resolution, and intended crop?
3. Do you need separate desktop and mobile sequences, or should one art direction adapt to both?

### Block 2 — Dimensions & smoothness

4. What desktop target size should the sequence support? (default: 1920x1080)
5. What mobile target size should the sequence support? (default: 1080x1920)
6. How smooth should the scroll scrub feel? quick (90 frames), standard (180), polished (240, default), wow (360).
7. Should the assets be delivered as numbered frames (WebP / AVIF) or extracted from a video by this skill?

### Block 3 — Assets

8. If frames are pre-supplied: do they all share the exact same dimensions and naming pattern?
9. What poster frame should appear immediately on load before the rest of the sequence is ready?
10. What reduced-motion fallback should be used? Static image, short non-scroll animation, or simplified video?
11. Are there layered assets for foreground/midground/background parallax, or is the sequence fully pre-rendered?

### Block 4 — Brand & rights

12. What brand assets are required: logo, colors, typography, product imagery, textures, icons, or 3D renders?
13. Does the user have rights to use all supplied images, videos, logos, product shots, typefaces, and rendered assets?
14. What text/copy must remain real DOM over the canvas for accessibility and SEO?

### Block 5 — Scope & constraints

15. What visual states or beats should map to scroll milestones? Opening frame, reveal moment, product close-up, transition, ending frame.
16. Are there performance constraints — mobile bandwidth limits, maximum bundle size, target device classes?
17. Should this skill create, process, optimize, and validate the image sequence, or only wire in user-supplied assets?

### High-signal subset

If the user gives you a URL and says "build me something like this," collapse to just these four and infer the rest:

- **Source**: video file? pre-rendered frames? reference video URL? render from scratch?
- **Dimensions**: desktop default 1920x1080, mobile default 1080x1920 — confirm or override
- **Polish tier**: quick 90 / standard 180 / polished 240 (default) / wow 360
- **Stack**: React, Next.js, vanilla, Vue, or "match existing repo"

Use `AskUserQuestion` with these four if you want a one-shot answer; otherwise just ask in chat.

## Architecture (one sentence)

A tall scroll section drives a sticky full-viewport stage that renders an image sequence into a `<canvas>`, with real-DOM text overlaid on top.

## Render-mode decision tree

```
Does the design need motion at all?
├─ no  → static hero (cheapest, always works)
└─ yes → Is the visual a rendered video/3D sequence that must track scroll
         position exactly, frame by frame?
         ├─ no  → CSS layers (templates/parallax-css-layers/) — native
         │        scroll-driven CSS, zero JS, static fallback built in
         └─ yes → canvas sequence (templates/parallax-vanilla|react/) —
                  manifest-driven scrubbing engine
Reduced motion / manifest failure / no canvas → the engine drops to
`static` mode automatically (poster + full semantic content).
```

## Motion stack

- **Scroll orchestration:** browser-native. Scroll handlers update a target
  progress; a single pending `requestAnimationFrame` draws. No GSAP, Lenis,
  Framer Motion, or any runtime animation dependency — the starters are
  framework-independent modules (`lib/scheduler`, `lib/frame-loader`,
  `lib/frame-cache`, `lib/canvas-renderer`, `lib/motion-policy`,
  `lib/profile-selector`, `lib/manifest`).
- **Contract:** both starters implement the same controller interface —
  see `references/controller-contract.md`.
- **Rendering:** `<canvas>` 2D context drawing an image sequence
  frame-by-frame. Do NOT use a `<video>` element seeked by JS — seek
  precision is unreliable across browsers.

## DOM shape

```text
section.splash-sequence[data-frame-count]
  div.sequence-background-wrapper        // sticky, 100svh
    img.sequence-poster[aria-hidden]     // first paint
    canvas.sequence-canvas[aria-hidden]  // frame sequence
  div.splash-copy-layer                  // sticky, real DOM text
    h1.splash-title
    p.splash-support
  div.scroll-indicator[aria-hidden]      // fixed on desktop, absolute on mobile
```

## Geometry

- Outer section: `position: relative; overflow: clip; height: ~300svh`
- Sticky stage: `position: sticky; top: 0; height: 100svh`
- Canvas: `position: absolute; inset: 0; width: 100%; height: 100%`
- Copy layer: `position: sticky; top: 0; height: 100svh; z-index: 2; pointer-events: none`
- Scroll indicator on desktop: `position: fixed; mix-blend-mode: difference; z-index: 20`

## Canvas math (load-bearing)

```js
function resizeCanvas(canvas, ctx) {
  const dpr = window.devicePixelRatio || 1;
  const { width, height } = canvas.getBoundingClientRect();
  canvas.width = Math.round(width * dpr);
  canvas.height = Math.round(height * dpr);
  canvas.style.width = `${width}px`;
  canvas.style.height = `${height}px`;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { width, height };
}

function coverRect(image, boxW, boxH) {
  const scale = Math.max(boxW / image.naturalWidth, boxH / image.naturalHeight);
  const w = image.naturalWidth * scale;
  const h = image.naturalHeight * scale;
  return { x: (boxW - w) / 2, y: (boxH - h) / 2, w, h };
}

function drawFrame(ctx, canvas, image) {
  const { width, height } = canvas.getBoundingClientRect();
  const r = coverRect(image, width, height);
  ctx.clearRect(0, 0, width, height);
  ctx.drawImage(image, r.x, r.y, r.w, r.h);
}
```

## Progress → frame index

```js
const rect = section.getBoundingClientRect();
const totalRange = rect.height - window.innerHeight;
const progress = Math.min(1, Math.max(0, -rect.top / totalRange));
const frameIndex = Math.floor(progress * (frames.length - 1));
```

Only draw when `frameIndex` changes. Draw inside `requestAnimationFrame`.

## Frame loading strategy (adaptive, memory-bounded)

The engine never preloads the whole sequence. Instead:

1. **Poster first** — shown immediately; the canvas takes over when the
   current frame decodes.
2. **Manifest-driven** — the runtime fetches
   `public/frames/sequence-manifest.json` and picks a profile by viewport
   class (data-saver hints prefer the smaller profile).
3. **Directional sliding window** — defaults: 12 frames ahead, 4 behind,
   priority to the current frame, then the scroll direction.
4. **Bounded LRU cache** — decoded-memory budgets default to 96 MB (mobile)
   / 192 MB (desktop); evicted `ImageBitmap`s are `close()`d.
5. **Bounded network** — max 4 concurrent fetches; out-of-window fetches
   abort (AbortController); retry limits; failed frames fall back to the
   nearest decoded frame; sustained failures downgrade to the profile's
   `fallbackProfile`.
6. **Lifecycle** — offscreen (IntersectionObserver) and hidden tabs suspend
   loading and rendering; `destroy()` releases everything.
7. `createImageBitmap` when supported, `HTMLImageElement` fallback otherwise.

All values are configurable (controller options / `parallax.config.json`).
Optional signals (`saveData`, effective connection type, `deviceMemory`,
viewport, DPR) are treated as hints only — runtime measurements win over
device classification.

## Responsive sequences

Always ship distinct desktop and mobile sets:

| Tier | Desktop | Mobile |
|---|---|---|
| `quick` | 90 frames | 90 frames |
| `standard` | 180 frames | 180 frames |
| `polished` (default) | 240 frames | 240 frames |
| `wow` | 360 frames | 360 frames |

Desktop typical: 1920x1080 (or 2560x1440 for ultra). Mobile typical: 1080x1920 portrait. Pick the set **before** loading any frame — never load both.

## Reduced-motion

Reduced motion is a complete runtime mode, not a CSS patch. When
`prefers-reduced-motion: reduce` is active (or `motionPreference:
"reduced"` is passed):

- The poster (or configured static frame) renders; the animation sequence
  is **never downloaded**.
- The outer section stays at viewport height — no excessively tall pin.
- No continuous scroll listeners are registered.
- All text, navigation, buttons, and CTAs remain in the DOM in logical
  reading order.
- The engine responds live if the media query changes in either direction.
- React renders the poster on the server and first client paint, so there
  is no hydration or layout mismatch.
- `motionPreference`: `auto` (default) | `full` | `reduced`.

## Asset pipeline

One command does everything (extraction, poster, manifest, staging):

```bash
python scripts/start.py video.mp4 --output ./my-splash
```

That produces `public/frames/{desktop,mobile}/frame_*.webp`,
`public/frames/poster.webp`, and `public/frames/sequence-manifest.json` —
the manifest both starters consume. Manual per-step control is still
available via `extract_frames.py` / `optimize_frames.py` (see
`scripts/README.md`), followed by `python scripts/manifest.py <path>` to
validate a hand-assembled manifest.

## Motion craft (generated sequences and CSS layers)

Untrained motion generation produces the "generic AI animation" look: linear
easing, lone opacity fades, everything entering at once, flat backgrounds.
These rules prevent it — apply them when authoring Remotion scenes
(`templates/remotion-sequence/`) and CSS-layer keyframes
(`templates/parallax-css-layers/`):

1. **Never linear.** Every ramp gets an easing curve (cubic-bezier in CSS,
   the theme easings in Remotion). Linear reads as mechanical.
2. **Move 2–3 properties together.** A lone opacity fade is forbidden —
   pair it with translate and/or scale.
3. **Stagger everything.** Sibling elements offset by 3–6 frames (or 3–8%
   of the scroll range). Nothing enters simultaneously.
4. **Depth via differential drift.** Farther layers move less and blur
   more; lockstep layers destroy the parallax illusion.
5. **Idle elements breathe.** Anything static for long gets sin-wave
   micro-motion (±2–6%). Stillness reads as broken.
6. **Never a flat background.** Five-layer stack: background mesh →
   mid assets/glows → foreground graphics → color grade → grain + vignette.
7. **One theme object.** Colors, easings, and springs live in one place —
   never inline a hex or curve in a scene/keyframe.
8. **Scrub-specific:** sequences are dragged in BOTH directions — design
   continuous evolution, not entrances/exits; every progress point must
   look intentional when paused. Time-based reveals (fade in once, stay)
   are a different tool — in CSS use `animation-range`, in scrubbed
   sequences avoid them.
9. **Deterministic.** Fixed seeds, no randomness, no wall-clock time —
   identical inputs must render identical frames.

(Craft rules adapted, clean-room, from motion-design practice popularized by
the Remotion community.)

## Generated sequences (no source video)

When the user has no brand video, generate the sequence from code:
`templates/remotion-sequence/` is a Remotion starter whose `SplashDesktop` /
`SplashMobile` compositions derive all motion from
`progress = frame / (durationInFrames − 1)`, so every polish tier renders
the complete motion. `python scripts/start.py <project-dir>` renders both
profiles + a designed poster (~35% progress), compresses to WebP, and writes
the same manifest as a video build. Remotion is build-time only (never
shipped to the browser) and is source-available, not MIT — free for
individuals/teams ≤3, paid above (remotion.dev/license).

## Common pitfalls

- Forgetting `position: relative; overflow: clip` on the outer section — sticky child won't pin
- Drawing the image before `image.complete` is true — flashes / blanks
- Using `image.complete` from a stale closure — reload on resize
- Loading frames at full FPS (60 frames/sec source × 4 sec = 240 frames at 60 FPS); use the count target, not the source FPS
- Shipping the desktop set to mobile — bandwidth disaster
- Pinning canvas at `position: fixed` instead of sticky — breaks parallax exit when the section ends
- Animating both `top` and `transform` simultaneously — pick `transform` for GPU acceleration

## Follow-on sections that reuse this pattern

- Acronym morph: pin 200svh section, animate source-letter positions into target acronym positions on scrubbed progress
- Fullscreen feature stack: pin media canvas, scrub through feature copy with cross-fades
- Vertical progress rail: `transform: scaleY(progress)` from 0.07 to 1
- Line-by-line text reveal: split text, animate opacity + `translateY` per line on scrub
- Exit parallax: after the main scrub completes, translate the sticky visual `yPercent: 0 → 50` with linear easing as the section leaves

## Validation checklist

- [ ] No console errors
- [ ] Poster / first frame is non-blank within 100ms of load
- [ ] Canvas scales correctly with `devicePixelRatio` on retina
- [ ] Scroll progress reaches first AND last intended visual beats
- [ ] Desktop and mobile crops both look correct (run Playwright at 1440x900 and 390x844)
- [ ] Reduced-motion fallback works (toggle in DevTools rendering panel)
- [ ] Network cost is acceptable for the target audience (check total bytes for the sequence)
- [ ] No layout shift when frames swap in
- [ ] Frame pacing holds up under a driven scroll (`references/frame-pacing-and-capture.md`, Recipe A) — no stalls over 50ms
- [ ] **Cold** load on a throttled connection paints nearly every frame (Recipe C) — a warm cache hides the only failure that matters
- [ ] Frames load in batches ahead of the scroll, not all at once (Recipe D)
