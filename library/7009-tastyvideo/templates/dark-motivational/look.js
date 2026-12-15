// look.js: the dark-motivational drawing kit. Dark room, clean shapes with a fixed hand wobble (no boil), the light grammar
// (phone blue = the pull, lamp amber = focus, red = the shadow's voice), narrator lines, notification bubbles, the
// session counter and the cinema bars.
(() => {
const { clamp, lerp } = U;
const L = window.LOOK = {};

L.C = {
  bg: '#0D0D10', bgMid: '#17171C', wall: '#141418', floor: '#101013', floorLine: '#3A3B43',
  prop: '#1F2027', prop2: '#2A2C35', prop3: '#363944', line: '#5E606B', lineHi: '#8A8C96',
  skin: '#E4E0D0', skinFar: '#A9A698', skinSh: '#CFC6B1', ink: '#0B0B0E',
  // the marker he puts on when he decides. Amber ties it to the focus light. A red headband on a cream bean, with a
  // black red-glowing double, is the signature of "DISCIPLINE" (Day One Films): use it only when the user asks to
  // match that film, and credit it (styles/dark-motivational.md, section 0)
  band: '#F2A93B',
  blue: '#4FC3F7', blueDeep: '#1E88E5', red: '#FF4A3D', redDeep: '#D7261E', redGlass: 'rgba(40,10,12,0.92)', amber: '#FFB547', amberDeep: '#FF9F2E',
  text: '#ECE8DE', textDim: '#A9A59B', paper: '#DCD6C6', paperLine: '#9C9688',
};

// Fixed per-shape wobble: the same seed always gives the same offsets, so lines are hand-drawn but never boil.
const wob = (seed, i, amp) => (U.hash(seed * 131 + i, seed) - 0.5) * 2 * amp;

// A closed wobbly path through points (Catmull-Rom smoothed).
L.closed = (c, pts, seed = 1, amp = 1.2) => {
  const q = pts.map((p, i) => [p[0] + wob(seed, i * 2, amp), p[1] + wob(seed, i * 2 + 1, amp)]);
  const n = q.length; c.beginPath();
  for (let i = 0; i < n; i++) {
    const p0 = q[(i - 1 + n) % n], p1 = q[i], p2 = q[(i + 1) % n], p3 = q[(i + 2) % n];
    if (!i) c.moveTo(p1[0], p1[1]);
    c.bezierCurveTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1]);
  }
  c.closePath();
};
// Rounded rectangle as points (for the wobble), r = corner radius.
L.rrPts = (x, y, w, h, r) => {
  r = Math.min(r, w / 2, h / 2); const out = [], k = 4;
  const corner = (cx, cy, a0) => { for (let i = 0; i <= k; i++) { const a = a0 + i / k * Math.PI / 2; out.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } };
  corner(x + w - r, y + r, -Math.PI / 2); corner(x + w - r, y + h - r, 0); corner(x + r, y + h - r, Math.PI / 2); corner(x + r, y + r, Math.PI);
  // extra points along long edges so the wobble has somewhere to live
  const res = [];
  for (let i = 0; i < out.length; i++) { const a = out[i], b = out[(i + 1) % out.length]; res.push(a);
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]), m = Math.floor(d / 90); for (let j = 1; j <= m; j++) res.push([lerp(a[0], b[0], j / (m + 1)), lerp(a[1], b[1], j / (m + 1))]); }
  return res;
};
L.shape = (c, pts, { fill, line, lw = 4, seed = 1, amp = 1.2 } = {}) => {
  L.closed(c, pts, seed, amp);
  if (fill) { c.fillStyle = fill; c.fill(); }
  if (line) { c.strokeStyle = line; c.lineWidth = lw; c.lineJoin = 'round'; c.stroke(); }
};
L.rrect = (c, x, y, w, h, r, o = {}) => L.shape(c, L.rrPts(x, y, w, h, r), o);
L.ellipse = (c, cx, cy, rx, ry, o = {}) => {
  const n = Math.max(10, Math.round((rx + ry) / 9)), pts = [];
  for (let i = 0; i < n; i++) { const a = i / n * U.TAU; pts.push([cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]); }
  L.shape(c, pts, o);
};
// An open wobbly line.
L.line = (c, pts, { col = L.C.line, lw = 4, seed = 2, amp = 1.0, cap = 'round' } = {}) => {
  const q = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1], m = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 60));
    for (let j = 0; j < m; j++) q.push([lerp(a[0], b[0], j / m), lerp(a[1], b[1], j / m)]); }
  q.push(pts[pts.length - 1]);
  c.beginPath(); q.forEach((p, i) => { const x = p[0] + (i && i < q.length - 1 ? wob(seed, i * 2, amp) : 0), y = p[1] + (i && i < q.length - 1 ? wob(seed, i * 2 + 1, amp) : 0); i ? c.lineTo(x, y) : c.moveTo(x, y); });
  c.strokeStyle = col; c.lineWidth = lw; c.lineCap = cap; c.lineJoin = 'round'; c.stroke();
};

// Light: additive radial pools. Only real light sources glow (phone, lamp, the Pull, sun).
L.glow = (c, x, y, r, col, a = 1, op = 'screen') => {
  if (a <= 0.001 || r <= 0) return;
  c.save(); c.globalCompositeOperation = op; c.globalAlpha = clamp(a);
  const g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, col); g.addColorStop(0.35, L.alpha(col, 0.45)); g.addColorStop(1, L.alpha(col, 0));
  c.fillStyle = g; c.fillRect(x - r, y - r, 2 * r, 2 * r); c.restore();
};
L.alpha = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };
L.mixHex = (h1, h2, k) => { const a = parseInt(h1.slice(1), 16), b = parseInt(h2.slice(1), 16);
  const ch = s => Math.round(lerp(a >> s & 255, b >> s & 255, clamp(k)));
  return '#' + ((1 << 24) | (ch(16) << 16) | (ch(8) << 8) | ch(0)).toString(16).slice(1); };

// The empty dark stage: wall with a soft lighter centre, floor, floor line. In world coordinates (call inside CAM).
L.stage = (c, { floorY = 880, x0 = -1200, x1 = 3200, wall = L.C.wall, floor = L.C.floor, cx = 960, cy = 520, lit = 0.6 } = {}) => {
  c.fillStyle = wall; c.fillRect(x0, -1200, x1 - x0, floorY + 1200);
  c.fillStyle = floor; c.fillRect(x0, floorY, x1 - x0, 2400);
  L.glow(c, cx, cy, 1100, '#24242B', lit, 'lighter');
  L.line(c, [[x0, floorY], [x1, floorY]], { col: L.C.floorLine, lw: 3, seed: 7, amp: 0.6 });
};
// Screen-space finish: vignette + cinema bars.
L.finish = (c, { bars = 96, vig = 0.75 } = {}) => {
  const g = c.createRadialGradient(960, 540, 300, 960, 540, 1150);
  g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(0,0,0,${vig})`);
  c.fillStyle = g; c.fillRect(0, 0, 1920, 1080);
  c.fillStyle = '#000'; c.fillRect(0, 0, 1920, bars); c.fillRect(0, 1080 - bars, 1920, bars);
};

// ---- text ----
L.FONT = { narr: '400 46px Kalam', narrB: '700 46px Kalam', count: '900 44px Nunito', ui: '600 33px Nunito', uiB: '800 33px Nunito', title: '700 150px Kalam' };
// Narrator line: fades in 0.4 s, holds still, fades out 0.25 s. a = 0..1 handled by caller via L.fadeAB.
L.fadeAB = (lt, t0, t1, fin = 0.4, fout = 0.25) => clamp((lt - t0) / fin) * clamp((t1 - lt) / fout);
L.narr = (c, str, a, { x = 960, y = 200, font = L.FONT.narr, col = L.C.text, align = 'center' } = {}) => {
  if (a <= 0.001) return;
  c.save(); c.globalAlpha = clamp(a); c.font = font; c.fillStyle = col; c.textAlign = align; c.textBaseline = 'middle';
  c.fillText(str, x, y); c.restore();
};
L.counter = (c, str, a = 1) => {
  if (a <= 0.001) return;
  c.save(); c.font = L.FONT.count; const w = c.measureText(str).width; c.globalAlpha = 0.6 * a; c.fillStyle = '#08080A';
  c.beginPath(); c.roundRect(130, 136, w + 40, 64, 16); c.fill(); c.restore();
  L.narr(c, str, a * 0.92, { x: 150, y: 169, font: L.FONT.count, col: '#C9C4B8', align: 'left' });
};

// Notification bubble (the shadow's voice): dark red glass rounded rectangle, app dot, text. k = pop progress (0..1, overshoot on scale only).
L.bubbleSize = (c, text, font = L.FONT.ui) => { c.save(); c.font = font; const w = c.measureText(text).width; c.restore(); return [text ? w + 112 : 72, 72]; };
L.bubble = (c, x, y, text, k, { font = L.FONT.ui, a = 1, anchor = 'center', seed = 3, glow = 1 } = {}) => {
  if (k <= 0) return null;
  const [w, h] = L.bubbleSize(c, text, font), sc = MO.EASE.pop(clamp(k)), al = clamp(k * 3) * a;
  const bx = anchor === 'left' ? x : anchor === 'right' ? x - w : x - w / 2, by = y - h / 2;
  c.save(); c.translate(bx + w / 2, y); c.scale(sc, sc); c.translate(-(bx + w / 2), -y); c.globalAlpha = al;
  L.glow(c, bx + w / 2, y, w * 0.7, L.C.redDeep, 0.35 * glow);
  L.rrect(c, bx, by, w, h, 22, { fill: L.C.redGlass, line: L.C.red, lw: 3, seed, amp: 0.6 });
  const ix = text ? bx + 38 : bx + w / 2;
  c.beginPath(); c.arc(ix, y, 13, 0, U.TAU); c.fillStyle = L.C.red; c.fill();
  c.beginPath(); c.arc(ix, y, 5, 0, U.TAU); c.fillStyle = '#3A0E0C'; c.fill();
  if (text) { c.font = font; c.fillStyle = '#FFE6E2'; c.textAlign = 'left'; c.textBaseline = 'middle'; c.fillText(text, bx + 66, y + 1); }
  c.restore();
  return { x0: bx, y0: by, x1: bx + w, y1: by + h };
};

// A popped bubble: red fragments flying out and fading, p = 0..1 over about 0.35 s.
L.burst = (c, x, y, p, { s = 1, seed = 9 } = {}) => {
  if (p <= 0 || p >= 1) return;
  const r = U.rng(seed); c.save(); c.globalAlpha = 1 - p; c.fillStyle = L.C.red; c.strokeStyle = L.C.red; c.lineWidth = 3 * s;
  c.beginPath(); c.arc(x, y, (14 + 60 * MO.cubicOut(p)) * s, 0, U.TAU); c.stroke();
  for (let i = 0; i < 9; i++) { const a = r() * U.TAU, d = (20 + 70 * r()) * MO.cubicOut(p) * s; c.fillRect(x + Math.cos(a) * d - 3, y + Math.sin(a) * d - 3, 6 * s, 6 * s); }
  c.restore();
};
// Big centred line (SESSION 1.), fades in, holds still.
L.big = (c, str, a, { x = 960, y = 230, size = 96 } = {}) => L.narr(c, str, a, { x, y, font: '900 ' + Math.round(size * 0.9) + 'px Nunito' });
})();
