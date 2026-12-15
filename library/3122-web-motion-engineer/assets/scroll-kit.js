// scroll-kit.js: small, dependency-free helpers for scroll-driven stages.
// Copy the file into the project and import what the page needs. Works with plain HTML, React, Vue
// or Svelte; a smoother such as Lenis is optional and plugs in through startLoop({ smoother }).
// See ../references/scroll-patterns.md for when to use each helper and how to check the result.
//
// Portions (createRemap, loadFrames, drawCover, fitText, watchReveals and the stage pattern) are
// adapted from scrolltide/ai-studio-skill at c8f31ea (skills/scrolltide-ai-studio/patterns), MIT License:
//
// Copyright (c) 2026 Scrolltide
// Permission is hereby granted, free of charge, to any person obtaining a copy of this software and
// associated documentation files (the "Software"), to deal in the Software without restriction,
// including without limitation the rights to use, copy, modify, merge, publish, distribute,
// sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions: The above copyright notice and this
// permission notice shall be included in all copies or substantial portions of the Software.
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT
// NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
// NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM,
// DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT
// OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

export const clamp = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));
export const lerp = (a, b, t) => a + (b - a) * t;
/** Where v sits between a and b, clamped to 0..1: the unit every beat window is written in. */
export const range = (v, a, b) => clamp((v - a) / (b - a || 1));
export const smoothstep = (t) => t * t * (3 - 2 * t);
export const easeOutCubic = (t) => 1 - (1 - t) ** 3;
export const prefersReducedMotion = () =>
  typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;

/**
 * Monotone cubic (Fritsch-Carlson) through [progress, value] beats. Equal values on two
 * consecutive beats make a hold; the curve never overshoots, so a film or counter never runs
 * backwards while the visitor scrolls forwards.
 */
export function createRemap(beats) {
  const xs = beats.map((b) => b[0]);
  const ys = beats.map((b) => b[1]);
  const n = xs.length;
  if (n < 2) return () => ys[0] ?? 0;
  const d = xs.slice(0, -1).map((x, i) => (ys[i + 1] - ys[i]) / (xs[i + 1] - x));
  const m = xs.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2));
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  return (u) => {
    const x = clamp(u, xs[0], xs[n - 1]);
    let i = 0;
    while (i < n - 2 && x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}

/** Progress through a tall section whose child is position: sticky (0 at pin, 1 at unpin). */
export function pinProgress(el) {
  const rect = el.getBoundingClientRect();
  const vh = window.innerHeight;
  return { p: clamp(-rect.top / Math.max(1, rect.height - vh)), rect, vh, onScreen: rect.bottom > 0 && rect.top < vh };
}

/* One loop for the whole page. Every frame measures all stages first, then renders them, so
   several stages never interleave layout reads and style writes. */
const drivers = new Set();
const frameFns = new Set();
let raf = 0;
let smoother = null;

export function startLoop(options = {}) {
  if (raf) return stopLoop;
  smoother = prefersReducedMotion() ? null : options.smoother ?? null;
  const tick = (time) => {
    smoother?.raf?.(time);
    const due = [];
    for (const d of drivers) {
      const m = pinProgress(d.section);
      if (m.onScreen && (d.dirty || Math.abs(m.p - d.last) > 0.00005)) due.push([d, m]);
    }
    for (const [d, m] of due) { d.last = m.p; d.dirty = false; d.render(m.p, m); }
    frameFns.forEach((fn) => fn(time));
    raf = requestAnimationFrame(tick);
  };
  raf = requestAnimationFrame(tick);
  addEventListener('resize', invalidate);
  return stopLoop;
}

export function stopLoop() {
  cancelAnimationFrame(raf);
  raf = 0;
  smoother?.destroy?.();
  smoother = null;
  removeEventListener('resize', invalidate);
}

/** Re-render every stage on the next frame (after a resize, a font swap or new content). */
export function invalidate() { drivers.forEach((d) => (d.dirty = true)); }

/** Run fn(time) every frame while the loop runs. Returns unsubscribe. Prefer drive() for stages. */
export function onFrame(fn) { frameFns.add(fn); return () => frameFns.delete(fn); }

/**
 * render(p, { rect, vh }) runs only while the section is on screen and only when its progress moved.
 * Write styles straight to elements; never put a CSS transition on a property the loop writes.
 */
export function drive(section, render) {
  const d = { section, render, last: -1, dirty: true };
  drivers.add(d);
  return () => drivers.delete(d);
}

/** In-page links glide through the smoother when there is one, and jump when there is not. */
export function scrollToTarget(target) {
  const el = typeof target === 'string' ? document.querySelector(target) : target;
  if (el == null) return;
  if (smoother?.scrollTo) smoother.scrollTo(el);
  else if (typeof el === 'number') window.scrollTo({ top: el });
  else el.scrollIntoView({ behavior: prefersReducedMotion() ? 'auto' : 'smooth' });
}

/* ---------------------------------------------------------------- frame sequences */

function loadOne(src) {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.decoding = 'async';
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(src));
    img.src = src;
  });
}

/**
 * Streams a frame sequence coarse to fine (priority frames, then every 32nd, 16th ... 1st), so a
 * fast scroller always has a neighbour to paint. Keeps HTMLImageElement, never ImageBitmap: a
 * bitmap pins decoded pixels and hundreds of them exhaust a phone's memory. Returns cancel().
 */
export function loadFrames(urlFor, count, { priority = [0], concurrency = 6, onFrame: got = () => {} } = {}) {
  const seen = new Set();
  const queue = [];
  const push = (i) => { if (i >= 0 && i < count && !seen.has(i)) { seen.add(i); queue.push(i); } };
  priority.forEach(push);
  for (let stride = 32; stride >= 1; stride /= 2) for (let i = 0; i < count; i += stride) push(i);
  push(count - 1);
  let cancelled = false;
  if (!queue.length) return () => {};
  const worker = async () => {
    while (!cancelled && queue.length) {
      const i = queue.shift();
      try { const img = await loadOne(urlFor(i)); if (!cancelled) got(i, img); } catch { /* neighbour paints */ }
    }
  };
  const first = queue.shift();
  loadOne(urlFor(first)).then((img) => !cancelled && got(first, img), () => {})
    .finally(() => { for (let k = 0; k < concurrency; k++) worker(); });
  return () => (cancelled = true);
}

export function nearestFrame(frames, i) {
  if (frames[i]) return frames[i];
  for (let d = 1; d < frames.length; d++) {
    if (frames[i - d]) return frames[i - d];
    if (frames[i + d]) return frames[i + d];
  }
  return null;
}

/** object-fit: cover that keeps the focal point (fx, fy as 0..1 of the image) in view. */
export function drawCover(ctx, img, w, h, fx = 0.5, fy = 0.5) {
  const s = Math.max(w / img.naturalWidth, h / img.naturalHeight);
  const dw = img.naturalWidth * s, dh = img.naturalHeight * s;
  ctx.drawImage(img, clamp(w / 2 - fx * dw, w - dw, 0), clamp(h / 2 - fy * dh, h - dh, 0), dw, dh);
}

/** Backing store = CSS box x DPR (capped), so the canvas is sharp on HiDPI screens. */
export function sizeCanvas(canvas, maxDpr = 2) {
  const dpr = Math.min(window.devicePixelRatio || 1, maxDpr);
  const w = Math.round(canvas.clientWidth * dpr), h = Math.round(canvas.clientHeight * dpr);
  if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; return true; }
  return false;
}

/* ---------------------------------------------------------------- type and entrances */

/** One line that spans its container exactly, re-measured after the web font loads. */
export function fitText(el) {
  const parent = el.parentElement;
  const fit = () => {
    el.style.fontSize = '100px';
    const cs = getComputedStyle(parent);
    const available = parent.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
    if (el.offsetWidth > 0) el.style.fontSize = `${(100 * available) / el.offsetWidth}px`;
  };
  fit();
  let width = parent.clientWidth, live = true;
  document.fonts?.ready.then(() => live && fit());
  // Refit on width only: the fit changes the parent's height, and reacting to that would loop.
  const ro = new ResizeObserver(() => { if (parent.clientWidth !== width) { width = parent.clientWidth; fit(); } });
  ro.observe(parent);
  return () => { live = false; ro.disconnect(); };
}

/**
 * Adds .is-in to [data-reveal] once seen. Pair with CSS that hides targets only under html.js and
 * never under reduced motion. A fallback timer shows everything if the observer never fires.
 */
export function watchReveals(root = document, { fallbackMs = 2500 } = {}) {
  const all = () => root.querySelectorAll('[data-reveal]:not(.is-in)');
  const show = (el) => el.classList.add('is-in');
  if (prefersReducedMotion() || !('IntersectionObserver' in window)) { all().forEach(show); return () => {}; }
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
  }, { rootMargin: '0px 0px -10% 0px' });
  const watch = () => all().forEach((el) => io.observe(el));
  watch();
  const mo = new MutationObserver(watch);
  mo.observe(root === document ? document.body : root, { childList: true, subtree: true });
  const timer = setTimeout(() => {
    for (const el of all()) if (el.getBoundingClientRect().top < innerHeight) show(el);
  }, fallbackMs);
  return () => { clearTimeout(timer); mo.disconnect(); io.disconnect(); };
}
