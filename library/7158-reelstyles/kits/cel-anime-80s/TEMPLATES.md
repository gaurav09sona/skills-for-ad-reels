# Cel anime 80s: starter files

Write these files into the film folder in the user's project, from this page, before you build a film.

Write `vertical.html` as `index.html` and `film-v.js` as `film.js` (9:16). For 16:9, set the stage to 1920x1080 and lay each shot out wide as `STYLE.md` describes.

They call helper functions that `STYLE.md` describes. Write the ones you need as small plain functions with the same names and arguments.
Scripts under `engine/`, `characters/` or `sets/` are not part of this plugin. The kind `'focus'` marks the main object of a shot.

### `templates/vertical.html`

````html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>cel anime vertical film</title>
  <style>
    @font-face { font-family: "Archivo Black"; font-weight: 400; font-display: block; src: url("fonts/ArchivoBlack-Regular.ttf") format("truetype"); }
    html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0b0820; }
    #c { display: block; width: 1080px; height: 1920px; }
  </style>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
  <script>window.__timelines = window.__timelines || {};</script>
</head>
<body>
  <!-- 1080 x 1920 (9:16). data-duration must equal DUR in film.js (copy film-v.js to film.js) -->
  <div id="root" data-composition-id="main" data-start="0" data-duration="34" data-width="1080" data-height="1920">
    <canvas id="c" width="1080" height="1920"></canvas>
    <!-- sound: add an <audio> clip here, see RENDER.md -->
  </div>
  <script src="engine/runtime.js"></script>
  <script src="engine/safe.js"></script>   <!-- vertical layout guard: auto subtitle placement, end card, layout QA (tools/layout-check.mjs) -->
  <script src="engine/cel.js"></script>
  <script src="engine/post.js"></script>
  <script src="sets/city.js"></script>
  <script src="characters/courier.js"></script>
  <script src="film.js"></script>
</body>
</html>
````

### `templates/film-v.js`

````js
// =====================================================================
//  templates/film-v.js: a 34 s 1080 x 1920 (9:16) Short, "Night Courier: a tape before dawn". Copy to film.js next to vertical.html
//  (as index.html). Camera ~ [540, 960, 1.0-1.06], so world = screen; every set over-draws -200..1280 x -200..2120.
//  Layout guard (engine/safe.js): the rider tracks hero + face, the close-ups track their key object; subtitles land above the
//  head by themselves (labelY); a new picture every 2 s (keys/slots of 2.0 s, a set shot never follows a set shot of the same
//  set); endCard() over the running payoff shot. Run tools/vcheck.sh out.mp4 after the render.
//  Sets (5 + close-ups): NEON STREET (vcity) · SODIUM TUNNEL · MOON BRIDGE · SKYWAY (searchlights) · DAWN (sun + radio mast)
//  Close-ups (key objects): the tape in her glove · the eye (pink / moon / gold light) · the wrist watch · the tape going into the deck
//  Rider framing: MED s 1.4, ground y 1790 (whole rider ~45%, the street reads) · BIG s 1.8, ground y 1840 (medium-wide)
// =====================================================================
const DUR = 34.0;
SUBBOX.size = 72;   // vertical: subtitles are auto-placed above the rider's head (engine/post.js + labelY), x 108-918

const push = (t0, z0 = 1.0, z1 = 1.05, y0 = 960, y1 = 945) => (t) => { const k = EZ.io(seg(t, t0, t0 + 2)); return [540, lerp(y0, y1, k), lerp(z0, z1, k)]; };
const MED = (t) => courierRide(520 + Math.sin(t * 1.3) * 8, 1790, 1.4, t);   // wide: the whole rider on the road at ~45%, the set around her (owner 11-02: wide, not a crop)
const BIG = (t) => courierRide(530 + Math.sin(t * 1.1) * 5, 1840, 1.8, t);   // medium-wide beat

// ---- sets ------------------------------------------------------------------------------------------------------------
// NEON STREET: skyline on top, shopfronts + signs in the middle, wet road at the bottom (plates painted once, slid)
function vcity(t, spd = 1, hush = 0) {
  const c = ctx;
  c.save(); c.translate(0, -420); c.scale(1.4, 1.4); farPlate(t * 55 * spd); c.restore();
  c.save(); c.translate(0, 230); c.scale(1.25, 1.25); midPlate(t * 420 * spd); c.restore();
  c.save(); c.translate(0, 230); c.scale(1.25, 1.25); signs(t * 420 * spd, t); c.restore();
  if (hush) { c.fillStyle = `rgba(8,4,30,${hush})`; c.fillRect(-200, -200, W + 400, 1400); }
  c.save(); c.filter = 'blur(5px)'; slide(ROAD, t * 1100 * spd, 1200, 2.3, 14); c.restore();
  signSpill(t * 420 * spd, 1210);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let row = 0; row < 3; row++) for (let i = 0; i < 4; i++) {
    const y = 1800 + row * 90, x = mod(i * 520 - t * (1500 + row * 500) * spd, 2080) - 300, w = 150 + row * 50;
    c.globalAlpha = 0.16 + row * 0.07; c.fillStyle = row % 2 ? '#c9f6ff' : '#ffd27a'; c.fillRect(x, y, w, 8 + row * 4);
  }
  c.restore();
  ripples(t, 1300, 2000, 30);
  rain(t, 300, 0.3);
}
// SODIUM TUNNEL: amber lamps whip past on the ceiling, tiled wall seams stream, lamp streaks on the road
function vtunnel(t, spd = 1) {
  const c = ctx, g = c.createLinearGradient(0, 0, 0, 1920);
  [[0, '#0d0406'], [0.22, '#3a160c'], [0.6, '#5a2412'], [0.85, '#1c0a0a'], [1, '#0a0406']].forEach(([o, col]) => g.addColorStop(o, col));
  c.fillStyle = g; c.fillRect(-200, -200, W + 400, 2320);
  c.fillStyle = 'rgba(255,170,90,0.13)';
  for (let i = 0; i < 12; i++) c.fillRect(mod(i * 170 - t * 1900 * spd, 2040) - 300, 560, 8, 1100);   // tile seams
  c.fillStyle = '#7a3418'; c.fillRect(-200, 1180, W + 400, 70); c.fillStyle = 'rgba(255,200,120,0.35)'; c.fillRect(-200, 1180, W + 400, 5);
  for (let row = 0; row < 2; row++) for (let i = 0; i < 6; i++) {
    const x = mod(i * 380 + row * 190 - t * (2400 + row * 900) * spd, 2280) - 600, y = 280 + row * 150;
    c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = '#ffc070'; c.fillRect(x, y, 210, 26); c.restore();
    glow(x + 105, y + 13, 280, 'rgba(255,140,50,0.9)', 0.45);
  }
  c.fillStyle = '#140808'; c.fillRect(-200, 1660, W + 400, 460);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 8; i++) { const x = mod(i * 300 - t * 2600 * spd, 2400) - 600; c.globalAlpha = 0.4; c.fillStyle = i % 3 ? '#ff9a40' : '#ffe0a0'; c.fillRect(x, 1720 + (i % 3) * 70, 240, 10 + (i % 2) * 6); }
  c.restore();
}
// MOON BRIDGE: blue night, a big moon, bridge towers and cables sweeping past, railing posts, water far below
function vbridge(t, spd = 1) {
  const c = ctx, g = c.createLinearGradient(0, 0, 0, 1920);
  [[0, '#040b26'], [0.45, '#0f2f63'], [0.75, '#2a5f96'], [1, '#081a3a']].forEach(([o, col]) => g.addColorStop(o, col));
  c.fillStyle = g; c.fillRect(-200, -200, W + 400, 2320);
  const r = RNG(41); c.fillStyle = '#e8f4ff';
  for (let i = 0; i < 70; i++) { const x = r() * W, y = r() * 1100, tw = 0.4 + 0.6 * Math.abs(Math.sin(t * 3 + i)); c.globalAlpha = tw; c.fillRect(x, y, 3, 3); }
  c.globalAlpha = 1;
  glow(760, 420, 420, 'rgba(200,230,255,0.9)', 0.5);
  cel(circ(760, 420, 150), { fill: '#f4f0dc', sh: '#c9c6e8', hi: '#ffffff', line: '#5a6aa0', lw: 3, d: 18 });
  c.fillStyle = 'rgba(160,190,230,0.35)'; c.beginPath(); c.arc(720, 390, 30, 0, TAU); c.arc(800, 470, 20, 0, TAU); c.fill();
  for (let i = 0; i < 40; i++) { c.fillStyle = i % 3 ? '#ffd27a' : '#9fe9ff'; c.globalAlpha = 0.7; c.fillRect(mod(i * 61 - t * 40, W + 100) - 50, 1480 + (i % 4) * 9, 6, 6); }   // far shore lights
  c.globalAlpha = 1;
  for (let k = 0; k < 2; k++) {   // towers + fanning cables, whipping left
    const x = mod(k * 1100 - t * 900 * spd, 2200) - 400;
    c.fillStyle = '#0a1636'; c.fillRect(x - 40, 120, 80, 1600);
    c.fillStyle = 'rgba(120,200,255,0.4)'; c.fillRect(x - 40, 120, 8, 1600);
    c.strokeStyle = '#a8d8ff'; c.globalAlpha = 0.55; c.lineWidth = 4;
    for (let j = 1; j <= 6; j++) { c.beginPath(); c.moveTo(x, 160 + j * 30); c.lineTo(x - j * 170, 1560); c.moveTo(x, 160 + j * 30); c.lineTo(x + j * 170, 1560); c.stroke(); }
    c.globalAlpha = 1;
  }
  c.fillStyle = '#0c1a3c'; c.fillRect(-200, 1560, W + 400, 18);
  for (let i = 0; i < 12; i++) { const x = mod(i * 120 - t * 2200 * spd, 1440) - 180; c.fillStyle = '#0c1a3c'; c.fillRect(x, 1560, 16, 140); c.fillStyle = 'rgba(160,220,255,0.5)'; c.fillRect(x, 1560, 4, 140); }
  c.fillStyle = '#071230'; c.fillRect(-200, 1700, W + 400, 420);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 6; i++) { const x = mod(i * 340 - t * 2600 * spd, 2040) - 500; c.globalAlpha = 0.35; c.fillStyle = '#9fe9ff'; c.fillRect(x, 1760 + (i % 3) * 60, 260, 9); }
  c.restore();
}
// SKYWAY: the far skyline shifted to violet-green, three searchlights sweeping, tail-light streaks on an elevated road
function searchlight(t, x, y, col, ph = 0) {
  const c = ctx, a = -Math.PI / 2 + Math.sin(t * 0.8 + ph) * 0.5, L = 1700, sp = 0.09;
  c.save(); c.globalCompositeOperation = 'lighter';
  const g = c.createLinearGradient(x, y, x + Math.cos(a) * L, y + Math.sin(a) * L); g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.globalAlpha = 0.32; c.fillStyle = g; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a - sp) * L, y + Math.sin(a - sp) * L); c.lineTo(x + Math.cos(a + sp) * L, y + Math.sin(a + sp) * L); c.closePath(); c.fill();
  c.restore();
}
function vskyway(t, spd = 1) {
  const c = ctx;
  c.save(); c.filter = 'hue-rotate(-70deg) saturate(1.25)'; c.translate(0, -230); c.scale(1.8, 1.8); farPlate(t * 90 * spd); c.restore();
  searchlight(t, 160, 1500, 'rgba(80,255,190,0.9)'); searchlight(t, 900, 1450, 'rgba(50,230,255,0.9)', 2); searchlight(t, 560, 1550, 'rgba(255,120,220,0.8)', 4);
  c.fillStyle = '#120a2c'; c.fillRect(-200, 1600, W + 400, 520);
  c.fillStyle = '#2a1a5e'; c.fillRect(-200, 1600, W + 400, 30); c.fillStyle = 'rgba(80,255,190,0.6)'; c.fillRect(-200, 1600, W + 400, 4);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 9; i++) { const x = mod(i * 260 - t * 3000 * spd, 2340) - 600; c.globalAlpha = 0.5; c.fillStyle = i % 2 ? '#ff3a5a' : '#fff4d6'; c.fillRect(x, 1680 + (i % 3) * 80, 300, 8); }
  c.restore();
}
// DAWN: violet to gold sky, the sun coming up behind the skyline, the radio mast blinking, gold road
function vdawn(t, lt) {
  const c = ctx, g = c.createLinearGradient(0, 0, 0, 1700);
  [[0, '#2a1a5e'], [0.4, '#a1278f'], [0.66, '#ff7a59'], [0.86, '#ffd27a'], [1, '#fff1d6']].forEach(([o, col]) => g.addColorStop(o, col));
  c.fillStyle = g; c.fillRect(-200, -200, W + 400, 2320);
  const sy = 1380 - EZ.o2(seg(t, 28, 34)) * 160;
  glow(560, sy, 700, 'rgba(255,220,140,1)', 0.7);
  cel(circ(560, sy, 230), { fill: '#fff1b0', sh: '#ffd27a', hi: '#ffffff', line: null, d: 16 });
  c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = 0.18; c.fillStyle = '#fff1b0';
  for (let i = 0; i < 12; i++) { const a = i * TAU / 12 + t * 0.15; c.beginPath(); c.moveTo(560, sy); c.lineTo(560 + Math.cos(a - 0.05) * 1600, sy + Math.sin(a - 0.05) * 1600); c.lineTo(560 + Math.cos(a + 0.05) * 1600, sy + Math.sin(a + 0.05) * 1600); c.fill(); }
  c.restore();
  const r = RNG(53); let bx = -100 - mod(t * 60, 200);
  while (bx < W + 200) { const w = 70 + r() * 120, h = 160 + r() * 380; c.fillStyle = '#3a1640'; c.fillRect(bx, 1560 - h, w, h + 100); c.fillStyle = 'rgba(255,190,120,0.5)'; c.fillRect(bx, 1560 - h, w, 3); bx += w + 8; }
  c.strokeStyle = '#2a0e30'; c.lineWidth = 9; c.beginPath(); c.moveTo(880, 1560); c.lineTo(940, 520); c.lineTo(1000, 1560); c.stroke();   // radio mast
  c.lineWidth = 5; for (let y = 640; y < 1540; y += 110) { const k = (y - 520) / 1040; c.beginPath(); c.moveTo(940 - 60 * k, y); c.lineTo(940 + 60 * k, y + 110); c.stroke(); }
  if (Math.floor(t * 2) % 2) glow(940, 515, 70, 'rgba(255,40,60,1)', 0.9);
  c.fillStyle = '#2a1030'; c.fillRect(-200, 1640, W + 400, 480);
  c.save(); c.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 7; i++) { const x = mod(i * 330 - t * 1800, 2300) - 600; c.globalAlpha = 0.4; c.fillStyle = '#ffd27a'; c.fillRect(x, 1700 + (i % 3) * 70, 260, 10); }
  c.restore();
}

// ---- close-ups (key objects) ------------------------------------------------------------------------------------------
function bokeh(t, cols, n = 14) {
  const c = ctx, r = RNG(61);
  c.fillStyle = PAL.night; c.fillRect(-200, -200, W + 400, 2320);
  for (let i = 0; i < n; i++) glow(mod(r() * W - t * (80 + r() * 160), W + 400) - 200, r() * 1920, 140 + r() * 160, cols[i % cols.length], 0.55);
}
function glove(x0, y0, x1, y1) {   // coral sleeve + dark glove reaching into frame
  cel(limb([[x0, y0], [lerp(x0, x1, 0.6), lerp(y0, y1, 0.55)], [x1, y1]], 210, 170), { fill: PAL.coral, sh: PAL.coralSh, hi: PAL.coralHi, rim: PAL.pink, line: PAL.coralLn, lw: 6, d: 26 });
  cel(ell(x1, y1, 120, 95, -0.5), { fill: '#241f4e', sh: '#120f30', hi: '#5a50a8', line: '#0b0824', lw: 5, d: 16 });
}
// the cassette: shell, label, a window with two reels turning on ones
function tape(x, y, s, rot, t, label = 'DAWN MIX') {
  const c = ctx; c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s);
  if (typeof track === 'function') track('focus', -380, -240, 380, 240, 'tape');
  cel(poly([[-380, -240], [380, -240], [380, 240], [-380, 240]]), { fill: '#2a2670', sh: '#16134a', hi: '#6a62d0', rim: PAL.cyan, line: '#0b0824', lw: 6, d: 18 });
  cel(poly([[-330, -205], [330, -205], [330, 40], [-330, 40]]), { fill: PAL.cream, sh: '#e8c8a0', hi: '#ffffff', line: '#5a3a0a', lw: 4, d: 10,
    paint: (k) => { k.fillStyle = PAL.magenta; k.fillRect(-330, -205, 660, 34); k.fillStyle = PAL.cyan; k.fillRect(-330, -171, 660, 12); } });
  fitText(label, 0, -110, { size: 86, maxW: 560, fill: '#1a0f3e' });
  cel(poly([[-220, -20], [220, -20], [220, 120], [-220, 120]]), { fill: 'rgba(120,230,255,0.35)', hi: 'rgba(255,255,255,0.5)', line: '#0b0824', lw: 4, d: 8 });
  for (const rx of [-120, 120]) {
    cel(circ(rx, 50, 62), { fill: '#3a2a20', sh: '#1a100a', line: '#0b0824', lw: 3, d: 6 });
    c.save(); c.translate(rx, 50); c.rotate(t * 9 * (rx < 0 ? 1 : 1.3));
    for (let i = 0; i < 6; i++) { c.rotate(TAU / 6); c.fillStyle = '#fff1d6'; c.fillRect(14, -5, 20, 10); }
    c.restore(); cel(circ(rx, 50, 14), { fill: '#fff1d6', line: '#0b0824', lw: 3, d: 4 });
  }
  for (const [sx, sy] of [[-350, -212], [350, -212], [-350, 212], [350, 212], [0, 200]]) cel(circ(sx, sy, 12), { fill: PAL.brass, sh: '#a26d1e', line: '#5a3a0a', lw: 2, d: 4 });
  c.restore();
}
// the wrist watch: LCD minutes, the second colon blinking, light sweeping the glass
function watch(t, lt, mins) {
  const c = ctx, k = EZ.io(seg(lt, 0, 2)), cx = 540, cy = 1040;
  cel(ell(cx + 400, cy - 500, 160, 125, -0.9), { fill: '#241f4e', sh: '#120f30', hi: '#5a50a8', line: '#0b0824', lw: 5, d: 16 });   // the glove at the top of the forearm
  cel(limb([[cx - 360, cy + 460], [cx + 360, cy - 460]], 300, 300), { fill: PAL.coral, sh: PAL.coralSh, hi: PAL.coralHi, rim: PAL.pink, line: PAL.coralLn, lw: 6, d: 28 });   // the forearm under the watch
  c.save(); c.translate(cx, cy); c.rotate(-0.12 + 0.04 * k);
  if (typeof track === 'function') track('focus', -330, -330, 330, 330, 'watch');
  cel(poly([[-170, -520], [170, -520], [190, -280], [-190, -280]]), { fill: '#241f4e', sh: '#120f30', hi: '#5a50a8', line: '#0b0824', lw: 5, d: 12 });   // strap
  cel(poly([[-190, 280], [190, 280], [170, 520], [-170, 520]]), { fill: '#241f4e', sh: '#120f30', hi: '#5a50a8', line: '#0b0824', lw: 5, d: 12 });
  cel(circ(0, 0, 330), { fill: '#c9c1ff', sh: '#8f80d8', hi: '#ffffff', rim: PAL.cyan, line: PAL.bodyLn, lw: 6, d: 22 });
  cel(poly([[-250, -130], [250, -130], [250, 130], [-250, 130]]), { fill: '#9fd8b0', sh: '#6aa880', line: '#0b0824', lw: 5, d: 8 });
  const sec = Math.floor(lt * 2) % 2 ? ':' : ' ';
  fitText(`4${sec}${String(mins).padStart(2, '0')}`, 0, 8, { size: 210, maxW: 470, fill: '#14301e' });
  fitText('AM', 175, -95, { size: 34, fill: '#14301e' });
  c.restore();
  const bx = mod(lt * 700, 1400) - 200, g = c.createLinearGradient(bx - 120, 0, bx + 120, 0);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, 'rgba(255,255,255,0.22)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = g; c.beginPath(); c.arc(cx, cy, 330, 0, TAU); c.fill(); c.restore();
}
// the eye close-up: one eye in frame (the pair is wider than the tall frame), cheek with a sliding rain drop below
const EYS = 1.9;
function cheek(t) {
  const c = ctx, ex = 540, ey = 1000 + 20 * EYS;
  c.save(); c.translate(ex, ey); c.scale(EYS, EYS);
  c.fillStyle = 'rgba(185,106,130,0.62)'; c.beginPath(); c.moveTo(-230, 54); c.quadraticCurveTo(0, 150, 215, 40); c.quadraticCurveTo(0, 96, -230, 54); c.fill();
  c.fillStyle = 'rgba(255,90,110,0.36)'; c.beginPath(); c.ellipse(-60, 205, 250, 44, -0.08, 0, TAU); c.fill();
  c.fillStyle = '#b96a82'; c.beginPath(); c.moveTo(-420, 380); c.bezierCurveTo(-200, 300, 80, 330, 330, 420); c.lineTo(330, 900); c.lineTo(-420, 900); c.closePath(); c.fill();
  c.fillStyle = '#f6c2a6'; c.beginPath(); c.moveTo(-250, 300); c.quadraticCurveTo(-60, 250, 130, 290); c.quadraticCurveTo(-60, 276, -250, 300); c.fill();
  const u = mod(t * 0.55, 1), dy = 120 + u * 560, dx = -150 + Math.sin(u * 5) * 14;
  c.fillStyle = 'rgba(210,235,255,0.75)'; c.strokeStyle = '#8a2a56'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(dx, dy - 34); c.quadraticCurveTo(dx + 20, dy + 6, dx, dy + 18); c.quadraticCurveTo(dx - 20, dy + 6, dx, dy - 34); c.fill(); c.stroke();
  c.restore();
}
function eyeShot(t, tint) {
  courierEyes(540 + 300 * EYS, 1000, EYS, t);
  cheek(t);
  const c = ctx; c.save(); c.globalCompositeOperation = 'soft-light'; c.fillStyle = tint; c.fillRect(-200, -200, W + 400, 2320); c.restore();
  const bx = mod(t * 520, W + 800) - 400, g = c.createLinearGradient(bx - 200, 0, bx + 200, 0);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(0.5, tint); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = 0.25; c.fillStyle = g; c.fillRect(bx - 200, -200, 400, 2320); c.restore();
  rain(t, 120, 0.2);
}
// the deck: the tape slides into the slot, the ON AIR lamp lights
function deck(t, lt) {
  const c = ctx, k = EZ.io(seg(lt, 0.2, 1.2)), on = lt > 1.25;
  c.fillStyle = '#1a1030'; c.fillRect(-200, -200, W + 400, 2320);
  for (let i = 0; i < 9; i++) { c.fillStyle = i % 2 ? '#22163e' : '#1d1236'; c.fillRect(-200 + i * 170, -200, 170, 2320); }   // acoustic panels
  cel(poly([[300, 520], [780, 520], [780, 660], [300, 660]]), { fill: on ? '#ff2e4e' : '#4a1020', sh: on ? '#c41030' : '#300810', hi: on ? '#ff9aa8' : '#6a2030', line: '#0b0824', lw: 5, d: 10 });
  fitText('ON AIR', 540, 594, { size: 84, maxW: 420, fill: on ? '#fff4f4' : '#7a3040' });
  if (on) glow(540, 590, 420, 'rgba(255,40,70,1)', 0.55 + 0.1 * Math.sin(t * 20));
  tape(540, lerp(980, 1230, k), 0.95, 0, t * (on ? 1 : 0.2));
  cel(poly([[-200, 1330], [1280, 1330], [1280, 2120], [-200, 2120]]), { fill: '#3b2f86', sh: '#241a5e', hi: '#6f60d0', rim: PAL.cyan, line: PAL.bodyLn, lw: 6, d: 20 });
  cel(poly([[150, 1330], [930, 1330], [930, 1370], [150, 1370]]), { fill: '#08051a', line: '#0b0824', lw: 4, d: 4 });
  for (let i = 0; i < 10; i++) { const lv = on ? Math.abs(Math.sin(t * (7 + i) + i)) : 0.1; c.fillStyle = i < 7 ? '#32e6ff' : '#ff2e93'; c.globalAlpha = 0.4 + 0.6 * lv; c.fillRect(220 + i * 66, 1560 - lv * 120, 44, 20 + lv * 120); }
  c.globalAlpha = 1;
}

// ---- the film: 17 slots of 2 s; a set shot is always followed by a close-up or another set (a new picture every 2 s) ------
const SLOT = [
  ['street', 'med'], ['tape'], ['street', 'big'], ['eye', 'rgba(255,46,147,0.55)'], ['tunnel', 'med'], ['watch', 48], ['tunnel', 'big'],
  ['bridge', 'med'], ['eye', 'rgba(60,140,255,0.6)'], ['bridge', 'big'], ['skyway', 'med'], ['watch', 58], ['skyway', 'big'], ['deck'],
  ['eye', 'rgba(255,190,90,0.6)'], ['dawn', 'med', 4],
];
const SETS = { street: (t) => vcity(t), tunnel: (t) => vtunnel(t), bridge: (t) => vbridge(t), skyway: (t) => vskyway(t), dawn: (t, lt) => vdawn(t, lt) };
let tc = 0;
for (const [kind, a, len = 2] of SLOT) {
  const s0 = tc, s1 = Math.min(DUR, tc + len);
  if (SETS[kind]) {
    shot(s0, s1, (lt, t) => {
      SETS[kind](t, lt);
      if (a === 'big') { BIG(t); for (let i = 0; i < 3; i++) glow(mod(1300 - t * (1500 + i * 400) + i * 600, 2000) - 300, 1500 + i * 120, 200 + i * 40, i % 2 ? 'rgba(255,46,147,0.7)' : 'rgba(50,230,255,0.6)', 0.5); }
      else MED(t);
      if (kind === 'bridge') rain(t, 160, 0.22);
    }, a === 'big' ? push(s0, 1.0, 1.04, 960, 975) : push(s0, 1.0, 1.05));
  } else if (kind === 'tape') {
    shot(s0, s1, (lt, t) => { bokeh(t, ['rgba(255,46,147,0.8)', 'rgba(50,230,255,0.7)', 'rgba(255,198,90,0.6)']); glove(1250, 1900, 780, 1330); tape(540, 1060, 1.0, -0.1 + 0.05 * Math.sin(lt * 1.5), t); rain(t, 200, 0.25); }, push(s0, 1.0, 1.06, 960, 940));
  } else if (kind === 'watch') {
    shot(s0, s1, (lt, t) => { bokeh(t, ['rgba(50,230,255,0.8)', 'rgba(255,140,50,0.7)']); watch(t, lt, a); rain(t, 140, 0.22); }, push(s0, 1.0, 1.05, 960, 945));
  } else if (kind === 'eye') {
    shot(s0, s1, (lt, t) => eyeShot(t, a), (t) => { const k = EZ.io(seg(t, s0, s1)); return [540 + Math.sin(t * 1.7) * 6, lerp(1060, 1000, k), lerp(1.0, 1.08, k)]; });
  } else if (kind === 'deck') {
    shot(s0, s1, (lt, t) => deck(t, lt), push(s0, 1.0, 1.04, 960, 960));
  }
  tc = s1;
}

glitch(4.04, 0.18); glitch(8.04, 0.18); glitch(14.04, 0.18); glitch(20.04, 0.18); glitch(26.04, 0.2); glitch(30.04, 0.22);   // tape tears just after the cut: the whole-second frames stay clean
sub(0.15, 1.9, 'Dawn in 40 min.');
sub(2.2, 3.9, 'One tape.');
sub(4.2, 5.9, 'Live at five.');
sub(8.2, 9.9, 'Short cut.');
sub(10.2, 11.9, '12 minutes.');
sub(14.2, 15.9, 'The bridge.');
sub(20.2, 21.9, 'Almost there.');
sub(22.2, 23.9, '2 minutes.');
sub(26.2, 27.9, 'On air.');
sub(30.2, 31.9, 'Made it.');
endCard(DUR - 2, DUR);

mountFilm(DUR);
````
