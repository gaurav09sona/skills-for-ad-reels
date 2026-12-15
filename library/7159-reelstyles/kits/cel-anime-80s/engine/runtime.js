// =====================================================================
//  engine/runtime.js: frame clock for the 80s cel look inside a HyperFrames composition.
//  Classic scripts, no modules: every name is a global. Load order in index.html:
//  gsap -> engine/runtime.js -> engine/cel.js -> engine/post.js -> sets/city.js -> characters/courier.js -> film.js
//
//    shot(t0, t1, draw, cam)    register a shot; draw(t) paints the world; cam(t) -> [cx, cy, zoom] = world point at frame centre
//    flash(t, dur)              white flash over a cut (the tape-era "pop")
//    glitch(t, dur)             tracking-noise burst (tearing band + vertical hop)
//    sub(t0, t1, text)          tape subtitle, composited after grading (>= 40 px, fitted to the frame)
//    mountFilm(duration)        waits for the font, builds the paused GSAP timeline that paints at every seek. Call last.
//  A frame is a pure function of t: seeded RNG only, never Math.random / Date / performance.now.
// =====================================================================
// frame size = the canvas size: 1920 x 1080 (templates/index.html) or 1080 x 1920 (templates/vertical.html)
const _cv = document.getElementById('c');
const W = (_cv && _cv.width) || 1920, H = (_cv && _cv.height) || 1080, FPS = 30, TAU = Math.PI * 2;
// subtitle box: a vertical film moves it into the Shorts safe area (see STYLE.md, Vertical 9:16)
const SUBBOX = { x: W / 2, y: H - 112, maxW: W - 260, size: 56 };
const FONT = '"Archivo Black", "Arial Black", sans-serif';
const SERIF = FONT;   // engine/safe.js end card font
let ctx = null, TT = 0;

const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const ss = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
const EZ = {
  o2: (t) => 1 - (1 - clamp(t)) ** 2, o3: (t) => 1 - (1 - clamp(t)) ** 3, i2: (t) => clamp(t) ** 2,
  io: (t) => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2; },
  back: (t) => { t = clamp(t) - 1; return 1 + 2.70158 * t * t * t + 1.70158 * t * t; },
};
const mod = (a, n) => ((a % n) + n) % n;
function mulberry32(a) { return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
// limited animation: characters on twos (12 fps), performance beats on threes (8 fps); camera, light and rain on ones
const q12 = (t) => Math.floor(t * 12 + 1e-6) / 12;
const q8 = (t) => Math.floor(t * 8 + 1e-6) / 8;

const SHOTS = [], FLASHES = [], GLITCHES = [], SUBS = [];
function shot(t0, t1, draw, cam = null) { SHOTS.push({ t0, t1, draw, cam }); }
function flash(t, dur = 0.14) { FLASHES.push([t, dur]); }
function glitch(t, dur = 0.3) { GLITCHES.push([t, dur]); }
function sub(t0, t1, text, o = {}) { SUBS.push({ t0, t1, text, ...o }); }   // o.free: keep SUBBOX (no auto place above the head)
const shotAt = (t) => SHOTS.find((s) => t >= s.t0 && t < s.t1) || SHOTS[SHOTS.length - 1];

function renderFrame(t) {
  TT = t; if (typeof LAYOUT !== 'undefined') LAYOUT.length = 0;   // engine/safe.js: boxes of this frame
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none';
  ctx.fillStyle = PAL.ink; ctx.fillRect(0, 0, W, H);
  const s = shotAt(t);
  if (s) {
    const c = s.cam ? s.cam(t) : [W / 2, H / 2, 1];
    ctx.save();
    ctx.translate(W / 2, H / 2); ctx.scale(c[2], c[2]); ctx.translate(-c[0], -c[1]);
    s.draw(t - s.t0, t);
    ctx.restore();
  }
  if (typeof LAYOUT !== 'undefined') drawEnd();   // engine/safe.js end card, graded with the frame
  POST(t);
  if (typeof LAYOUT !== 'undefined') qaFrame();   // engine/safe.js layout QA (after the subtitles)
}

function mountFilm(duration, id = 'main') {
  ctx = document.getElementById('c').getContext('2d');
  SHOTS.sort((a, b) => a.t0 - b.t0);
  for (let i = 1; i < SHOTS.length; i++) if (Math.abs(SHOTS[i].t0 - SHOTS[i - 1].t1) > 1e-3) console.warn(`shot gap/overlap at ${SHOTS[i - 1].t1} -> ${SHOTS[i].t0}`);
  document.fonts.load('100px "Archivo Black"').then(() => {
    buildCity();
    const st = { t: 0 }, tl = gsap.timeline({ paused: true });
    tl.to(st, { t: duration, duration, ease: 'none', onUpdate: () => renderFrame(st.t) });
    renderFrame(0);
    window.__timelines[id] = tl;   // register only after the build (HyperFrames rule)
  });
}
