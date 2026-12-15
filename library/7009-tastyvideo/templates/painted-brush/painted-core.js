// painted-core.js - the tastyvideo painted-brush engine (p5.js v2 in WEBGL mode + p5.brush v2).
//
// How a frame is made:
//   1. the paper texture is laid down, then the scene's drawWorld(t) paints shapes with p5.brush;
//   2. queued captions are drawn on a separate 2D layer and stamped into the painting (so later layers cover them);
//   3. the painting is copied to the visible #out canvas and a grain + vignette layer is multiplied over it.
// Determinism: p5's random() is re-seeded every frame from floor(t * BOIL_FPS), so outlines "boil" a few times a
// second but the same t always gives the same pixels. No Date.now(), no state carried between frames.
//
// Page API (used by render.mjs): window.snapshot(t) -> data URL, window.contactSheet(times, cols, w) -> {url, ms[]},
// window.gpuName(), and window.ready once fonts are loaded.

// ============ settings a scene may override at the top of its file ============
const W = 1920, H = 1080, TAU = Math.PI * 2;
let BPM = 96, FIRST_BEAT = 0, BOIL_FPS = 12, DUR = 4;
const URLQ = new URLSearchParams(location.search);
const HEADLESS = URLQ.has('render');

// A small named palette. Nothing is pure black or pure white.
const PAL = {
  paper: '#F2EADB', ink: '#2A2431', cream: '#FCF3E1',
  ochre: '#E3A63D', coral: '#E0765A', rose: '#DA7F95', sap: '#6FA05C', teal: '#3E9893', indigo: '#33407A', sky: '#93C2E2'
};

// ============ numbers ============
const clamp = (v, lo = 0, hi = 1) => Math.max(lo, Math.min(hi, v));
const lerp = (from, to, u) => from + (to - from) * u;
const span = (t, start, end) => clamp((t - start) / (end - start));           // 0..1 progress through [start, end]
const ease = u => { u = clamp(u); return u * u * (3 - 2 * u); };              // smoothstep
const easeOut = u => 1 - Math.pow(1 - clamp(u), 3);                          // cubic ease-out
const overshoot = (u, k = 1.8) => { u = clamp(u) - 1; return 1 + (k + 1) * u * u * u + k * u * u; };  // back-out
const fract = v => v - Math.floor(v);
const hash01 = n => { const v = Math.sin(n * 91.7 + 47.3) * 24634.6345; return v - Math.floor(v); };

// Interpolate a keyed track: keyed(t, [[t0, v0], [t1, v1], ...], curve). Values are numbers or equal-length arrays.
function keyed(t, keys, curve = ease) {
  const last = keys.length - 1;
  if (t <= keys[0][0]) return keys[0][1];
  if (t >= keys[last][0]) return keys[last][1];
  let i = 1;
  while (keys[i][0] <= t) i++;
  const [ta, va] = keys[i - 1], [tb, vb] = keys[i], u = curve((t - ta) / (tb - ta));
  return typeof va === 'number' ? lerp(va, vb, u) : va.map((v, j) => lerp(v, vb[j], u));
}

// Blend two #rrggbb colours.
function blendHex(c1, c2, u) {
  const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
  const a = rgb(c1), b = rgb(c2);
  return '#' + a.map((v, i) => Math.round(lerp(v, b[i], clamp(u))).toString(16).padStart(2, '0')).join('');
}

// ============ musical time ============
const beatLen = () => 60 / BPM;
const beatTime = n => FIRST_BEAT + n * beatLen();                   // when beat n lands
const beatPos = t => (t - FIRST_BEAT) / beatLen();                  // fractional beat count at t
const beatPulse = (t, k = 6) => Math.exp(-fract(beatPos(t)) * k);         // 1 on each beat, then decays
const eighthPulse = (t, k = 6) => Math.exp(-fract(beatPos(t) * 2) * k);   // same on eighth notes
const decay = (t, t0, k = 6) => (t < t0 ? 0 : Math.exp(-(t - t0) * k));   // 0 before t0, 1 at t0, then decays
// Hold, then a fast ease-out move lasting `dur` (a sixteenth note by default), then hold.
const snap = (t, t0, dur = beatLen() / 4) => easeOut(span(t, t0, t0 + dur));
// Seeded camera shake that picks a new offset 24 times a second.
function shake(t, amount) {
  const tick = Math.floor(t * 24);
  return [(hash01(tick + .31) * 2 - 1) * amount, (hash01(tick + 7.77) * 2 - 1) * amount];
}
// Per-point wobble for hand-drawn outlines (uses p5 random(), which the frame loop re-seeds).
const wobble = amt => (amt ? (random() * 2 - 1) * amt : 0);

// ============ camera ============
// cameraOn(cx, cy, zoom, rot) puts world point (cx, cy) at the centre of the screen; always pair with cameraOff().
let VIEW = null;
function cameraOn(cx = W / 2, cy = H / 2, zoom = 1, rot = 0) {
  push();
  translate(W / 2, H / 2); rotate(rot); scale(zoom); translate(-cx, -cy);
  VIEW = { cx, cy, zoom, rot };
}
function cameraOff() { pop(); VIEW = null; }
function viewToScreen(x, y) {
  if (!VIEW) return [x, y];
  const { cx, cy, zoom, rot } = VIEW, cs = Math.cos(rot), sn = Math.sin(rot);
  const dx = (x - cx) * zoom, dy = (y - cy) * zoom;
  return [W / 2 + dx * cs - dy * sn, H / 2 + dx * sn + dy * cs];
}

// ============ outlines as point lists ============
// eight points walking clockwise round a box: corners and edge midpoints
const BOX_WALK = [[0, 0], [.5, 0], [1, 0], [1, .5], [1, 1], [.5, 1], [0, 1], [0, .5]];
function boxPts(x, y, w, h, wob = 0) {
  return BOX_WALK.map(([u, v]) => { const px = x + u * w + wobble(wob); return [px, y + v * h + wobble(wob)]; });
}
function ovalPts(cx, cy, rx, ry, n = 28, wob = 0, rot = 0) {
  const out = [];
  for (let i = 0; i < n; i++) {
    const a = rot + i / n * TAU, px = cx + Math.cos(a) * rx + wobble(wob);
    out.push([px, cy + Math.sin(a) * ry + wobble(wob)]);
  }
  return out;
}
function roundBoxPts(x, y, w, h, r, wob = 0) {
  const out = [];
  const corners = [[x + w - r, y + r, -Math.PI / 2], [x + w - r, y + h - r, 0], [x + r, y + h - r, Math.PI / 2], [x + r, y + r, Math.PI]];
  for (const [cx, cy, start] of corners) {
    for (let i = 0; i <= 5; i++) {
      const a = start + i / 5 * Math.PI / 2, px = cx + Math.cos(a) * r + wobble(wob);
      out.push([px, cy + Math.sin(a) * r + wobble(wob)]);
    }
  }
  return out;
}
function starPts(cx, cy, r, inner = .4, n = 5, rot = -Math.PI / 2) {
  const out = [];
  for (let i = 0; i < n * 2; i++) {
    const a = rot + i * Math.PI / n, rr = i % 2 ? r * inner : r;
    out.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]);
  }
  return out;
}

// ============ painting with p5.brush ============
function traceShape(pts, curv) {
  brush.beginShape(curv);
  for (const [x, y] of pts) brush.vertex(x, y);
  brush.endShape(true);
}
function clearBodyModes() { brush.noWash(); brush.noFill(); brush.noHatch(); }

// daub(pts, opts): paint one shape in up to four passes, outline always last.
//   body:    wash (flat colour, washOp) / fill (watercolour: fillOp, bleed, tex, border) / hatch {d, a, b, c, w}
//   outline: ink colour (null = none), sw stroke weight, br brush name; curv > 0 smooths through the points.
function daub(pts, opts = {}) {
  const { wash, fill, hatch, curv } = opts;
  if (wash || fill || hatch) {
    brush.noStroke();
    if (wash) brush.wash(wash, opts.washOp ?? 255); else brush.noWash();
    if (fill) {
      brush.fill(fill, opts.fillOp ?? 160);
      brush.fillBleed(opts.bleed ?? .1);
      brush.fillTexture(opts.tex ?? .4, opts.border ?? .35);
    } else brush.noFill();
    if (hatch) {
      brush.hatch(hatch.d, hatch.a, { rand: .15 });
      brush.hatchStyle(hatch.b || 'HB', hatch.c || PAL.ink, hatch.w || 1);
    } else brush.noHatch();
    if (curv) traceShape(pts, curv); else brush.polygon(pts);
  }
  if (opts.ink !== null) {
    clearBodyModes();
    brush.set(opts.br || 'nib', opts.ink || PAL.ink, opts.sw ?? 1);
    traceShape(pts, curv || 0);
  }
}
// An open pen stroke along a spline.
function penLine(pts, sw = 1, col = PAL.ink, br = 'nib', curv = .5) {
  clearBodyModes();
  brush.set(br, col, sw);
  brush.spline(pts, curv);
}

// ============ screen-space effects (call after cameraOff) ============
const FULL_FRAME = () => boxPts(-60, -60, W + 120, H + 120);
// A partial flash: keep strength <= .35 or limit it to a region; a full-frame white washes the picture out.
function flash(strength, col = PAL.cream, region = null) {
  if (strength > .01) daub(region || FULL_FRAME(), { wash: col, washOp: 255 * clamp(strength), ink: null });
}
// Iris: cover everything outside a circle of radius r (r -> 0 closes it completely).
function iris(cx, cy, r, col = PAL.ink) {
  if (r < 4) { daub(FULL_FRAME(), { wash: col, ink: null }); return; }
  const wedges = 40, reach = 4000;
  for (let i = 0; i < wedges; i++) {
    const a0 = i / wedges * TAU - .01, a1 = (i + 1) / wedges * TAU + .01;
    const at = (a, rad) => [cx + Math.cos(a) * rad, cy + Math.sin(a) * rad];
    daub([at(a0, r), at(a1, r), at(a1, reach), at(a0, reach)], { wash: col, ink: null });
  }
}

// ============ captions (crisp canvas text, stamped into the painting so the grain sits on top) ============
let TEXTQ = [];
// caption(txt, x, y, size, color, opts): world coordinates unless opts.screen; follows the active camera.
function caption(txt, x, y, size, color, opts = {}) {
  if (VIEW && !opts.screen) {
    [x, y] = viewToScreen(x, y);
    size *= VIEW.zoom;
    opts = { ...opts, rot: (opts.rot || 0) + VIEW.rot };
  }
  TEXTQ.push({ txt, x, y, size, color, ...opts });
}
// A word that springs in at t0, wiggles while it lives, and fades over its last quarter second.
function popWord(txt, x, y, size, color, t, t0, opts = {}) {
  const age = t - t0, life = opts.life ?? 1.4;
  if (age < 0 || age > life) return;
  const wiggle = Math.sin(age * 18) * .03 * (1 - age / life);
  caption(txt, x, y, size, color, { pop: span(age, 0, .22), rot: (opts.rot ?? -.06) + wiggle, alpha: 1 - span(age, life - .25, life), stroke: PAL.cream, ...opts });
}
function drawTextQueue(ctx) {
  for (const q of TEXTQ) {
    const k = q.pop != null ? overshoot(q.pop) : 1;
    if (k <= .01) continue;
    ctx.save();
    ctx.translate(q.x, q.y); ctx.rotate(q.rot || 0); ctx.scale(k, k);
    ctx.globalAlpha = q.alpha ?? 1;
    ctx.font = q.font || `${q.size}px "Permanent Marker", cursive`;
    ctx.textAlign = q.align || 'center'; ctx.textBaseline = 'middle';
    if (q.stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = q.size * .14; ctx.strokeStyle = q.stroke; ctx.strokeText(q.txt, 0, 0); }
    if (q.shadow !== false && !q.font) { ctx.fillStyle = PAL.ink; ctx.fillText(q.txt, q.size * .04, q.size * .05); }
    ctx.fillStyle = q.color; ctx.fillText(q.txt, 0, 0);
    ctx.restore();
  }
}
// Stamp the queued captions into the painting now. Anything painted afterwards (wipes, irises) covers them.
let textLayer = null;
function stampText() {
  if (!TEXTQ.length) return;
  textLayer.clear();
  drawTextQueue(textLayer.drawingContext);
  TEXTQ = [];
  push(); resetMatrix(); translate(-W / 2, -H / 2);
  // p5.brush holds watercolour work in a pending layer until its next fill composites. Painting an invisible
  // (opacity 1) triangle off-canvas makes the earlier strokes land before the text goes on top.
  brush.noStroke(); brush.noHatch(); brush.noWash();
  brush.fill(PAL.ink, 1); brush.fillBleed(0); brush.fillTexture(0, 0);
  brush.polygon([[-90, -90], [-80, -90], [-80, -80]]);
  brush.noFill();
  image(textLayer, 0, 0);
  pop();
}

// ============ paper and grain (seeded, built once in setup) ============
function parkMiller(seed) { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; }
let paperLayer = null, grainCanvas = null, outCanvas = null, outCtx = null;
function buildPaper(base = PAL.paper, mottle = .04, fibres = 1200) {
  const g = createGraphics(W, H); g.pixelDensity(1);
  const ctx = g.drawingContext, rnd = parkMiller(23);
  ctx.fillStyle = base; ctx.fillRect(0, 0, W, H);
  // soft stains
  for (let i = 0; i < 60; i++) {
    const x = rnd() * W, y = rnd() * H, r = 140 + rnd() * 380;
    const grad = ctx.createRadialGradient(x, y, 0, x, y, r);
    grad.addColorStop(0, `rgba(150,118,80,${mottle * rnd()})`); grad.addColorStop(1, 'rgba(150,118,80,0)');
    ctx.fillStyle = grad; ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  // short curved fibres
  ctx.lineWidth = 1;
  for (let i = 0; i < fibres; i++) {
    const x = rnd() * W, y = rnd() * H, len = 6 + rnd() * 24, dir = rnd() * TAU;
    ctx.strokeStyle = `rgba(105,85,60,${.03 + rnd() * .05})`;
    ctx.beginPath(); ctx.moveTo(x, y);
    ctx.quadraticCurveTo(x + Math.cos(dir + .6) * len / 2, y + Math.sin(dir + .6) * len / 2, x + Math.cos(dir) * len, y + Math.sin(dir) * len);
    ctx.stroke();
  }
  return g;
}
function buildGrain(amount = 30, vignette = .32) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const ctx = cv.getContext('2d'), rnd = parkMiller(9), img = ctx.createImageData(W, H), px = img.data;
  for (let i = 0; i < px.length; i += 4) {
    const v = 255 - (rnd() < .5 ? rnd() * rnd() * amount : 0);   // half the pixels get a small warm speck
    px[i] = v; px[i + 1] = v - 1; px[i + 2] = v - 3; px[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  if (vignette) {
    const grad = ctx.createRadialGradient(W / 2, H / 2, H * .45, W / 2, H / 2, H * 1.05);
    grad.addColorStop(0, 'rgba(255,255,255,0)'); grad.addColorStop(1, `rgba(120,95,70,${vignette})`);
    ctx.fillStyle = grad; ctx.fillRect(0, 0, W, H);
  }
  return cv;
}

// ============ brushes (registered after scaleBrushes, so these are not rescaled) ============
const BRUSHES = {
  nib:     { weight: 5,   scatter: .25, sharpness: .8,  grain: 40, opacity: 235, spacing: .2,  pressure: [1.15, .75], noise: .15 },
  nibFine: { weight: 2.6, scatter: .15, sharpness: .85, grain: 40, opacity: 230, spacing: .2,  pressure: [1.1, .8],   noise: .1 },
  bristle: { weight: 2,   scatter: .15, sharpness: .9,  grain: 12, opacity: 190, spacing: .25, pressure: [1.1, .7],   noise: .25 },
};
function registerBrushes() {
  for (const [name, p] of Object.entries(BRUSHES)) brush.add(name, { type: 'default', rotate: 'natural', ...p });
}

// ============ p5 lifecycle ============
let T = 0;
const FONT_FACES = ['100px "Permanent Marker"', '700 40px "Nunito"'];
async function setup() {
  createCanvas(W, H, WEBGL); pixelDensity(1); noLoop();
  brush.scaleBrushes(5);
  registerBrushes();
  paperLayer = buildPaper(); grainCanvas = buildGrain();
  textLayer = createGraphics(W, H); textLayer.pixelDensity(1);
  outCanvas = document.getElementById('out'); outCtx = outCanvas.getContext('2d');
  await Promise.all(FONT_FACES.map(f => document.fonts.load(f)));
  window.ready = true;
  if (!HEADLESS) attachScrubber();
}
function draw() {
  if (!window.ready) return;
  TEXTQ = []; VIEW = null;
  push(); translate(-W / 2, -H / 2);            // WEBGL origin is the centre; work in top-left pixel space
  randomSeed(1000 + (BOIL_FPS ? Math.floor(T * BOIL_FPS) : 0)); noiseSeed(77);
  image(paperLayer, 0, 0);
  drawWorld(T);
  stampText();
  pop();
}
function presentFrame() {
  const ctx = outCtx;
  ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1;
  ctx.drawImage(drawingContext.canvas, 0, 0, W, H);
  ctx.globalCompositeOperation = 'multiply'; ctx.drawImage(grainCanvas, 0, 0);
  ctx.globalCompositeOperation = 'source-over';
}
async function renderTime(t) { T = t; await redraw(); presentFrame(); }

window.snapshot = async (t, type = 'image/png', quality = .92) => { await renderTime(t); return outCanvas.toDataURL(type, quality); };
window.contactSheet = async (times, cols = 3, cellW = 640) => {
  const cellH = Math.round(cellW * H / W), sheet = document.createElement('canvas');
  sheet.width = cols * cellW; sheet.height = Math.ceil(times.length / cols) * cellH;
  const ctx = sheet.getContext('2d'), ms = [];
  for (const [i, t] of times.entries()) {
    const started = performance.now();
    await renderTime(t);
    ms.push(Math.round(performance.now() - started));
    const x = (i % cols) * cellW, y = Math.floor(i / cols) * cellH;
    ctx.drawImage(outCanvas, x, y, cellW, cellH);
    ctx.fillStyle = 'rgba(30,25,35,.7)'; ctx.fillRect(x, y, 84, 24);
    ctx.fillStyle = '#FCF3E1'; ctx.font = '15px sans-serif'; ctx.fillText(t.toFixed(2) + 's', x + 6, y + 17);
  }
  return { url: sheet.toDataURL('image/jpeg', .88), ms };
};
window.gpuName = () => {
  const gl = drawingContext, ext = gl.getExtension('WEBGL_debug_renderer_info');
  return ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);
};

// Interactive preview (non-headless): a range input scrubs time; only the latest requested time is rendered.
function attachScrubber() {
  const slider = document.getElementById('scrub'), label = document.getElementById('tt');
  slider.style.display = 'block'; slider.max = DUR;
  let pending = null, rendering = false;
  async function pump() {
    if (rendering) return;
    rendering = true;
    while (pending !== null) {
      const t = pending; pending = null;
      const started = performance.now();
      await window.snapshot(t);
      label.textContent = `${t.toFixed(2)} s · ${Math.round(performance.now() - started)} ms/frame`;
    }
    rendering = false;
  }
  slider.addEventListener('input', () => { pending = +slider.value; pump(); });
  pending = +(URLQ.get('t') || 0); slider.value = pending; pump();
}
