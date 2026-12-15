#!/usr/bin/env node
// render.js — Render any browser animation (CSS or JS) to a PNG frame sequence.
//
// Strategy: Spoof all timing APIs (setTimeout, setInterval, rAF, Date.now,
// performance.now) so the page's clock only advances when we say. After each
// time step, pause and seek CSS animations/transitions via getAnimations().
// Then take a transparent-background screenshot.
//
// Usage:
//   node render.js <html-file-or-url> [output-dir]
//
// Options (env vars):
//   FPS=60           Frame rate
//   DURATION=3000    Animation duration in ms
//   WIDTH=400        Viewport width
//   HEIGHT=500       Viewport height
//   SCALE=2          Device pixel ratio
//   SELECTOR=        CSS selector to capture (default: full viewport)
//
// Then encode with FFmpeg:
//   WebM VP9 (alpha):    ffmpeg -framerate 60 -i frames/frame_%05d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 2M -auto-alt-ref 0 output.webm
//   ProRes 4444 (alpha): ffmpeg -framerate 60 -i frames/frame_%05d.png -c:v prores_ks -pix_fmt yuva444p10le -profile:v 4 output.mov
//   MP4 (no alpha):      ffmpeg -framerate 60 -i frames/frame_%05d.png -c:v libx264 -pix_fmt yuv420p output.mp4

const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const config = {
  url: process.argv[2],
  outDir: process.argv[3] || 'frames',
  fps: parseInt(process.env.FPS || '60'),
  duration: parseInt(process.env.DURATION || '3000'),
  width: parseInt(process.env.WIDTH || '400'),
  height: parseInt(process.env.HEIGHT || '500'),
  scale: parseInt(process.env.SCALE || '2'),
  selector: process.env.SELECTOR || null,
};

if (!config.url) {
  console.error(`Usage: node render.js <html-file-or-url> [output-dir]

Env vars:  FPS  DURATION  WIDTH  HEIGHT  SCALE  SELECTOR
Example:   FPS=60 DURATION=3000 node render.js ./animation.html ./my-frames

Then encode with FFmpeg:
  ffmpeg -framerate 60 -i frames/frame_%05d.png -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 2M -auto-alt-ref 0 output.webm
  ffmpeg -framerate 60 -i frames/frame_%05d.png -c:v prores_ks -pix_fmt yuva444p10le -profile:v 4 output.mov`);
  process.exit(1);
}

// ─── Clock-spoofing init script ────────────────────────────────────────
// Injected before any page JS runs. Intercepts every timing API so the
// page thinks time only moves when we call window.__advanceTimeTo(ms).
const CLOCK_SPOOF_SCRIPT = `
  // Save originals (we need real setTimeout for internal plumbing)
  window.__realSetTimeout = window.setTimeout.bind(window);

  window.__fakeTime = 0;
  window.__pendingTimeouts = [];
  window.__pendingIntervals = [];
  window.__rafCallbacks = new Map();
  window.__nextId = 1;

  // ── performance.now ──
  performance.now = () => window.__fakeTime;

  // ── Date.now / new Date() ──
  const __epoch = Date.now();
  Date.now = () => __epoch + window.__fakeTime;
  const _OrigDate = Date;
  const _NewDate = function(...args) {
    if (args.length === 0) return new _OrigDate(__epoch + window.__fakeTime);
    return new _OrigDate(...args);
  };
  _NewDate.now = Date.now;
  _NewDate.parse = _OrigDate.parse;
  _NewDate.UTC = _OrigDate.UTC;
  _NewDate.prototype = _OrigDate.prototype;
  window.Date = _NewDate;

  // ── setTimeout / clearTimeout ──
  window.setTimeout = (fn, delay, ...args) => {
    if (typeof fn !== 'function') return 0;
    const id = window.__nextId++;
    window.__pendingTimeouts.push({ id, fn, args, fireAt: window.__fakeTime + Math.max(0, delay || 0) });
    return id;
  };
  window.clearTimeout = (id) => {
    window.__pendingTimeouts = window.__pendingTimeouts.filter(t => t.id !== id);
  };

  // ── setInterval / clearInterval ──
  window.setInterval = (fn, delay, ...args) => {
    if (typeof fn !== 'function') return 0;
    const id = window.__nextId++;
    const d = Math.max(1, delay || 1);
    window.__pendingIntervals.push({ id, fn, args, delay: d, nextFireAt: window.__fakeTime + d });
    return id;
  };
  window.clearInterval = (id) => {
    window.__pendingIntervals = window.__pendingIntervals.filter(i => i.id !== id);
  };

  // ── requestAnimationFrame / cancelAnimationFrame ──
  window.requestAnimationFrame = (cb) => {
    const id = window.__nextId++;
    window.__rafCallbacks.set(id, cb);
    return id;
  };
  window.cancelAnimationFrame = (id) => { window.__rafCallbacks.delete(id); };

  // ── Detect & tag new CSS animations after DOM mutations ──
  function __tagNewAnimations() {
    // Force style recalculation so getAnimations() is up to date
    document.documentElement.getAnimations({ subtree: true });
    for (const anim of document.getAnimations()) {
      if (anim.__fakeStartTime === undefined) {
        anim.__fakeStartTime = window.__fakeTime;
        anim.pause();
      }
    }
  }

  // ── Main: advance the fake clock to targetMs ──
  // Fires expired timers in chronological order. After each timer,
  // detects new CSS animations and tags them with their fake start time.
  window.__advanceTimeTo = (targetMs) => {
    // Process timers in chronological order up to targetMs
    let safety = 10000; // prevent infinite loops from rogue code
    while (safety-- > 0) {
      let earliest = targetMs + 1;
      let type = null;
      let item = null;

      for (const t of window.__pendingTimeouts) {
        if (t.fireAt <= targetMs && t.fireAt < earliest) {
          earliest = t.fireAt; type = 'timeout'; item = t;
        }
      }
      for (const iv of window.__pendingIntervals) {
        if (iv.nextFireAt <= targetMs && iv.nextFireAt < earliest) {
          earliest = iv.nextFireAt; type = 'interval'; item = iv;
        }
      }

      if (!type) break;

      window.__fakeTime = earliest;

      if (type === 'timeout') {
        window.__pendingTimeouts = window.__pendingTimeouts.filter(t => t.id !== item.id);
        try { item.fn(...item.args); } catch(e) { console.error('Timer error:', e); }
      } else {
        item.nextFireAt += item.delay;
        try { item.fn(...item.args); } catch(e) { console.error('Interval error:', e); }
      }

      // After each timer, detect new CSS animations/transitions
      __tagNewAnimations();
    }

    window.__fakeTime = targetMs;

    // Fire all pending rAF callbacks
    const cbs = new Map(window.__rafCallbacks);
    window.__rafCallbacks.clear();
    for (const [, cb] of cbs) {
      try { cb(targetMs); } catch(e) { console.error('rAF error:', e); }
    }

    // Final pass: tag any new animations from rAF callbacks
    __tagNewAnimations();

    // Seek all CSS animations/transitions to the correct elapsed time
    for (const anim of document.getAnimations()) {
      anim.pause();
      const elapsed = targetMs - (anim.__fakeStartTime || 0);
      anim.currentTime = Math.max(0, elapsed);
    }
  };
`;

// ─── Main ──────────────────────────────────────────────────────────────
async function main() {
  let url = config.url;
  if (!url.startsWith('http') && !url.startsWith('file://')) {
    url = `file://${path.resolve(url)}`;
  }

  const framesDir = path.resolve(config.outDir);
  fs.rmSync(framesDir, { recursive: true, force: true });
  fs.mkdirSync(framesDir, { recursive: true });

  const totalFrames = Math.ceil((config.duration / 1000) * config.fps);
  const frameDuration = 1000 / config.fps;

  console.log(`\n  URL:      ${url}`);
  console.log(`  Frames:   ${totalFrames} @ ${config.fps} fps`);
  console.log(`  Duration: ${config.duration} ms`);
  console.log(`  Viewport: ${config.width}x${config.height} @${config.scale}x`);
  console.log(`  Output:   ${framesDir}/\n`);

  const browser = await chromium.launch();
  const context = await browser.newContext({
    viewport: { width: config.width, height: config.height },
    deviceScaleFactor: config.scale,
  });

  // Inject clock spoofing before any page JS
  await context.addInitScript(CLOCK_SPOOF_SCRIPT);

  const page = await context.newPage();
  await page.goto(url, { waitUntil: 'load' });

  // Make background transparent for alpha-channel capture
  await page.addStyleTag({
    content: 'html, body { background: transparent !important; }'
  });

  // Let the page's synchronous init code finish (class setup, reflows, etc.)
  // This uses a real timer (not spoofed) via Playwright's own wait.
  await page.waitForTimeout(100);

  // Render each frame
  const startTime = Date.now();
  for (let i = 0; i <= totalFrames; i++) {
    const timeMs = i * frameDuration;

    // Advance the spoofed clock — fires timers, seeks CSS animations
    await page.evaluate((ms) => window.__advanceTimeTo(ms), timeMs);

    // Give the browser a real moment to paint (uses Node timer, not spoofed)
    await page.waitForTimeout(1);

    // Screenshot
    const framePath = path.join(framesDir, `frame_${String(i).padStart(5, '0')}.png`);
    if (config.selector) {
      const el = await page.$(config.selector);
      if (el) await el.screenshot({ path: framePath, omitBackground: true });
    } else {
      await page.screenshot({ path: framePath, omitBackground: true });
    }

    // Progress
    if (i % 10 === 0 || i === totalFrames) {
      const pct = ((i / totalFrames) * 100).toFixed(0);
      const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
      process.stdout.write(`\r  Capturing: ${i}/${totalFrames} (${pct}%) — ${elapsed}s`);
    }
  }

  const captureTime = ((Date.now() - startTime) / 1000).toFixed(1);
  console.log(`\n  Captured ${totalFrames + 1} frames in ${captureTime}s`);
  console.log(`  Output: ${framesDir}/\n`);

  await browser.close();

  // Print ffmpeg commands for convenience
  const pattern = `${framesDir}/frame_%05d.png`;
  console.log(`  To encode, run one of:\n`);
  console.log(`    # WebM VP9 with alpha (web)`);
  console.log(`    ffmpeg -framerate ${config.fps} -i "${pattern}" -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 2M -auto-alt-ref 0 output.webm\n`);
  console.log(`    # ProRes 4444 with alpha (After Effects / Final Cut)`);
  console.log(`    ffmpeg -framerate ${config.fps} -i "${pattern}" -c:v prores_ks -pix_fmt yuva444p10le -profile:v 4 output.mov\n`);
  console.log(`    # MP4 no alpha (general use)`);
  console.log(`    ffmpeg -framerate ${config.fps} -i "${pattern}" -c:v libx264 -pix_fmt yuv420p output.mp4\n`);
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
