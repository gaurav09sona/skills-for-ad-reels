// Procedural collage asset library (all generated, seeded)
export function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export function cv(w, h) { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; }
// value noise
const P = new Uint8Array(512); { const r = rng(7); const p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; }
const fade = t => t * t * (3 - 2 * t);
export function vnoise(x, y) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const h = (i, j) => P[(P[(xi + i) & 255] + yi + j) & 255] / 255; const u = fade(xf), v = fade(yf); return (h(0, 0) * (1 - u) + h(1, 0) * u) * (1 - v) + (h(0, 1) * (1 - u) + h(1, 1) * u) * v; }
export function fbm(x, y, o = 5) { let s = 0, a = 0.5, f = 1; for (let i = 0; i < o; i++) { s += a * vnoise(x * f, y * f); f *= 2.03; a *= 0.5; } return s; }

// sticker: white paper border + soft drop shadow
export function sticker(src, border = 7, shadow = true) {
  const pad = border + 26, c = cv(src.width + pad * 2, src.height + pad * 2), g = c.getContext('2d');
  const sil = cv(src.width, src.height), sg = sil.getContext('2d'); sg.drawImage(src, 0, 0); sg.globalCompositeOperation = 'source-in'; sg.fillStyle = '#fbfaf4'; sg.fillRect(0, 0, sil.width, sil.height);
  const ring = cv(c.width, c.height), rg = ring.getContext('2d');
  for (let a = 0; a < 24; a++) { const an = a / 24 * Math.PI * 2; rg.drawImage(sil, pad + Math.cos(an) * border, pad + Math.sin(an) * border); }
  rg.drawImage(sil, pad, pad);
  if (shadow) { g.save(); g.shadowColor = 'rgba(20,30,20,0.38)'; g.shadowBlur = 16; g.shadowOffsetX = 6; g.shadowOffsetY = 10; g.drawImage(ring, 0, 0); g.restore(); } else g.drawImage(ring, 0, 0);
  g.drawImage(src, pad, pad);
  // paper fibre
  const r = rng(src.width * 7 + src.height); g.globalCompositeOperation = 'source-atop'; g.globalAlpha = 0.06;
  for (let i = 0; i < 300; i++) { g.fillStyle = r() < .5 ? '#000' : '#fff'; g.fillRect(r() * c.width, r() * c.height, 1 + r() * 3, 1); }
  return c;
}

export function cloud(seed, w = 700, h = 420, opts = {}) {
  const c = cv(w, h), g = c.getContext('2d'), r = rng(seed);
  const blobs = []; const n = opts.n || 190;
  for (let i = 0; i < n; i++) {
    const u = r(); const x = w * (0.1 + 0.8 * u); const dome = Math.sin(Math.PI * u);
    const rad = h * (0.05 + 0.13 * (0.4 + 0.6 * dome) * (0.5 + r()));
    const top = h * 0.8 - dome * h * (0.25 + 0.4 * fbm(u * 4 + seed, seed, 3));
    const y = top + r() * (h * 0.8 - top) * 0.9 + rad * 0.2;
    blobs.push([x, y, rad]);
  }
  blobs.sort((a, b) => b[1] - a[1]);
  for (const [x, y, rad] of blobs) { const gr = g.createRadialGradient(x, y, 0, x, y, rad); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(.62, 'rgba(250,252,255,0.92)'); gr.addColorStop(1, 'rgba(240,246,255,0)'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill(); }
  g.globalCompositeOperation = 'source-atop';
  for (const [x, y, rad] of blobs) { const gr = g.createRadialGradient(x + rad * .35, y + rad * .55, 0, x + rad * .35, y + rad * .55, rad * .9); gr.addColorStop(0, 'rgba(120,145,190,0.20)'); gr.addColorStop(1, 'rgba(120,145,190,0)'); g.fillStyle = gr; g.fillRect(x - rad * 2, y - rad * 2, rad * 4, rad * 4); }
  for (const [x, y, rad] of blobs) { if (r() < .5) continue; const gr = g.createRadialGradient(x - rad * .3, y - rad * .4, 0, x - rad * .3, y - rad * .4, rad * .7); gr.addColorStop(0, 'rgba(255,252,240,0.35)'); gr.addColorStop(1, 'rgba(255,252,240,0)'); g.fillStyle = gr; g.fillRect(x - rad * 2, y - rad * 2, rad * 4, rad * 4); }
  const lg = g.createLinearGradient(0, h * 0.35, 0, h); lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(1, 'rgba(110,135,180,0.45)'); g.fillStyle = lg; g.fillRect(0, 0, w, h);
  g.globalCompositeOperation = 'destination-out'; const cut = g.createLinearGradient(0, h * .78, 0, h * .95); cut.addColorStop(0, 'rgba(0,0,0,0)'); cut.addColorStop(1, 'rgba(0,0,0,1)'); g.fillStyle = cut; g.fillRect(0, 0, w, h);
  return c;
}

export function skyGrad(g, W, H, top = '#2a74d8', mid = '#6fb2f2', hor = '#d6eeff', y0 = 0, y1 = H) {
  const lg = g.createLinearGradient(0, y0, 0, y1); lg.addColorStop(0, top); lg.addColorStop(0.55, mid); lg.addColorStop(1, hor); g.fillStyle = lg; g.fillRect(0, 0, W, H);
}

// rolling hill layer with grass texture + trees
export function hills(seed, w, h, baseY, amp, cols, trees = 0) {
  const c = cv(w, h), g = c.getContext('2d'), r = rng(seed);
  const ph = [r() * 6, r() * 6, r() * 6], f = [1.3 + r(), 3 + r() * 2, 7 + r() * 3];
  const yAt = x => baseY - amp * (0.55 * Math.sin(x / w * Math.PI * f[0] + ph[0]) + 0.3 * Math.sin(x / w * Math.PI * f[1] + ph[1]) + 0.12 * Math.sin(x / w * Math.PI * f[2] + ph[2]));
  g.beginPath(); g.moveTo(0, h); for (let x = 0; x <= w; x += 8) g.lineTo(x, yAt(x)); g.lineTo(w, h); g.closePath();
  const lg = g.createLinearGradient(0, baseY - amp, 0, h); lg.addColorStop(0, cols[0]); lg.addColorStop(0.45, cols[1]); lg.addColorStop(1, cols[2]); g.fillStyle = lg; g.fill();
  g.save(); g.clip();
  // mottled light
  for (let i = 0; i < 160; i++) { const x = r() * w, y = baseY - amp + r() * (h - baseY + amp), rr = 40 + r() * 160; const gr = g.createRadialGradient(x, y, 0, x, y, rr); const lit = r() < .5; gr.addColorStop(0, lit ? 'rgba(230,255,140,0.18)' : 'rgba(10,50,10,0.16)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  // grass strokes
  g.lineCap = 'round';
  for (let i = 0; i < w * h / 260; i++) { const x = r() * w, y0 = yAt(x), y = y0 + Math.pow(r(), 0.7) * (h - y0); const d = (y - y0) / (h - y0 + 1); const L = 3 + d * 14 * r(); g.strokeStyle = `hsla(${85 + r() * 40},${45 + r() * 30}%,${18 + r() * 34}%,${0.35 + r() * 0.4})`; g.lineWidth = 0.8 + d * 1.8; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - .5) * L * .6, y - L); g.stroke(); }
  g.restore();
  for (let i = 0; i < trees; i++) { const x = r() * w, y = yAt(x) + 4 + r() * 20, s = 14 + r() * 26; tree(g, x, y, s, r); }
  return { c, yAt };
}
function tree(g, x, y, s, r) {
  g.fillStyle = '#3b2a1c'; g.fillRect(x - s * .06, y - s * .6, s * .12, s * .6);
  const pine = r() < .5;
  if (pine) { for (let k = 0; k < 3; k++) { g.fillStyle = ['#183d22', '#1f4d29', '#26602f'][k]; g.beginPath(); g.moveTo(x, y - s * (2.2 - k * .45)); g.lineTo(x - s * (.55 - k * .1), y - s * (0.6 + k * .35)); g.lineTo(x + s * (.55 - k * .1), y - s * (0.6 + k * .35)); g.fill(); } }
  else for (let k = 0; k < 9; k++) { const a = r() * 6.28, d = r() * s * .45; g.fillStyle = `hsl(${95 + r() * 30},${40 + r() * 20}%,${18 + r() * 18}%)`; g.beginPath(); g.arc(x + Math.cos(a) * d, y - s * 1.1 + Math.sin(a) * d * .8, s * (.35 + r() * .25), 0, 7); g.fill(); }
}

export function flower(kind, R, seed = 1) {
  const c = cv(R * 2.4, R * 2.4), g = c.getContext('2d'), r = rng(seed), cx = c.width / 2, cy = c.height / 2;
  const petals = (n, len, wid, col, col2) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2 + r() * .15; g.save(); g.translate(cx, cy); g.rotate(a); const lg = g.createLinearGradient(0, 0, len, 0); lg.addColorStop(0, col2); lg.addColorStop(1, col); g.fillStyle = lg; g.beginPath(); g.ellipse(len * .55, 0, len * .5, wid * (0.8 + r() * .3), 0, 0, 7); g.fill(); g.restore(); } };
  if (kind === 'daisy') { petals(16, R, R * .17, '#ffffff', '#e8e8e0'); disc(g, cx, cy, R * .3, '#ffcc22', '#d48a00', r); }
  else if (kind === 'cosmos') { petals(8, R, R * .34, '#ffb21a', '#ff7a00'); disc(g, cx, cy, R * .22, '#ffe066', '#b85c00', r); }
  else if (kind === 'corn') { for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; g.save(); g.translate(cx, cy); g.rotate(a); g.fillStyle = i % 2 ? '#3a5cff' : '#2440d8'; g.beginPath(); g.moveTo(0, 0); g.lineTo(R * .9, -R * .22); g.lineTo(R * 1.02, -R * .08); g.lineTo(R * .92, 0); g.lineTo(R * 1.02, R * .1); g.lineTo(R * .9, R * .22); g.fill(); g.restore(); } disc(g, cx, cy, R * .2, '#1b2a8a', '#0a1040', r); }
  else if (kind === 'poppy') { petals(5, R, R * .55, '#ff4422', '#c81808'); disc(g, cx, cy, R * .2, '#2a1a10', '#000', r); }
  else if (kind === 'lav') { petals(6, R, R * .4, '#c9b4ff', '#8f75e8'); disc(g, cx, cy, R * .18, '#fff4c0', '#e0b030', r); }
  return c;
}
function disc(g, x, y, R, a, b, r) { const gr = g.createRadialGradient(x - R * .3, y - R * .3, 0, x, y, R); gr.addColorStop(0, a); gr.addColorStop(1, b); g.fillStyle = gr; g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); g.fillStyle = 'rgba(90,40,0,0.35)'; for (let i = 0; i < 20; i++) { const an = r() * 6.28, d = r() * R * .8; g.fillRect(x + Math.cos(an) * d, y + Math.sin(an) * d, 2, 2); } }

export function leaf(seed, L = 90) {
  const c = cv(L * 1.1, L * .5), g = c.getContext('2d'), r = rng(seed), h = c.height / 2;
  const hue = 95 + r() * 35, lig = 20 + r() * 22;
  g.beginPath(); g.moveTo(2, h); g.quadraticCurveTo(L * .45, h - L * .26, L, h); g.quadraticCurveTo(L * .45, h + L * .26, 2, h);
  const lg = g.createLinearGradient(0, 0, 0, c.height); lg.addColorStop(0, `hsl(${hue},55%,${lig + 14}%)`); lg.addColorStop(1, `hsl(${hue},60%,${lig}%)`); g.fillStyle = lg; g.fill();
  g.strokeStyle = `hsla(${hue},40%,${lig + 30}%,0.6)`; g.lineWidth = 1.5; g.beginPath(); g.moveTo(4, h); g.lineTo(L * .95, h); g.stroke();
  return c;
}

// dense flower bed strip (transparent top edge)
export function flowerBed(seed, w, h, density = 1) {
  const c = cv(w, h), g = c.getContext('2d'), r = rng(seed);
  const kinds = ['daisy', 'daisy', 'cosmos', 'corn', 'poppy', 'lav', 'daisy', 'cosmos'];
  const fl = {}; for (const k of new Set(kinds)) fl[k] = [0, 1, 2].map(i => flower(k, 40, seed * 3 + i + k.length));
  const lv = [0, 1, 2, 3, 4, 5].map(i => leaf(seed * 11 + i, 120));
  const N = Math.floor(w * h / 900 * density);
  const items = []; for (let i = 0; i < N; i++) { const y = h * (0.15 + 0.85 * Math.pow(r(), 0.6)); items.push([r() * w, y, r()]); }
  items.sort((a, b) => a[1] - b[1]);
  g.lineCap = 'round';
  for (const [x, y, q] of items) {
    const d = y / h; // depth scale
    if (q < 0.55) { const L = lv[Math.floor(q * 100) % 6]; g.save(); g.translate(x, y); g.rotate(-Math.PI / 2 + (r() - .5) * 1.6); const s = 0.4 + d * 1.1; g.scale(s, s); g.drawImage(L, 0, -L.height / 2); g.restore(); }
    else if (q < 0.7) { g.strokeStyle = `hsl(${90 + r() * 30},50%,${20 + r() * 25}%)`; g.lineWidth = 1 + d * 2.5; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + (r() - .5) * 20, y - 30 * d - 10, x + (r() - .5) * 40, y - (40 + 70 * d) * (0.5 + r())); g.stroke(); }
    else { const k = kinds[Math.floor(r() * kinds.length)], F = fl[k][Math.floor(r() * 3)], s = (0.25 + d * 0.9) * (0.7 + r() * .5); g.strokeStyle = '#2e5a22'; g.lineWidth = 2 * s + 1; g.beginPath(); g.moveTo(x, y + 30 * s); g.lineTo(x, y + 80 * s); g.stroke(); g.save(); g.translate(x, y); g.scale(s, s * (0.75 + r() * .25)); g.rotate(r() * 6); g.drawImage(F, -F.width / 2, -F.height / 2); g.restore(); }
  }
  return c;
}

export function sheep(seed, s = 1) {
  const c = cv(260 * s, 200 * s), g = c.getContext('2d'), r = rng(seed); g.scale(s, s);
  g.fillStyle = '#1b1b1b'; for (const lx of [70, 100, 160, 185]) { g.beginPath(); g.roundRect(lx, 120, 13, 55, 5); g.fill(); }
  for (let i = 0; i < 46; i++) { const x = 60 + r() * 140, y = 70 + r() * 70, rr = 18 + r() * 14; const gr = g.createRadialGradient(x - 5, y - 6, 2, x, y, rr); gr.addColorStop(0, '#ffffff'); gr.addColorStop(.7, '#ece9e0'); gr.addColorStop(1, '#bdb8aa'); g.fillStyle = gr; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); }
  g.fillStyle = '#1a1a1a'; g.beginPath(); g.ellipse(48, 92, 26, 34, -0.5, 0, 7); g.fill();
  g.beginPath(); g.ellipse(36, 66, 16, 7, -0.9, 0, 7); g.fill(); g.beginPath(); g.ellipse(70, 70, 15, 7, 0.4, 0, 7); g.fill();
  g.fillStyle = '#fff'; g.beginPath(); g.arc(42, 88, 4, 0, 7); g.fill(); g.fillStyle = '#000'; g.beginPath(); g.arc(41, 89, 2, 0, 7); g.fill();
  for (let i = 0; i < 10; i++) { const x = 60 + r() * 30, y = 55 + r() * 20; g.fillStyle = '#f4f2ea'; g.beginPath(); g.arc(x, y, 9 + r() * 6, 0, 7); g.fill(); }
  return c;
}

export function planet(seed, R, kind = 'earth') {
  const S = Math.ceil(R * 2 + 40), c = cv(S, S), g = c.getContext('2d'), cx = S / 2, im = g.createImageData(S, S), d = im.data;
  const lx = -0.55, ly = -0.45, lz = 0.7;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
    const nx = (x - cx) / R, ny = (y - cx) / R, rr = nx * nx + ny * ny; const i = (y * S + x) * 4;
    if (rr > 1) { const rim = Math.max(0, 1 - (Math.sqrt(rr) - 1) * 9); if (kind === 'earth' && rim > 0) { d[i] = 150; d[i + 1] = 200; d[i + 2] = 255; d[i + 3] = rim * rim * 160; } continue; }
    const nz = Math.sqrt(1 - rr); const u = Math.atan2(nx, nz) * 1.2 + seed, v = Math.asin(ny) * 1.6;
    let col;
    if (kind === 'earth') {
      const land = fbm(u * 2 + 10, v * 2 + 3, 5); const cl = fbm(u * 3.3 + 40, v * 5 + 9, 5);
      col = land > 0.53 ? (land > 0.62 ? [150, 130, 80] : [60, 120, 50]) : [20, 70 + land * 80, 160 + land * 60];
      if (Math.abs(ny) > 0.86) col = [240, 245, 255];
      const cw = Math.max(0, Math.min(1, (cl - 0.52) * 5)); col = col.map(q => q * (1 - cw) + 250 * cw);
    } else if (kind === 'moon') { const n = fbm(u * 4, v * 4, 5); const cr = fbm(u * 9 + 3, v * 9, 3); col = [1, 1, 1].map(() => 150 + n * 90 - (cr > .6 ? 40 : 0)); }
    else { const n = fbm(u * .8, v * 6 + seed, 4); col = [215 + n * 40, 160 + n * 60, 110 + n * 40]; }
    const sh = Math.max(0.06, nx * lx + ny * ly + nz * lz); const k = 0.15 + 0.95 * sh;
    const fres = Math.pow(1 - nz, 3) * (kind === 'earth' ? 0.6 : 0.1);
    d[i] = Math.min(255, col[0] * k + 120 * fres); d[i + 1] = Math.min(255, col[1] * k + 170 * fres); d[i + 2] = Math.min(255, col[2] * k + 255 * fres); d[i + 3] = 255 * Math.min(1, (1 - Math.sqrt(rr)) * R);
  }
  g.putImageData(im, 0, 0); return c;
}

export function orb(R, hue, seed = 1) {
  const c = cv(R * 2 + 4, R * 2 + 4), g = c.getContext('2d'), x = R + 2, r = rng(seed);
  const gr = g.createRadialGradient(x - R * .35, x - R * .4, R * .05, x, x, R);
  gr.addColorStop(0, `hsl(${hue},90%,92%)`); gr.addColorStop(0.35, `hsl(${hue},80%,62%)`); gr.addColorStop(0.85, `hsl(${hue + 20},85%,30%)`); gr.addColorStop(1, `hsl(${hue + 30},90%,18%)`);
  g.fillStyle = gr; g.beginPath(); g.arc(x, x, R, 0, 7); g.fill();
  g.save(); g.clip(); g.globalAlpha = .35; for (let i = 0; i < 5; i++) { g.strokeStyle = `hsl(${hue + 60 * r()},90%,80%)`; g.lineWidth = R * .08; g.beginPath(); g.arc(x + (r() - .5) * R, x + (r() - .5) * R, R * (.4 + r() * .6), r() * 6, r() * 6 + 2); g.stroke(); } g.restore();
  g.fillStyle = 'rgba(255,255,255,0.85)'; g.beginPath(); g.ellipse(x - R * .38, x - R * .45, R * .22, R * .12, -0.6, 0, 7); g.fill();
  return c;
}

export function rainbow(R) {
  const c = cv(R * 2.1, R * 1.1), g = c.getContext('2d'), cx = c.width / 2, cy = R * 1.05;
  const cols = ['#ff5a4a', '#ff9d2e', '#ffe14a', '#5fd36a', '#43a8ff', '#5a6cff', '#a07cff'];
  cols.forEach((col, i) => { g.strokeStyle = col; g.lineWidth = R * 0.075; g.beginPath(); g.arc(cx, cy, R * (1 - i * 0.07), Math.PI, 0); g.stroke(); });
  return c;
}

export function balloon(seed) {
  const c = cv(220, 320), g = c.getContext('2d'), cols = ['#ff5040', '#ffd23a', '#3f8cff', '#ffffff', '#ff8a1a', '#2fc070'];
  g.save(); g.beginPath(); g.moveTo(110, 230); g.bezierCurveTo(20, 170, 0, 20, 110, 15); g.bezierCurveTo(220, 20, 200, 170, 110, 230); g.clip();
  for (let i = 0; i < 8; i++) { g.fillStyle = cols[(i + seed) % cols.length]; g.beginPath(); g.ellipse(110, 120, 110 - i * 14, 130, 0, 0, 7); g.fill(); }
  const sh = g.createLinearGradient(0, 0, 220, 0); sh.addColorStop(0, 'rgba(255,255,255,0.35)'); sh.addColorStop(.5, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,40,0.35)'); g.fillStyle = sh; g.fillRect(0, 0, 220, 240); g.restore();
  g.strokeStyle = '#4a3a2a'; g.lineWidth = 2; for (const dx of [-20, 20]) { g.beginPath(); g.moveTo(110 + dx * 1.4, 225); g.lineTo(110 + dx * .7, 275); g.stroke(); }
  g.fillStyle = '#9a6a3a'; g.beginPath(); g.roundRect(88, 272, 44, 34, 5); g.fill(); g.fillStyle = 'rgba(0,0,0,0.2)'; g.fillRect(88, 285, 44, 3);
  return c;
}

export function butterfly(seed, hue) {
  const c = cv(160, 130), g = c.getContext('2d');
  for (const sx of [-1, 1]) { g.save(); g.translate(80, 65); g.scale(sx, 1); const gr = g.createRadialGradient(30, -15, 2, 30, -10, 55); gr.addColorStop(0, `hsl(${hue + 30},100%,75%)`); gr.addColorStop(1, `hsl(${hue},95%,45%)`); g.fillStyle = gr; g.beginPath(); g.moveTo(0, 0); g.bezierCurveTo(30, -70, 85, -40, 60, 0); g.bezierCurveTo(70, 30, 30, 50, 0, 8); g.fill(); g.strokeStyle = '#1a1010'; g.lineWidth = 3; g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(45, -25, 5, 0, 7); g.fill(); g.restore(); }
  g.fillStyle = '#1a1010'; g.beginPath(); g.ellipse(80, 68, 5, 26, 0, 0, 7); g.fill();
  return c;
}

export function pool(w, h) {
  const c = cv(w, h), g = c.getContext('2d');
  g.beginPath(); g.moveTo(w * .1, h * .5); g.bezierCurveTo(w * .05, h * .05, w * .45, h * .1, w * .55, h * .25); g.bezierCurveTo(w * .7, h * .02, w * 1.0, h * .2, w * .92, h * .6); g.bezierCurveTo(w * .85, h * 1.0, w * .2, h * 1.0, w * .1, h * .5); g.closePath();
  g.fillStyle = '#f2efe6'; g.fill(); g.save(); g.translate(w / 2, h / 2); g.scale(.92, .86); g.translate(-w / 2, -h / 2);
  const lg = g.createLinearGradient(0, 0, 0, h); lg.addColorStop(0, '#5fd0f5'); lg.addColorStop(1, '#1b7fd0'); g.fillStyle = lg; g.fill(); g.clip();
  g.strokeStyle = 'rgba(255,255,255,0.5)'; g.lineWidth = 3; const r = rng(4); for (let i = 0; i < 40; i++) { const x = r() * w, y = r() * h; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 15, y - 8, x + 30, y); g.stroke(); }
  g.restore(); return c;
}

export function paperTex(seed, w, h) {
  const c = cv(w, h), g = c.getContext('2d'), im = g.createImageData(w, h), d = im.data, r = rng(seed);
  for (let i = 0; i < d.length; i += 4) { const v = 128 + (r() - .5) * 70; d[i] = d[i + 1] = d[i + 2] = v; d[i + 3] = 255; }
  g.putImageData(im, 0, 0); return c;
}

export function stars(seed, w, h, n) {
  const c = cv(w, h), g = c.getContext('2d'), r = rng(seed);
  const lg = g.createLinearGradient(0, 0, 0, h); lg.addColorStop(0, '#02030c'); lg.addColorStop(.7, '#0b1236'); lg.addColorStop(1, '#1d2c6a'); g.fillStyle = lg; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 40; i++) { const x = r() * w, y = r() * h, rr = 100 + r() * 300; const gr = g.createRadialGradient(x, y, 0, x, y, rr); gr.addColorStop(0, `hsla(${210 + r() * 60},80%,60%,0.08)`); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
  for (let i = 0; i < n; i++) { const x = r() * w, y = r() * h, s = Math.pow(r(), 6) * 3 + 0.5; g.fillStyle = `rgba(255,255,${220 + r() * 35},${0.4 + r() * .6})`; g.beginPath(); g.arc(x, y, s, 0, 7); g.fill(); }
  return c;
}
