# Cinematic Scroll Storytelling, Feeling Curves & Scrubbed Video Engineering

On-demand craft reference for **Experience** and high-impact **Persuade** surfaces where scroll drives narrative transformation, spatial depth, or continuous media playback. Do not apply heavy scroll choreography to **Operate** dashboards or **Read** documentation.

## 1. Emotional Architecture Before Mechanics

Great scroll experiences fail when built backwards from a list of cool visual effects. Design the **emotional arc** first:

1. **Map the Feeling Curve (`emotion → visual cause`):** write out each act's intended visitor feeling (e.g., *curiosity → intimacy → awe → conviction → calm resolve*) and the *specific visual change* that produces it. If two consecutive acts aim for the same feeling, cut or merge one — flat plateaus kill momentum.
2. **Engineer the Peak-End Rule:** visitors remember the **single strongest peak** and the **closing state** disproportionately.
   - Give the peak **silence before it** (quieter pacing or generous negative space right ahead of it), the **largest scroll budget**, and the **highest visual craft investment**.
   - Never let the closing act fade out to an empty stage or a generic abrupt footer — resolve the visual world cleanly into the final decision or invitation.
3. **Run the Tell-Someone Test:** finish the sentence *"It's the site where ___"* strictly from a visitor's memory of the subject — **never** naming a dev technique (*"parallax"*, *"pinned video"*, *"3D scroll"*). If you can only describe the mechanism, the narrative concept isn't sharp yet.
4. **Calibrate pacing as emotional time:** scroll distance (`vh` or timeline span) equals subjective time. Short spans (`80–120vh`) feel brisk and decisive; long spans (`220–360vh`) feel contemplative or monumental — never assign identical scroll lengths to every section mechanically.

## 2. Dimensional Hero Layering & Embodiment Seasoning

- **True layered depth (over flat fade-ins):** when photography, illustration, or 3D assets lead the opening viewport, separate **background environment**, **primary subject**, **foreground occlusion plane**, and **atmosphere/type** onto independent layers moving at subtle differential scroll rates. Ensure the resting initial composition (`scrollY = 0`) and `prefers-reduced-motion: reduce` state already read as a complete, intentional editorial poster.
- **Embodiment seasoning (pick 1–2 subtle touches max):** make the world feel alive without distracting from content:
  - *World-level pointer parallax:* gentle multi-plane depth shift responding to cursor position (prefer subtle scene shift over cliché 3D card-tilt).
  - *Dwell detail:* a quiet secondary shift or illumination that rewards pausing on a focal moment.
  - *Scroll-velocity modulation:* subtle typographic tracking, grain, or camera lean shaped by scroll velocity and damped cleanly back to rest.
  - *Accumulating visitor trace:* a restrained visual mark left by exploration (progress spine, lit chapters, subtle trail).
  - Gate all pointer-reactive seasoning strictly to `@media (hover: hover) and (pointer: fine)` and disable motion seasoning under `prefers-reduced-motion: reduce`.

## 3. Portable Scroll-Scrubbed Video Engineering (Contextual Trade-Offs, Zero Vendor Lock-In)

When a narrative genuinely calls for scrubbed video playback tied to scroll position (e.g., product disassembly, architectural walkthrough, studio lighting sweep), pick the transport and encoding strategy for the clip's size, host, and memory budget — never apply one rigid preset everywhere. When exact scrubbing and holds matter more than bytes, a decoded frame sequence beats video seeking (see [scroll patterns](scroll-patterns.md)):

### A. HTTP Byte-Range Streaming vs. Blob URL Preload
- **Prefer standard HTTP byte-range streaming (`Accept-Ranges: bytes`, `206 Partial Content`)** when the host/CDN reliably supports range requests and clips are long or memory-constrained (especially on mobile Safari/Android).
- **Use Blob URL preload (`fetch(url).then(r => r.blob())` → `URL.createObjectURL(blob)`)** specifically for short, compact scrub clips when static preview hosts throttle or drop `206` range requests (leaving `video.seekable = [0, 0]`). Always weigh RAM cost, cap file size, revoke object URLs on unmount, and show an immediate `poster` frame so viewport 1 never flashes black.

### B. Encode Specifically for Scrubbing (Calibrate GOP & Resolution to Budget)
Standard web MP4s place keyframes far apart (`-g 250`), forcing heavy backward seek decoding, whereas pure all-intra (`-g 1`) inflates bandwidth. Calibrate GOP and resolution to the actual clip length, motion complexity, and target device rather than hard-coding one number:
- **Typical tight-GOP starting point:** e.g., H.264 `yuv420p`, `-an` (when silent), `-movflags +faststart`, tighter keyframe intervals (often around `-g 6` to `-g 15` on desktop; tighter on mobile) — verify seek responsiveness and visual crispness directly on target hardware instead of trusting a fixed preset.
- **Mobile framing:** prefer dedicated portrait-composed cuts (`9:16` or `4:5`) when mobile carries a full-bleed narrative instead of awkwardly cropping `16:9` widescreen video, sizing resolution to balance sharpness and decoder speed.

### C. Mobile Hardening, Sticky Safety & Integrated Art Direction
- **Seek coalescing:** never hammer `video.currentTime = target` on every raw `scroll` event. Track `pendingTime` and issue the next seek after `seeked` resolves (or via `rAF` guard) so rapid touch flicks never stall hardware decoders.
- **iOS Safari priming:** trigger a silent `play() → pause()` prime on the first user touch/pointer interaction when needed to unlock frame rendering on scrubbed `<video muted playsinline preload="auto">`.
- **Stable mobile viewport math:** ignore height-only `resize` events caused by collapsing mobile browser chrome so pinned scroll ranges don't jump mid-read; use `100svh` for hero heights.
- **CSS sticky safety (never hide layout bugs):** when an ancestor of `position: sticky` needs horizontal containment, `overflow-x: clip` avoids breaking sticky positioning (unlike `overflow-x: hidden`). **Never** use `overflow-x: clip` to sweep genuine layout overflow or inaccessible offscreen elements under the rug — fix the overflowing element first.
- **Integrated experience, not an isolated tech demo:** a sophisticated WebGL shader, 3D scene, or scrubbed video is **not** art direction by itself. Conceive the visual object, typography, camera choreography, pacing, brand voice, and commercial promise as one continuous experience (following studio creative-development standards such as *Codrops* case studies).

### D. Seamless Multi-Clip Camera Handoffs
- When chaining multiple clips or transitioning between rendered video and static frames, extract the **actual encoded first and last frame** of the video (via FFmpeg) rather than original pre-encode stills — encoder color matrix and compression shifts otherwise create visible seam flashes.
- For continuous spatial walkthroughs, preserve matching camera travel direction and angular velocity across clip boundaries to prevent visual "rewind stutter".

## 4. Cold Feel-Check Verification

Before shipping any scroll-driven experience, run a **Cold Feel-Check** alongside technical QA:
1. Open the built page at `1440×900` and `390×844` and scroll top-to-bottom at realistic reading pace without inspecting DevTools.
2. Jot **one honest word** for what each act actually made you feel (e.g., *"crisp"*, *"slow"*, *"repetitive"*, *"striking"*, *"abrupt"*).
3. Diff those words against your planned Feeling Curve. Fix dead zones, sluggish scroll-jacking, or unmotivated repeats before polishing micro-CSS.
4. Test `prefers-reduced-motion: reduce`: every act must remain legible, visually composed, and navigable without motion sickness or hidden opacity-0 content.
