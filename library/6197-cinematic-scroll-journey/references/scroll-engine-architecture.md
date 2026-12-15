# ⚙️ Scroll Engine & Animation Architecture Manual

This technical manual details the underlying mechanical synchronization between **Lenis Smooth Scrolling**, **GSAP ScrollTrigger**, and **HTML5 Video / Canvas Scrubbing** within the `cinematic-scroll-journey` engineering protocol.

---

## 1. The Physics of Lenis & GSAP Synchronization

Standard native scroll behavior in web browsers occurs asynchronously and is tied to operating system wheel input events. When creating scroll-linked cinematic experiences, decoupled scroll reading causes high-frequency jitter between DOM element positions and GPU animation transformations.

To achieve flawless interpolation, Lenis' requestAnimationFrame (RAF) update cycle is decoupled from window events and slaved directly to GSAP’s central animation ticker.

```typescript
// Architectural Implementation
import Lenis from 'lenis';
import gsap from 'gsap';
import ScrollTrigger from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

// Initialize Lenis with precise inertial damping
const lenis = new Lenis({
  duration: 1.4,                       // Travel duration in seconds per scroll impulse
  easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)), // Expo ease-out curve
  smoothWheel: true,                   // Enable mouse wheel momentum damping
  lerp: 0.1,                           // Linear interpolation coefficient for fluidity
  orientation: 'vertical',
  gestureOrientation: 'vertical',
  touchMultiplier: 2,                  // Touch gesture distance multiplication factor
});

// Force ScrollTrigger evaluations to align with Lenis position updates
lenis.on('scroll', () => {
  ScrollTrigger.update();
});

// Slaving Lenis execution directly to GSAP Ticker loop
const tick = (time: number) => {
  lenis.raf(time * 1000);              // Convert GSAP timestamp (s) to RAF time (ms)
};

gsap.ticker.add(tick);

// Disable GSAP lag smoothing; prevents frame skipping on intensive GPU loads
gsap.ticker.lagSmoothing(0, 0);
```

---

## 2. All-Intra Video Decoding vs Canvas Image Sequencing

When implementing scroll-scrubbed hero experiences, engineers can implement one of two rendering strategies depending on media complexity and deployment hardware targets:

### Strategy A: `<video>` Element with All-Intra Encoding (Recommended & Default)
By converting traditional compressed video into an **All-Intra codec** (`keyint=1`), every frame functions as an independent, fully rendered image picture (I-frame) rather than relying on predictive Delta calculations (P/B frames).

* **Pros:** Extremely simple DOM structure, minimal RAM usage compared to raw bitmaps, native hardware decoders utilized by Apple Apple Silicon & Nvidia/AMD GPUs.
* **Cons:** Larger filesize per second (~10-18MB for an 8-second 1080p clip) compared to standard H.264 (~2-4MB).
* **Implementation Note:** Ensure `playsInline`, `muted`, and `preload="auto"` are strictly declared on the `<video>` tag.

### Strategy B: HTML5 Canvas Image Sequence Scrubbing (High-End Fallback)
For ultra-complex resolutions (4K+) or when iOS Low Power Mode restricts dynamic `<video>` timeline manipulation via JavaScript, convert the video into a sequential sequence of compressed WEBP/JPEG frames and render them onto an HTML5 `<canvas>` via context drawing:

```typescript
// Example Canvas Frame Scrubbing Logic
const totalFrames = 192; // 8 seconds @ 24fps
const images: HTMLImageElement[] = [];
const canvas = useRef<HTMLCanvasElement | null>(null);
const [imagesLoaded, setImagesLoaded] = useState(0);

// 1. Preload sequence during Preloader phase
useEffect(() => {
  for (let i = 1; i <= totalFrames; i++) {
    const img = new Image();
    img.src = `/frames/frame_${String(i).padStart(4, '0')}.webp`;
    img.onload = () => setImagesLoaded((prev) => prev + 1);
    images.push(img);
  }
}, []);

// 2. Render frame corresponding to scroll progress
useMotionValueEvent(smoothProgress, 'change', (latest) => {
  const frameIndex = Math.min(
    totalFrames - 1,
    Math.floor(latest * totalFrames)
  );
  const ctx = canvas.current?.getContext('2d');
  if (ctx && images[frameIndex]) {
    ctx.clearRect(0, 0, ctx.canvas.width, ctx.canvas.height);
    ctx.drawImage(images[frameIndex], 0, 0, ctx.canvas.width, ctx.canvas.height);
  }
});
```

---

## 3. Handling Layout Shifts & DOM Mount Initialization

A common point of failure in scroll-driven architecture occurs during the transition from Preloader completion to the active document state. 

### Why GSAP ScrollTrigger Loses Alignment:
During the initial page load while the Preloader is visible, standard document overflow is locked (`overflow: hidden`) to prevent user background scrolling. While hidden, the browser engine does not accurately evaluate computed layout geometries for nested elements or responsive typography wraps. When the preloader unmounts, internal element heights change, causing pinned sections (`pin: true`) to drift out of sync.

### The Remediation Protocol:
Whenever UI visibility toggles or dynamic DOM insertion occurs, fire an aggressive layout recalibration:

```typescript
// Upon Preloader completion:
document.body.style.overflow = 'auto';

// Ensure rendering engine executes reflow before triggering GSAP
requestAnimationFrame(() => {
  setTimeout(() => {
    ScrollTrigger.refresh(true); // 'true' forces immediate full re-measurement
  }, 200);
});
```

---

## 4. Mobile Ergonomics & Parallax Deactivation

Touchscreen devices handle inertia differently than mouse scroll wheels. On screens below `768px`, strong vertical translate parallax transformations (such as moving gallery items from `y: -80px` to `80px`) risk overlapping adjacent interactive elements or inducing stutter during iOS inertial rubber-banding.

### Responsive Breakpoint Enforcement:
Implement dynamic viewport checking within motion components to bypass vertical offset arithmetic on small screens while retaining elegance:

```typescript
import { useState, useEffect } from 'react';

export function useIsMobile() {
  const [isMobile, setIsMobile] = useState(false);

  useEffect(() => {
    const checkMobile = () => setIsMobile(window.innerWidth < 768);
    checkMobile();
    window.addEventListener('resize', checkMobile);
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  return isMobile;
}

// Inside AsymmetricGallery.tsx component:
const yOffset = isMobile ? [0, 0] : isLeftCol ? [-80, 80] : [60, -60];
const y = useTransform(scrollYProgress, [0, 1], yOffset);
```
This guarantees desktop monitors experience deep parallax spatial depth while mobile touch users receive clean, stable masonry rendering without layout overlaps.
