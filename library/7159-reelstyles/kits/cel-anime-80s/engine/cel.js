// =====================================================================
//  engine/cel.js: cel drawing helpers. Flat fill -> hard shadow crescent -> hard highlight crescent -> neon rim -> coloured outline.
//  Shading is automatic: clip to the shape and fill (shape minus shape shifted toward the light).
//  Palette is the kit's own (indigo night, violet, hot magenta, cyan, window gold, coral accent for the hero).
// =====================================================================
const PAL = {
  ink: '#0b0820', night: '#14102e', indigo: '#241552', violet: '#5b2bb8', plum: '#3a1a6e',
  magenta: '#ff2e93', pink: '#ff8fc0', cyan: '#32e6ff', ice: '#c9f6ff', gold: '#ffc65a', cream: '#fff1d6',
  coral: '#ff5a4e', coralSh: '#c42e4f', coralHi: '#ff9a80', coralLn: '#6e1236',
  skin: '#f4b899', skinSh: '#d98a82', skinHi: '#ffd9bf', skinLn: '#7a3a3a',
  hair: '#1f1a52', hairSh: '#120e38', hairHi: '#6e5cf0', hairLn: '#0b0826',
  body: '#ece6ff', bodySh: '#9d8fe0', bodyHi: '#ffffff', bodyLn: '#33206b',
  teal: '#18c6c6', rubber: '#1b1535', rubberHi: '#4a3d8a', brass: '#e0a23a',
};

// closed/open smooth path through points (quadratic through midpoints)
function smooth(pts, closed = true) {
  const p = new Path2D(), n = pts.length;
  if (closed) {
    p.moveTo((pts[n - 1][0] + pts[0][0]) / 2, (pts[n - 1][1] + pts[0][1]) / 2);
    for (let i = 0; i < n; i++) { const a = pts[i], b = pts[(i + 1) % n]; p.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); }
    p.closePath();
  } else {
    p.moveTo(pts[0][0], pts[0][1]);
    for (let i = 1; i < n - 1; i++) { const a = pts[i], b = pts[i + 1]; p.quadraticCurveTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); }
    p.lineTo(pts[n - 1][0], pts[n - 1][1]);
  }
  return p;
}
function poly(pts) { const p = new Path2D(); pts.forEach((q, i) => (i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1]))); p.closePath(); return p; }
// tapered limb / ribbon along a polyline: widths w0 -> w1 (w1 = 0 gives a sharp tip)
function limb(pts, w0, w1 = w0) {
  const L = [], R = [], n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)];
    let dx = b[0] - a[0], dy = b[1] - a[1]; const d = Math.hypot(dx, dy) || 1; dx /= d; dy /= d;
    const w = lerp(w0, w1, i / (n - 1)) / 2;
    L.push([pts[i][0] - dy * w, pts[i][1] + dx * w]); R.push([pts[i][0] + dy * w, pts[i][1] - dx * w]);
  }
  const p = new Path2D(); L.forEach((q, i) => (i ? p.lineTo(q[0], q[1]) : p.moveTo(q[0], q[1])));
  for (let i = n - 1; i >= 0; i--) p.lineTo(R[i][0], R[i][1]);
  p.closePath(); return p;
}
// a ribbon (hair lock, scarf): travelling sine, base at (x,y), heading angle a (radians), tip drifts like cloth
function ribbonPts(x, y, a, len, amp, t, freq = 9, phase = 0, n = 14) {
  const pts = [];
  for (let i = 0; i < n; i++) {
    const u = i / (n - 1), px = x + Math.cos(a) * len * u, py = y + Math.sin(a) * len * u;
    const off = Math.sin(t * freq - u * 5.2 + phase) * amp * u;
    pts.push([px - Math.sin(a) * off, py + Math.cos(a) * off]);
  }
  return pts;
}

// o: fill, sh (shadow), hi (highlight), rim (neon rim colour), line, lw, d (light offset px), paint(ctx) (flat details inside the shape), lx/ly light direction
function cel(path, o) {
  const c = ctx, d = o.d || 11, lx = o.lx ?? 0.75, ly = o.ly ?? -0.65;
  c.save();
  c.fillStyle = o.fill; c.fill(path);
  c.clip(path);
  if (o.paint) o.paint(c);
  const cres = (k) => { const p = new Path2D(); p.addPath(path); p.addPath(path, new DOMMatrix().translate(lx * d * k, ly * d * k)); return p; };
  const lit = (k) => { const p = new Path2D(); p.addPath(path); p.addPath(path, new DOMMatrix().translate(-lx * d * k, -ly * d * k)); return p; };
  if (o.sh) { c.fillStyle = o.sh; c.fill(cres(1), 'evenodd'); }
  if (o.hi) { c.fillStyle = o.hi; c.fill(lit(0.55), 'evenodd'); }
  if (o.rim) { c.fillStyle = o.rim; c.fill(lit(0.32), 'evenodd'); }
  c.restore();
  if (o.line !== null) { c.save(); c.strokeStyle = o.line || PAL.bodyLn; c.lineWidth = o.lw ?? 3; c.lineJoin = 'round'; c.lineCap = 'round'; c.stroke(path); c.restore(); }
}
function circ(x, y, r) { const p = new Path2D(); p.arc(x, y, r, 0, TAU); return p; }
function ell(x, y, rx, ry, rot = 0) { const p = new Path2D(); p.ellipse(x, y, rx, ry, rot, 0, TAU); return p; }

// additive light (backlit cel): radial glow, streak
function glow(x, y, r, col, a = 1) {
  const c = ctx, g = c.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.save(); c.globalCompositeOperation = 'lighter'; c.globalAlpha = a; c.fillStyle = g; c.fillRect(x - r, y - r, r * 2, r * 2); c.restore();
}
// seeded rng per name so painted plates are identical on every run
const RNG = (seed) => mulberry32(seed * 7919 + 13);

// text that is never smaller than MINPX (28) and never clipped: returns the width it used. size is a request, the box is the limit.
const MINPX = 28;
function fitText(str, x, y, o = {}) {
  const c = ctx; let size = Math.max(MINPX, o.size || 56);
  c.save(); c.font = `${o.italic ? 'italic ' : ''}${size}px ${FONT}`;
  let w = c.measureText(str).width;
  if (o.maxW && w > o.maxW) { size = Math.max(MINPX, Math.floor(size * o.maxW / w)); c.font = `${o.italic ? 'italic ' : ''}${size}px ${FONT}`; w = c.measureText(str).width; }
  if (o.maxW && w > o.maxW + 1) console.warn(`text "${str}" is wider than its box at the 28 px floor: widen the box`);
  c.textAlign = o.align || 'center'; c.textBaseline = 'middle';
  if (o.stroke) { c.lineJoin = 'round'; c.lineWidth = o.sw || 8; c.strokeStyle = o.stroke; c.strokeText(str, x, y); }
  c.fillStyle = o.fill || PAL.cream; c.fillText(str, x, y);
  c.restore(); return { w, size };
}
