// KIRO v3 — layered, beat-synced, audio-reactive motion graphics
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas');
const fs = require('fs');
const { spawn } = require('child_process');
const FD = __dirname + '/../fonts/';
for (const f of fs.readdirSync(FD)) GlobalFonts.registerFromPath(FD + f);
const AUD = JSON.parse(fs.readFileSync(__dirname + '/audio.json'));

const W = 1920, H = 1080;
const INK = '#07070c', PAPER = '#f1f0fa', BLUE = '#2626e6', LAV = '#b6b2f6', WHITE = '#ffffff', DEEP = '#15157e';
const BP = 0.5057, B0 = 0.065, B = k => B0 + k * BP, DUR = 16.576;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, u) => a + (b - a) * u;
const pr = (t, a, b) => clamp((t - a) / (b - a));
const oC = u => 1 - Math.pow(1 - u, 3);
const oE = u => (u >= 1 ? 1 : 1 - Math.pow(2, -10 * u));
const ioC = u => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
const oB = u => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2); };
const hash = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const dec = (t, a, k = 8) => (t < a ? 0 : Math.exp(-(t - a) * k));
const curBeat = t => Math.floor((t - B0) / BP);
const beatPulse = (t, k = 7) => { const b = curBeat(t); return b < 0 ? 0 : dec(t, B(b), k); };
const U = (w, s) => `${w} ${s}px "Unbounded"`;
const MONO = s => `${s}px "Space Mono"`;
const hex2 = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const mix = (a, b, u) => { const A = hex2(a), Bq = hex2(b); return `rgb(${A.map((v, i) => Math.round(lerp(v, Bq[i], u))).join(',')})`; };
let NOW = 0;
const aud = t => { const i = clamp(Math.round(t * 60), 0, AUD.rms.length - 1); return { rms: AUD.rms[i], spec: AUD.spec[i], wave: AUD.wave[i] }; };

// ---------- canvases ----------
const C = createCanvas(W, H), cx = C.getContext('2d');
const S = createCanvas(W, H), sx = S.getContext('2d');
const A = createCanvas(W, H), ax = A.getContext('2d');
const T1 = createCanvas(W, H), t1 = T1.getContext('2d');
const T2 = createCanvas(W, H), t2 = T2.getContext('2d');
const G = createCanvas(W / 2, H / 2), gx = G.getContext('2d');
const grains = [];
for (let g = 0; g < 4; g++) {
  const c = createCanvas(640, 360), x = c.getContext('2d'), id = x.createImageData(640, 360);
  for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  x.putImageData(id, 0, 0); grains.push(c);
}

// ---------- helpers ----------
function bg(x, col) { x.fillStyle = col; x.fillRect(-60, -60, W + 120, H + 120); }
function layout(x, str, font, track) {
  x.font = font; const ws = [...str].map(ch => x.measureText(ch).width);
  return { ws, total: ws.reduce((a, b) => a + b, 0) + track * (ws.length - 1) };
}
function word(x, str, px, cy, font, size, o = {}) {
  const { align = 'center', track = 0, stroke = false, lw = 3, col = WHITE, reveal = null, scale = 1, dy = null } = o;
  const { ws, total } = layout(x, str, font, track);
  let sx0 = align === 'center' ? px - total / 2 : align === 'right' ? px - total : px;
  const base = cy + size * 0.36;
  x.save();
  if (scale !== 1) { x.translate(px, cy); x.scale(scale, scale); x.translate(-px, -cy); }
  x.font = font; x.textBaseline = 'alphabetic';
  const pos = [];
  [...str].forEach((ch, i) => {
    const u = reveal ? reveal(i) : 1;
    pos.push({ x: sx0, w: ws[i] });
    if (u > 0) {
      x.save();
      if (u < 1) { x.beginPath(); x.rect(sx0 - 20, cy - size * 0.62, ws[i] + 40, size * 1.24); x.clip(); x.translate(0, (1 - u) * size * 1.15); }
      const yy = dy ? dy(i) : 0;
      if (stroke) { x.strokeStyle = col; x.lineWidth = lw; x.strokeText(ch, sx0, base + yy); }
      else { x.fillStyle = col; x.fillText(ch, sx0, base + yy); }
      x.restore();
    }
    sx0 += ws[i] + track;
  });
  x.restore();
  return pos;
}
const GL = 'ABCDEFGHJKLMNPQRSTUVWXYZ0123456789#/%<>*+=';
function decode(str, u, seed = 0) {
  const n = str.length, k = Math.floor(u * n); let o = '';
  for (let i = 0; i < n; i++) {
    if (str[i] === ' ') { o += ' '; continue; }
    if (i < k) o += str[i];
    else if (i < k + 5 && u > 0) o += GL[Math.floor(hash(i * 31 + seed + Math.floor(NOW * 30)) * GL.length)];
  }
  return o;
}
function label(x, str, px, py, u, col, size = 15, align = 'left', seed = 0) {
  if (u <= 0) return; x.save(); x.font = MONO(size); x.fillStyle = col; x.textAlign = align; x.textBaseline = 'alphabetic';
  x.fillText(decode(str, u, seed), px, py); x.restore();
}
function rosetteRaw(R, r, d) { const g = (a, b) => (b ? g(b, a % b) : a); return { period: 2 * Math.PI * r / g(R, r), k: (R - r) / r }; }
function rosette(x, cxp, cyp, R, r, d, scale, rot, prog, col, lw, alpha = 1) {
  const { period, k } = rosetteRaw(R, r, d), steps = 1600, s = scale / (R - r + d);
  const n = Math.floor(steps * prog); if (n < 2) return;
  x.save(); x.globalAlpha = alpha; x.strokeStyle = col; x.lineWidth = lw; x.translate(cxp, cyp); x.rotate(rot); x.beginPath();
  for (let i = 0; i <= n; i++) {
    const th = (i / steps) * period;
    const px = ((R - r) * Math.cos(th) + d * Math.cos(k * th)) * s, py = ((R - r) * Math.sin(th) - d * Math.sin(k * th)) * s;
    i ? x.lineTo(px, py) : x.moveTo(px, py);
  }
  x.stroke(); x.restore();
}
// show the spirograph mechanism (fixed circle, rolling circle, arm, pen)
function spiroRig(x, cxp, cyp, R, r, d, scale, rot, prog, col, alpha = 1) {
  if (prog <= 0 || prog >= 1 || alpha <= 0) return;
  const { period, k } = rosetteRaw(R, r, d), s = scale / (R - r + d), th = prog * period;
  x.save(); x.globalAlpha = alpha; x.strokeStyle = col; x.fillStyle = col; x.translate(cxp, cyp); x.rotate(rot);
  x.lineWidth = 1; x.setLineDash([5, 7]); x.beginPath(); x.arc(0, 0, R * s, 0, 7); x.stroke(); x.setLineDash([]);
  const c = [(R - r) * Math.cos(th) * s, (R - r) * Math.sin(th) * s];
  const p = [((R - r) * Math.cos(th) + d * Math.cos(k * th)) * s, ((R - r) * Math.sin(th) - d * Math.sin(k * th)) * s];
  x.lineWidth = 1.3; x.beginPath(); x.arc(c[0], c[1], r * s, 0, 7); x.stroke();
  x.beginPath(); x.moveTo(0, 0); x.lineTo(c[0], c[1]); x.lineTo(p[0], p[1]); x.stroke();
  x.beginPath(); x.arc(c[0], c[1], 4, 0, 7); x.fill();
  x.beginPath(); x.arc(p[0], p[1], 7, 0, 7); x.fill();
  x.lineWidth = 1; x.beginPath(); x.arc(p[0], p[1], 16, 0, 7); x.stroke();
  x.rotate(-rot); x.font = MONO(13);
  const pp = [p[0] * Math.cos(rot) - p[1] * Math.sin(rot), p[0] * Math.sin(rot) + p[1] * Math.cos(rot)];
  x.fillText(`θ ${(th * 57.3 % 360).toFixed(1)}°  ${pp[0].toFixed(0)},${pp[1].toFixed(0)}`, pp[0] + 22, pp[1] - 12);
  x.restore();
}
function ctext(x, str, cxp, cyp, rad, a0, size, col, alpha = 1) {
  x.save(); x.font = MONO(size); x.fillStyle = col; x.globalAlpha = alpha; x.textBaseline = 'middle';
  const circ = 2 * Math.PI * rad, unit = x.measureText(str).width, reps = Math.max(1, Math.floor(circ / unit));
  const full = str.repeat(reps), spread = circ / x.measureText(full).width;
  let a = a0;
  for (const ch of full) {
    const cw = x.measureText(ch).width, w = cw * spread; a += w / 2 / rad;
    x.save(); x.translate(cxp + Math.cos(a) * rad, cyp + Math.sin(a) * rad); x.rotate(a + Math.PI / 2); x.fillText(ch, -cw / 2, 0); x.restore();
    a += w / 2 / rad;
  }
  x.restore();
}
function ticks(x, cxp, cyp, r, n, len, rot, col, alpha = 1, lw = 1.2, every = 5) {
  x.save(); x.strokeStyle = col; x.globalAlpha = alpha; x.lineWidth = lw; x.beginPath();
  for (let i = 0; i < n; i++) {
    const a = rot + i / n * Math.PI * 2, l = i % every === 0 ? len * 2 : len;
    x.moveTo(cxp + Math.cos(a) * r, cyp + Math.sin(a) * r); x.lineTo(cxp + Math.cos(a) * (r + l), cyp + Math.sin(a) * (r + l));
  }
  x.stroke(); x.restore();
}
function dashedRing(x, cxp, cyp, r, rot, col, alpha, lw = 1.2, seg = 24, fill = 0.55) {
  x.save(); x.strokeStyle = col; x.globalAlpha = alpha; x.lineWidth = lw;
  for (let i = 0; i < seg; i++) { const a = rot + i / seg * Math.PI * 2; x.beginPath(); x.arc(cxp, cyp, r, a, a + Math.PI * 2 / seg * fill); x.stroke(); }
  x.restore();
}
function mark(x, cxp, cyp, r, t, col, u = 1, o = {}) {
  const { disc = null, spin = 0 } = o;
  x.save();
  if (disc) { x.fillStyle = disc; x.beginPath(); x.arc(cxp, cyp, r * 1.04, 0, 7); x.fill(); }
  x.strokeStyle = col; x.fillStyle = col; x.lineWidth = Math.max(1.5, r * 0.035);
  x.beginPath(); x.arc(cxp, cyp, r, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * oE(u)); x.stroke();
  x.lineWidth = Math.max(1, r * 0.012);
  x.beginPath(); x.arc(cxp, cyp, r * 0.66, Math.PI / 2, Math.PI / 2 + 2 * Math.PI * oE(clamp(u * 1.3 - 0.2))); x.stroke();
  if (u > 0.2) ctext(x, 'KIRO • ', cxp, cyp, r * 0.83, t * 0.6 + spin, Math.max(8, r * 0.13), col, clamp((u - 0.2) * 2));
  for (let i = 0; i < 8; i++) {
    const ui = oB(clamp(u * 1.6 - i * 0.07)); if (ui <= 0) continue;
    const a = i * Math.PI / 4 + t * 0.35 + spin, len = (i % 2 ? 0.36 : 0.5) * r * ui;
    x.save(); x.translate(cxp, cyp); x.rotate(a); x.beginPath(); x.ellipse(len * 0.55, 0, len * 0.5, r * 0.055 * (i % 2 ? 0.8 : 1.2), 0, 0, 7); x.fill(); x.restore();
  }
  x.beginPath(); x.arc(cxp, cyp, r * 0.07 * oE(u), 0, 7); x.fill();
  const oa = t * 2.2 + spin; x.beginPath(); x.arc(cxp + Math.cos(oa) * r, cyp + Math.sin(oa) * r, r * 0.045 * oE(u), 0, 7); x.fill();
  x.restore();
}
function brackets(x, bx, by, bw, bh, L, col, alpha = 1, lw = 2) {
  x.save(); x.strokeStyle = col; x.globalAlpha = alpha; x.lineWidth = lw; x.beginPath();
  for (const [px, py, dx, dy] of [[bx, by, 1, 1], [bx + bw, by, -1, 1], [bx, by + bh, 1, -1], [bx + bw, by + bh, -1, -1]]) { x.moveTo(px + dx * L, py); x.lineTo(px, py); x.lineTo(px, py + dy * L); }
  x.stroke(); x.restore();
}
function measure(x, x1, x2, y, col, txt, alpha = 1) {
  x.save(); x.strokeStyle = col; x.fillStyle = col; x.globalAlpha = alpha; x.lineWidth = 1; x.beginPath();
  x.moveTo(x1, y); x.lineTo(x2, y); x.moveTo(x1, y - 7); x.lineTo(x1, y + 7); x.moveTo(x2, y - 7); x.lineTo(x2, y + 7); x.stroke();
  x.font = MONO(12); x.textAlign = 'center'; x.fillText(txt, (x1 + x2) / 2, y - 9); x.restore();
}
function wedge(x) {
  const g = x.createLinearGradient(W, 0, W * 0.45, H);
  g.addColorStop(0, 'rgba(160,154,240,0.95)'); g.addColorStop(1, 'rgba(241,240,250,0)');
  x.fillStyle = g; x.beginPath(); x.moveTo(W * 0.52, 0); x.lineTo(W, 0); x.lineTo(W, H); x.lineTo(W * 0.78, H); x.closePath(); x.fill();
}
function grid(x, step, col, alpha, off = 0) {
  x.save(); x.strokeStyle = col; x.globalAlpha = alpha; x.lineWidth = 1; x.beginPath();
  const o = ((off % step) + step) % step;
  for (let i = -step + o; i <= W; i += step) { x.moveTo(i + 0.5, 0); x.lineTo(i + 0.5, H); }
  for (let j = 0; j <= H; j += step) { x.moveTo(0, j + 0.5); x.lineTo(W, j + 0.5); }
  x.stroke(); x.restore();
}
function plexus(x, pts, maxd, col, alpha) {
  x.save(); x.strokeStyle = col; x.lineWidth = 0.8;
  for (let i = 0; i < pts.length; i++) for (let j = i + 1; j < pts.length; j++) {
    const d = Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]);
    if (d < maxd) { x.globalAlpha = alpha * (1 - d / maxd); x.beginPath(); x.moveTo(pts[i][0], pts[i][1]); x.lineTo(pts[j][0], pts[j][1]); x.stroke(); }
  }
  x.restore();
}
function extrude(x, str, px, py, font, size, depth, ang, front, back, track = 10, scale = 1) {
  for (let k = depth; k >= 1; k--) word(x, str, px + Math.cos(ang) * k * 2.4 * scale, py + Math.sin(ang) * k * 2.4 * scale, font, size, { col: mix(back, BLUE, 1 - k / depth), track, scale });
  word(x, str, px, py, font, size, { col: front, track, scale });
}
const rotY = (p, a) => [p[0] * Math.cos(a) + p[2] * Math.sin(a), p[1], -p[0] * Math.sin(a) + p[2] * Math.cos(a)];
const rotX = (p, a) => [p[0], p[1] * Math.cos(a) - p[2] * Math.sin(a), p[1] * Math.sin(a) + p[2] * Math.cos(a)];
const rotZ = (p, a) => [p[0] * Math.cos(a) - p[1] * Math.sin(a), p[0] * Math.sin(a) + p[1] * Math.cos(a), p[2]];
const proj = (p, f, ox = W / 2, oy = H / 2) => [ox + f * p[0] / p[2], oy + f * p[1] / p[2]];
function cube3(x, cxp, cyp, s, ry, rx, col, alpha = 1) {
  const v = []; for (const a of [-1, 1]) for (const b of [-1, 1]) for (const c of [-1, 1]) v.push([a, b, c]);
  const P = v.map(p => { const q = rotX(rotY(p, ry), rx); return proj([q[0] * s, q[1] * s, q[2] * s + s * 6], s * 6, cxp, cyp); });
  x.save(); x.strokeStyle = col; x.globalAlpha = alpha; x.lineWidth = 1.2; x.beginPath();
  for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) { const d = v[i].reduce((m, q, k) => m + (q !== v[j][k]), 0); if (d === 1) { x.moveTo(P[i][0], P[i][1]); x.lineTo(P[j][0], P[j][1]); } }
  x.stroke(); x.restore();
}

// ---------- shared tech layer ----------
function tech(x, t, fg, tgt, lab, dark) {
  const a = aud(t);
  x.save(); x.fillStyle = fg; x.strokeStyle = fg; x.globalAlpha = 0.85; x.font = MONO(15); x.textBaseline = 'top';
  const m = 46;
  x.fillText('KIRO  /  VISUAL SIGNAL', m, m);
  const fr = Math.floor(t * 60), ss = String(Math.floor(t)).padStart(2, '0'), ff = String(fr % 60).padStart(2, '0');
  x.textAlign = 'right'; x.fillText(`TC 00:00:${ss}:${ff}`, W - m, m);
  x.font = MONO(11); x.globalAlpha = 0.55; x.fillText(`RMS ${a.rms.toFixed(3)}  /  BAR ${String(Math.max(0, Math.floor(curBeat(t) / 4)) + 1).padStart(2, '0')}`, W - m, m + 22);
  x.font = MONO(15); x.globalAlpha = 0.85;
  x.textBaseline = "bottom"; x.fillText(lab, W - m, H - m);
  x.textAlign = 'left'; x.fillText('118.6 BPM  —  4/4', m, H - m);
  const b = curBeat(t), bi = ((b % 4) + 4) % 4;
  for (let i = 0; i < 4; i++) { x.lineWidth = 1.2; x.strokeRect(m + 210 + i * 18, H - m - 13, 10, 10); if (i === bi && t >= B0) x.fillRect(m + 210 + i * 18, H - m - 13, 10, 10); }
  // corner frames
  x.lineWidth = 1.5; const L = 22, mm = 26;
  for (const [px, py, dx, dy] of [[mm, mm, 1, 1], [W - mm, mm, -1, 1], [mm, H - mm, 1, -1], [W - mm, H - mm, -1, -1]]) { x.beginPath(); x.moveTo(px + dx * L, py); x.lineTo(px, py); x.lineTo(px, py + dy * L); x.stroke(); }
  // spectrum
  x.globalAlpha = 0.8; const sx0 = W - m - 48 * 6, sy0 = H - m - 34;
  for (let i = 0; i < 48; i++) { const h = 2 + a.spec[i] * 40; x.fillRect(sx0 + i * 6, sy0 - h, 4, h); }
  // oscilloscope
  x.globalAlpha = 0.7; x.lineWidth = 1.2; x.beginPath();
  a.wave.forEach((v, i) => { const px = m + i * 1.75, py = H - m - 52 + v * 20; i ? x.lineTo(px, py) : x.moveTo(px, py); }); x.stroke();
  x.globalAlpha = 0.3; x.fillRect(m, H - m - 52, 280, 1);
  // top ruler
  x.globalAlpha = 0.35; x.lineWidth = 1; x.beginPath();
  const ro = (t * 60) % 24;
  for (let px = 300 - ro, i = 0; px < W - 300; px += 24, i++) { const l = (Math.round((px + ro) / 24) % 5 === 0) ? 10 : 5; x.moveTo(px, m + 4); x.lineTo(px, m + 4 + l); }
  x.stroke();
  // data stream column
  x.globalAlpha = 0.4; x.font = MONO(11); x.textAlign = 'right'; x.textBaseline = 'alphabetic';
  const scroll = (t * 40) % 22, base = Math.floor(t * 40 / 22);
  for (let i = 0; i < 16; i++) { const n = base + i; x.fillText(`${(Math.floor(hash(n) * 0xffffff)).toString(16).padStart(6, '0').toUpperCase()}  ${String(n % 1000).padStart(3, '0')}`, W - m, H * 0.3 + i * 22 - scroll); }
  x.textAlign = 'left';
  // scanline (one sweep per bar)
  const sp = ((t - B0) / (BP * 4)) % 1, sy = sp * H;
  x.globalAlpha = dark ? 0.22 : 0.18; x.fillRect(0, sy, W, 1); x.font = MONO(10); x.globalAlpha = 0.5; x.fillText(`SCAN ${sp.toFixed(2)}`, m, sy - 4);
  x.restore();
  // tracking reticle
  if (tgt) {
    const lock = oE(pr(t, B(Math.max(0, b)), B(Math.max(0, b)) + 0.22)), r = tgt.r * lerp(1.5, 1, lock);
    brackets(x, tgt.x - r, tgt.y - r * 0.62, r * 2, r * 1.24, 18, fg, 0.75, 1.5);
    dashedRing(x, tgt.x + r + 26, tgt.y - r * 0.62 - 10, 9, t * 3, fg, 0.7, 1.2, 6);
    label(x, `TRK ${String(Math.round(tgt.x)).padStart(4, '0')}.${String(Math.round(tgt.y)).padStart(4, '0')}`, tgt.x - r, tgt.y - r * 0.62 - 12, 1, fg, 12);
    label(x, lock > 0.95 ? 'LOCK ●' : 'ACQ ○', tgt.x + r, tgt.y + r * 0.62 + 20, 1, fg, 12, 'right');
  }
}

// transition: shutter bars at scene start
function shutter(x, lt, col) {
  if (lt > 0.2) return;
  x.save(); x.fillStyle = col;
  for (let i = 0; i < 7; i++) {
    const u = oE(clamp((lt - i * 0.012) / 0.16)), bh = H / 7;
    const x0 = lerp(0, W * 1.05, u), w = W * (1 - u);
    x.fillRect(i % 2 ? x0 : W - x0 - w, i * bh, w, bh + 1);
  }
  x.restore();
}

// ---------- scenes ----------
const LETTERS = ['K', 'I', 'R', 'O'];
function sBoot(x, t) {
  bg(x, INK);
  // polar grid
  const pg = oC(pr(t, 0, 1.6));
  x.save(); x.strokeStyle = LAV; x.globalAlpha = 0.1; x.lineWidth = 1;
  for (let i = 1; i <= 8; i++) { x.beginPath(); x.arc(W / 2, H / 2, i * 75 * pg, 0, 7); x.stroke(); }
  for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283 + t * 0.05; x.beginPath(); x.moveTo(W / 2, H / 2); x.lineTo(W / 2 + Math.cos(a) * 640 * pg, H / 2 + Math.sin(a) * 640 * pg); x.stroke(); }
  x.restore();
  ticks(x, W / 2, H / 2, 470, 180, 6, -t * 0.08, LAV, 0.35 * pg);
  rosette(x, W / 2, H / 2, 8, 3, 5, 470, t * 0.2, oC(pr(t, 0, 2)), LAV, 1, 0.14);
  // live waveform line
  const a = aud(t), lw = oE(pr(t, 0, 0.55)) * W;
  x.save(); x.beginPath(); x.rect(W / 2 - lw / 2, 0, lw, H); x.clip();
  x.strokeStyle = WHITE; x.globalAlpha = 0.45; x.lineWidth = 1.2; x.beginPath();
  for (let i = 0; i < 160; i++) { const px = i / 159 * W, py = H / 2 + 175 + a.wave[i] * 26 * Math.sin(i / 159 * Math.PI); i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); x.restore();
  const inflate = ioC(pr(t, B(3) + 0.06, B(4) - 0.04));
  const wgt = Math.round(lerp(200, 900, inflate)), size = 300, track = lerp(70, 14, inflate);
  const font = U(wgt, size); const { ws, total } = layout(x, 'KIRO', font, track);
  let px = W / 2 - total / 2; const x0 = px;
  LETTERS.forEach((ch, i) => {
    const on = t >= B(i);
    if (!on) { x.save(); x.strokeStyle = WHITE; x.globalAlpha = 0.3; x.lineWidth = 1; x.setLineDash([6, 6]); x.strokeRect(px, H / 2 - 160, ws[i], 320); x.setLineDash([]); x.restore(); }
    label(x, `[ 0${i + 1} ]  GLYPH_${ch}`, px, H / 2 - 210, on ? pr(t, B(i), B(i) + 0.25) : 1, WHITE, 14, 'left', i * 7);
    if (on) {
      const s = 1 + 0.35 * dec(t, B(i), 14);
      x.save(); x.translate(px + ws[i] / 2, H / 2); x.scale(s, s);
      x.font = font; x.fillStyle = WHITE; x.fillText(ch, -ws[i] / 2, size * 0.36);
      const fl = dec(t, B(i), 16);
      if (fl > 0.02) { x.globalCompositeOperation = 'difference'; x.globalAlpha = fl; x.fillStyle = WHITE; x.fillRect(-ws[i] / 2 - 20, -170, ws[i] + 40, 340); }
      x.restore();
      const lk = oE(pr(t, B(i), B(i) + 0.25)), g = lerp(90, 14, lk);
      brackets(x, px - g, H / 2 - 150 - g, ws[i] + 2 * g, 300 + 2 * g, 20, LAV, 0.9 * (1 - pr(t, B(i) + 0.4, B(i) + 0.7) * 0.6), 2);
      measure(x, px, px + ws[i], H / 2 + 150, LAV, `${ws[i].toFixed(0)}px`, 0.7 * pr(t, B(i) + 0.05, B(i) + 0.2));
    }
    px += ws[i] + track;
  });
  if (t > B(3)) {
    // weight slider
    const sxp = W / 2 - 300, syp = H / 2 + 255;
    x.save(); x.fillStyle = LAV; x.globalAlpha = 0.35; x.fillRect(sxp, syp, 600, 2); x.globalAlpha = 1; x.fillRect(sxp, syp, 600 * inflate, 2);
    x.fillRect(sxp + 600 * inflate - 4, syp - 6, 8, 14); x.restore();
    label(x, `WGHT ${wgt}`, sxp + 600 * inflate, syp - 12, 1, WHITE, 13, 'center');
    label(x, 'VISUAL SIGNAL  /  SYSTEM ONLINE', W / 2, H / 2 + 225, pr(t, B(3), B(3) + 0.4), LAV, 20, 'center', 3);
  }
  return { fg: WHITE, label: 'SCENE 01 — BOOT', tgt: t >= B0 ? { x: x0 + total / 2, y: H / 2, r: total / 2 + 60 } : null, dark: true };
}

function sLight(x, t) {
  const lt = t - B(4), cxm = W * 0.33;
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 30);
  x.save(); x.strokeStyle = BLUE; x.globalAlpha = 0.45; x.lineWidth = 1;
  const g = oE(pr(lt, 0, 0.5));
  x.beginPath(); x.moveTo(cxm, H / 2 - g * H / 2); x.lineTo(cxm, H / 2 + g * H / 2); x.moveTo(cxm - g * W, H / 2); x.lineTo(cxm + g * W, H / 2); x.stroke(); x.restore();
  const rp = ioC(pr(t, B(4), B(6) - 0.15)), rot = lt * 0.25;
  rosette(x, cxm, H / 2, 10, 3, 6, 370, rot, rp, BLUE, 1.3, 0.9);
  spiroRig(x, cxm, H / 2, 10, 3, 6, 370, rot, rp, BLUE, 0.85);
  ticks(x, cxm, H / 2, 400, 120, 5, -lt * 0.2, BLUE, 0.5);
  dashedRing(x, cxm, H / 2, 440, lt * 0.15, BLUE, 0.35, 1, 40, 0.3);
  const step = oE(pr(t, B(5), B(5) + 0.3));
  mark(x, cxm, H / 2, 135, t, BLUE, pr(t, B(4) + 0.05, B(5) + 0.1), { disc: PAPER, spin: step * Math.PI / 4 });
  const pos = word(x, 'KIRO', W * 0.47, H / 2, U(900, 230), 230, { align: 'left', col: BLUE, track: 6, reveal: i => oE(pr(t, B(4) + 0.08 + i * 0.09, B(4) + 0.45 + i * 0.09)) });
  const ww = pos[3].x + pos[3].w - pos[0].x;
  x.fillStyle = BLUE; x.fillRect(W * 0.47, H / 2 + 135, ww * oE(pr(t, B(5), B(5) + 0.4)), 10);
  label(x, 'signal  /  form  /  noise', W * 0.47, H / 2 + 190, pr(t, B(5) + 0.05, B(5) + 0.4), BLUE, 22);
  // baseline / cap guides
  const gu = oE(pr(t, B(4) + 0.3, B(4) + 0.7));
  x.save(); x.strokeStyle = BLUE; x.globalAlpha = 0.5; x.lineWidth = 1; x.setLineDash([4, 6]);
  for (const gy of [H / 2 - 83, H / 2 + 83]) { x.beginPath(); x.moveTo(W * 0.45, gy); x.lineTo(W * 0.45 + (ww + 80) * gu, gy); x.stroke(); }
  x.restore();
  label(x, 'CAP 166', W * 0.45 + ww + 90, H / 2 - 78, gu, BLUE, 12);
  label(x, 'BASE 0', W * 0.45 + ww + 90, H / 2 + 88, gu, BLUE, 12);
  // callouts
  const cu = oE(pr(t, B(4) + 0.35, B(4) + 0.7));
  x.save(); x.strokeStyle = BLUE; x.lineWidth = 1; x.globalAlpha = 0.8; x.beginPath();
  x.moveTo(cxm + 95, H / 2 - 95); x.lineTo(cxm + 95 + 110 * cu, H / 2 - 205 * cu); x.lineTo(cxm + 95 + 110 * cu + 120 * cu, H / 2 - 205 * cu); x.stroke(); x.restore();
  label(x, 'SEAL  Ø270  /  8 PETALS', cxm + 210, H / 2 - 212, cu, BLUE, 13);
  cube3(x, W * 0.86, H * 0.22, 46, lt * 1.3, 0.5 + lt * 0.7, BLUE, 0.85);
  label(x, 'OBJ.CUBE  rotY ' + (lt * 74.5 % 360).toFixed(1), W * 0.86, H * 0.22 + 90, 1, BLUE, 12, 'center');
  for (let i = 0; i < 7; i++) { const on = i <= Math.floor((t - B(4)) / (BP / 3)); x.fillStyle = BLUE; x.globalAlpha = on ? 1 : 0.25; x.fillRect(W * 0.47 + i * 22, H / 2 - 180, 8, 8); }
  x.globalAlpha = 1;
  return { fg: BLUE, label: 'SCENE 02 — FORM', tgt: { x: W * 0.47 + ww / 2, y: H / 2, r: ww / 2 + 40 } };
}

function sMarquee(x, t) {
  const inv = t >= B(7), lt = t - B(6);
  const bgc = inv ? INK : BLUE, col = WHITE, hl = inv ? BLUE : LAV;
  bg(x, bgc);
  const steps = lt / BP, fb = Math.floor(steps), stepE = fb + oE(clamp((steps - fb) * 2.5));
  x.save(); x.translate(W / 2, H / 2); x.rotate((inv ? 1 : -1) * (0.1 + 0.03 * Math.sin(lt * 3))); x.scale(1.18, 1.18); x.translate(-W / 2, -H / 2);
  const rowH = 158, font = U(900, 140); x.font = font; const unit = x.measureText('KIRO  ').width;
  for (let j = 0; j < 9; j++) {
    const y = H / 2 + (j - 4) * rowH, dir = j % 2 ? 1 : -1;
    const off = dir * (lt * 380 + stepE * 240) + j * 137;
    let px = ((off % unit) + unit) % unit - unit * 2;
    const flash = hash(j * 13 + fb) > 0.78;
    x.save(); x.font = font;
    if (j === 4) { x.fillStyle = hl; x.fillRect(-400, y - rowH / 2 + 6, W + 800, rowH - 12); }
    for (; px < W + unit; px += unit) {
      if (j === 4) {
        const ww = x.measureText('K').width;
        [...'KIRO'].forEach((ch, ci) => { const xx = px + x.measureText('KIRO'.slice(0, ci)).width; const yy = Math.sin(lt * 9 + xx * 0.01) * 14; x.fillStyle = col; x.fillText(ch, xx, y + 50 + yy); });
      } else if (flash) { x.fillStyle = col; x.fillText('KIRO', px, y + 50); }
      else { x.strokeStyle = col; x.globalAlpha = 0.55; x.lineWidth = 2; x.strokeText('KIRO', px, y + 50); x.globalAlpha = 1; }
    }
    x.restore();
  }
  // sweeping light band
  const sw = ((lt / BP) % 1) * (W + 800) - 400;
  const lg = x.createLinearGradient(sw - 200, 0, sw + 200, 0);
  lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(0.5, 'rgba(255,255,255,0.35)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
  x.fillStyle = lg; x.fillRect(sw - 200, H / 2 - rowH / 2, 400, rowH);
  x.restore();
  // floating seal + data
  mark(x, W * 0.82, H * 0.24, 80, t, WHITE, 1, { disc: bgc });
  dashedRing(x, W * 0.82, H * 0.24, 105, -t, WHITE, 0.6, 1.2, 18);
  label(x, `LOOP ${String(fb + 1).padStart(2, '0')} / OFFSET ${(stepE * 240).toFixed(0)}px`, W * 0.82, H * 0.24 + 140, 1, WHITE, 13, 'center');
  return { fg: WHITE, label: 'SCENE 03 — REPEAT', tgt: { x: W * 0.82, y: H * 0.24, r: 120 }, dark: true };
}

const ICO = (() => {
  const p = (1 + Math.sqrt(5)) / 2, v = [];
  for (const a of [-1, 1]) for (const b of [-1, 1]) v.push([0, a, b * p], [a, b * p, 0], [b * p, 0, a]);
  const e = []; for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) { const d = Math.hypot(...v[i].map((q, k) => q - v[j][k])); if (Math.abs(d - 2) < 0.01) e.push([i, j]); }
  return { v, e };
})();
const OCT = { v: [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], e: [] };
for (let i = 0; i < 6; i++) for (let j = i + 1; j < 6; j++) if (Math.floor(i / 2) !== Math.floor(j / 2)) OCT.e.push([i, j]);
const STARS = Array.from({ length: 220 }, (_, i) => [(hash(i) - 0.5) * 3600, (hash(i + 400) - 0.5) * 2200, hash(i + 800) * 4000]);
function drawPoly(x, P, poly, col, lw, alpha) {
  x.strokeStyle = col; x.lineWidth = lw; x.globalAlpha = alpha; x.beginPath();
  for (const [i, j] of poly.e) { x.moveTo(P[i][0], P[i][1]); x.lineTo(P[j][0], P[j][1]); } x.stroke(); x.globalAlpha = 1;
}
function sGrid(x, t) {
  bg(x, INK);
  const lt = t - B(8), f = 850, pulse = beatPulse(t, 6), a = aud(t);
  x.save(); x.translate(W / 2, H / 2); x.rotate(Math.sin(lt * 1.6) * 0.05); x.translate(-W / 2, -H / 2);
  // horizon sun with slits
  const sunR = 260, sy = H / 2 - 10;
  x.save(); x.beginPath(); x.rect(0, 0, W, sy + 4); x.clip();
  const sg = x.createLinearGradient(0, sy - sunR, 0, sy); sg.addColorStop(0, 'rgba(182,178,246,0.75)'); sg.addColorStop(1, 'rgba(38,38,230,0.9)');
  x.fillStyle = sg; x.beginPath(); x.arc(W / 2, sy, sunR, Math.PI, 0); x.fill();
  x.fillStyle = INK; for (let i = 0; i < 9; i++) { const yy = sy - i * 26 - ((lt * 40) % 26); x.fillRect(W / 2 - sunR, yy, sunR * 2, 2 + (9 - i) * 0.9); }
  x.restore();
  const hg = x.createLinearGradient(0, H * 0.32, 0, H * 0.62);
  hg.addColorStop(0, 'rgba(38,38,230,0)'); hg.addColorStop(0.5, 'rgba(90,86,240,0.35)'); hg.addColorStop(1, 'rgba(38,38,230,0)');
  x.fillStyle = hg; x.fillRect(-100, H * 0.32, W + 200, H * 0.3);
  const travel = lt * 1100;
  for (const fy of [300, -300]) {
    x.strokeStyle = fy > 0 ? LAV : BLUE; x.lineWidth = 1.2;
    for (let gx_ = -4000; gx_ <= 4000; gx_ += 250) { const p1 = proj([gx_, fy, 60], f), p2 = proj([gx_, fy, 7000], f); x.globalAlpha = 0.5; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
    for (let k = 0; k < 30; k++) { const z = k * 250 - (travel % 250) + 60; if (z < 60) continue; const p1 = proj([-4000, fy, z], f), p2 = proj([4000, fy, z], f); x.globalAlpha = clamp(1 - z / 7000) * 0.8; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  }
  // warp particles
  x.strokeStyle = WHITE; x.lineWidth = 1.2;
  for (const s of STARS) { const z = ((s[2] - travel * 1.6) % 4000 + 4000) % 4000 + 40; if (Math.abs(s[1]) > 280) continue; const p1 = proj([s[0], s[1], z], f), p2 = proj([s[0], s[1], z + 90], f); x.globalAlpha = clamp(1 - z / 4000) * 0.7; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  x.globalAlpha = 1; x.restore();
  // nested polyhedra
  const sc = 240 * (1 + 0.14 * pulse), ry = lt * 0.9, rx = lt * 0.55;
  const P = ICO.v.map(v => { const p = rotX(rotY(v, ry), rx); return proj([p[0] * sc / 1.9, p[1] * sc / 1.9 - 20, p[2] * sc / 1.9 + 900], 900); });
  const Pw = ICO.v.map(v => { const p = rotX(rotY(v, ry), rx); return [p[0] * sc / 1.9, p[1] * sc / 1.9 - 20, p[2] * sc / 1.9 + 900]; });
  const Q = OCT.v.map(v => { const p = rotZ(rotX(rotY(v, -ry * 1.7), -rx * 1.3), lt); return proj([p[0] * sc * 0.5, p[1] * sc * 0.5 - 20, p[2] * sc * 0.5 + 900], 900); });
  // laser drops to floor
  x.save(); x.strokeStyle = LAV; x.lineWidth = 1; x.setLineDash([3, 5]);
  for (const [i, pw] of Pw.entries()) { if (i % 2) continue; const fl = proj([pw[0], 300, pw[2]], f * pw[2] / pw[2]); const flp = proj([pw[0] * 850 / 900, 300, pw[2]], 850); x.globalAlpha = 0.5; x.beginPath(); x.moveTo(P[i][0], P[i][1]); x.lineTo(flp[0], flp[1]); x.stroke(); x.setLineDash([]); x.beginPath(); x.ellipse(flp[0], flp[1], 14, 4, 0, 0, 7); x.stroke(); x.setLineDash([3, 5]); }
  x.restore();
  drawPoly(x, P, ICO, WHITE, 1.6, 0.9);
  drawPoly(x, Q, OCT, LAV, 1.3, 0.9 * (0.6 + 0.4 * a.rms));
  x.fillStyle = WHITE; for (const p of P) x.fillRect(p[0] - 3, p[1] - 3, 6, 6);
  x.save(); x.font = MONO(14); x.fillStyle = LAV; x.strokeStyle = LAV; x.lineWidth = 1;
  [0, 3, 7, 10].forEach((vi, n) => { const p = P[vi], w = Pw[vi]; x.beginPath(); x.moveTo(p[0], p[1]); x.lineTo(p[0] + 60, p[1] - 40); x.lineTo(p[0] + 190, p[1] - 40); x.stroke(); x.fillText(`${LETTERS[n]}.0${n + 1}  ${w[0].toFixed(0)},${w[1].toFixed(0)},${w[2].toFixed(0)}`, p[0] + 66, p[1] - 48); });
  x.restore();
  word(x, 'DIMENSION', 110, H * 0.8, U(200, 48), 48, { align: 'left', col: WHITE, track: 8, reveal: i => oE(pr(lt, 0.05 + i * 0.03, 0.4 + i * 0.03)) });
  word(x, '03', 110, H * 0.8 + 70, U(900, 48), 48, { align: 'left', col: LAV });
  label(x, `VEL ${(1100 + 300 * pulse).toFixed(0)} u/s   FOV 58.4`, 110, H * 0.8 - 60, pr(lt, 0, 0.5), LAV, 13);
  return { fg: WHITE, label: 'SCENE 04 — DEPTH', tgt: { x: W / 2, y: H / 2 - 20, r: 230 }, dark: true };
}

const NP = 1100, SPH = [], TOR = [];
for (let i = 0; i < NP; i++) {
  const y = 1 - 2 * (i + 0.5) / NP, r = Math.sqrt(1 - y * y), th = i * 2.39996;
  SPH.push([Math.cos(th) * r, y, Math.sin(th) * r]);
  const u = ((i * 0.618034) % 1) * Math.PI * 2, v = (i / NP) * Math.PI * 2 * 23;
  TOR.push([(1 + 0.36 * Math.cos(v)) * Math.cos(u) * 0.85, 0.36 * Math.sin(v) * 0.85, (1 + 0.36 * Math.cos(v)) * Math.sin(u) * 0.85]);
}
function sSphere(x, t) {
  bg(x, INK);
  const lt = t - B(10), m = ioC(pr(t, B(11), B(12) - 0.12)), pulse = beatPulse(t, 6), sc = 340 * (1 + 0.1 * pulse);
  const scanY = Math.sin(lt * 2.6) * 0.9, scr = [];
  const tilt = 0.35 + m * 0.75;
  // orbit rings behind
  for (let o = 0; o < 2; o++) {
    const tl = o ? 1.1 : -0.5, rr = o ? 1.45 : 1.3;
    x.save(); x.strokeStyle = o ? LAV : BLUE; x.lineWidth = 1.3; x.globalAlpha = 0.7; x.beginPath();
    for (let i = 0; i <= 120; i++) { const a = i / 120 * 6.283; let p = rotZ(rotX([Math.cos(a) * rr, 0, Math.sin(a) * rr], 1.2), tl); const q = proj([p[0] * sc, p[1] * sc, p[2] * sc + 1100], 1100); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
    x.stroke();
    for (let k = 0; k < 8; k++) { const a = lt * (o ? 1.6 : -1.2) - k * 0.05; let p = rotZ(rotX([Math.cos(a) * rr, 0, Math.sin(a) * rr], 1.2), tl); const q = proj([p[0] * sc, p[1] * sc, p[2] * sc + 1100], 1100); x.fillStyle = WHITE; x.globalAlpha = 1 - k / 8; x.beginPath(); x.arc(q[0], q[1], 6 - k * 0.6, 0, 7); x.fill(); }
    x.restore();
  }
  for (let i = 0; i < NP; i++) {
    let p = [lerp(SPH[i][0], TOR[i][0], m), lerp(SPH[i][1], TOR[i][1], m), lerp(SPH[i][2], TOR[i][2], m)];
    const inBand = Math.abs(p[1] - scanY) < 0.06;
    p = rotX(rotY(p, lt * 0.7), tilt);
    const q = proj([p[0] * sc, p[1] * sc, p[2] * sc + 1100], 1100), dpt = clamp((1 - p[2]) / 2);
    x.fillStyle = inBand ? WHITE : dpt > 0.5 ? WHITE : LAV; x.globalAlpha = inBand ? 1 : 0.3 + 0.6 * dpt;
    const s = inBand ? 5 : 1.2 + 2.4 * dpt; x.fillRect(q[0] - s / 2, q[1] - s / 2, s, s);
    if (i % 9 === 0 && dpt > 0.55) scr.push(q);
  }
  x.globalAlpha = 1;
  plexus(x, scr, 95, LAV, 0.55);
  // scan plane ring
  const rr = Math.sqrt(Math.max(0, 1 - scanY * scanY)) * (1 - m * 0.2);
  x.save(); x.strokeStyle = WHITE; x.globalAlpha = 0.8; x.lineWidth = 1.5; x.beginPath();
  for (let i = 0; i <= 90; i++) { const a = i / 90 * 6.283; let p = rotX(rotY([Math.cos(a) * rr * 1.05, scanY, Math.sin(a) * rr * 1.05], lt * 0.7), tilt); const q = proj([p[0] * sc, p[1] * sc, p[2] * sc + 1100], 1100); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
  x.stroke(); x.restore();
  label(x, `SLICE y=${scanY.toFixed(3)}`, W / 2 + sc * 1.1, H / 2 + scanY * sc * 0.9, 1, WHITE, 13);
  x.save(); x.globalCompositeOperation = 'difference';
  word(x, 'KIRO', W / 2, H / 2, U(900, 230), 230, { col: WHITE, track: 10, scale: 1 + 0.06 * pulse });
  x.restore();
  label(x, m < 0.5 ? 'POINTS 1100  /  SPHERE  →  TORUS' : 'POINTS 1100  /  TORUS  ' + (m * 100).toFixed(0) + '%', W / 2, H / 2 + 300, 1, LAV, 16, 'center');
  return { fg: WHITE, label: 'SCENE 05 — CLOUD', tgt: { x: W / 2, y: H / 2, r: 290 }, dark: true };
}

const BUILD = [[12, 13, 0], [13, 14, 1], [14, 14.5, 2], [14.5, 15, 3], [15, 15.25, 4], [15.25, 15.5, 5], [15.5, 15.75, 6], [15.75, 16, 7]];
function sBuild(x, t) {
  const cut = BUILD.find(c => t >= B(c[0]) && t < B(c[1])) || BUILD[BUILD.length - 1];
  const v = cut[2], lt = t - B(cut[0]), dur = B(cut[1]) - B(cut[0]);
  let fg = WHITE, bgc = INK, tgt = { x: W / 2, y: H / 2, r: 300 };
  if (v === 0) {
    bg(x, INK);
    grid(x, 80, BLUE, 0.25, lt * 200);
    const off = 26 + 50 * (1 - oE(lt / 0.4));
    for (let e = 4; e >= 1; e--) word(x, 'DISORDER', W / 2 - e * 34 * (1 - oE(lt / 0.5) * 0.5), H / 2, U(900, 190), 190, { col: LAV, track: 4, stroke: true, lw: 1.5, scale: 1 });
    x.globalAlpha = 1;
    for (const [top, dx] of [[true, -off], [false, off]]) { x.save(); x.beginPath(); top ? x.rect(0, 0, W, H / 2 + 4) : x.rect(0, H / 2 + 4, W, H); x.clip(); word(x, 'DISORDER', W / 2 + dx, H / 2, U(900, 190), 190, { col: WHITE, track: 4 }); x.restore(); }
    x.fillStyle = BLUE; x.fillRect(0, H / 2 + 1, W * oE(lt / 0.3), 6);
    for (let i = 0; i < 6; i++) { const yy = hash(i + Math.floor(lt * 12)) * H, ww = 60 + hash(i * 3 + Math.floor(lt * 12)) * 300; x.fillStyle = i % 2 ? BLUE : WHITE; x.globalAlpha = 0.8; x.fillRect(hash(i * 7 + Math.floor(lt * 12)) * W, yy, ww, 6); }
    x.globalAlpha = 1;
    label(x, '01 / dis—order  ::  entropy ' + (lt / dur).toFixed(3), W / 2 - 520, H / 2 - 150, pr(lt, 0, 0.3), LAV, 18);
    tgt = { x: W / 2, y: H / 2, r: 560 };
  } else if (v === 1) {
    bgc = PAPER; bg(x, PAPER); wedge(x); fg = BLUE;
    grid(x, 60, LAV, 0.3, -lt * 100);
    mark(x, W * 0.24, H / 2, 105, t, BLUE, oE(lt / 0.35));
    x.save(); x.strokeStyle = BLUE; x.lineWidth = 2; x.beginPath(); const la = lt * 7; x.arc(W * 0.24, H / 2, 140, la, la + 4.6); x.stroke();
    const ex = W * 0.24 + Math.cos(la + 4.6) * 140, ey = H / 2 + Math.sin(la + 4.6) * 140; x.fillStyle = BLUE; x.beginPath(); x.arc(ex, ey, 7, 0, 7); x.fill(); x.restore();
    ticks(x, W * 0.24, H / 2, 160, 60, 5, -lt, BLUE, 0.6);
    x.save(); x.beginPath(); x.rect(W * 0.33, 0, W, H); x.clip();
    word(x, 'endless', W * 0.33 + (1 - oE(lt / 0.45)) * -500, H / 2, '800 230px "Syne"', 200, { align: 'left', col: BLUE, dy: i => Math.sin(lt * 10 + i * 0.8) * 10 });
    x.restore();
    label(x, '02 / kiro—loop  ∞  iter ' + Math.floor(lt * 240), W * 0.335, H / 2 + 150, pr(lt, 0, 0.3), BLUE, 18);
    tgt = { x: W * 0.24, y: H / 2, r: 170 };
  } else if (v >= 2 && v <= 5) {
    const bgs = [BLUE, INK, PAPER, BLUE], fgs = [WHITE, WHITE, BLUE, WHITE];
    bgc = bgs[v - 2]; fg = fgs[v - 2]; bg(x, bgc);
    const s = lerp(1.12, 1, oE(lt / dur));
    ticks(x, W / 2, H / 2, 470, 144, 8, lt * (v % 2 ? 1.5 : -1.5), fg, 0.7);
    dashedRing(x, W / 2, H / 2, 520, -lt * 2, fg, 0.5, 2, 36, 0.4);
    if (v === 5) { mark(x, W / 2, H / 2, 400 * s, t, fg, 1, { spin: lt * 2 }); dashedRing(x, W / 2, H / 2, 300, lt * 4, fg, 0.6, 1.5, 12); }
    else {
      word(x, LETTERS[v - 2], W / 2, H / 2 + 20, U(900, 1050), 1050, { col: fg, stroke: true, lw: 2, scale: s * 1.12 });
      word(x, LETTERS[v - 2], W / 2, H / 2 + 20, U(900, 1050), 1050, { col: fg, scale: s });
    }
    x.font = MONO(22); x.fillStyle = fg; x.fillText(`${LETTERS[v - 2]}  /  0${v - 1}`, 80, 120);
    label(x, `U+${LETTERS[v - 2].charCodeAt(0).toString(16).toUpperCase().padStart(4, '0')}  ::  0x${(LETTERS[v - 2].charCodeAt(0) * 2654435761 >>> 0).toString(16).toUpperCase()}`, 80, 150, pr(lt, 0, dur * 0.8), fg, 14);
    tgt = { x: W / 2, y: H / 2, r: 420 };
  } else if (v === 6) {
    bg(x, INK);
    for (let e = 5; e >= 1; e--) word(x, 'KIRO', W / 2, H / 2, U(900, 260), 260, { col: LAV, track: 8, stroke: true, lw: 1.2, scale: 1 + e * 0.12 * oC(lt / dur) });
    word(x, 'KIRO', W / 2, H / 2, U(900, 260), 260, { col: WHITE, track: 8, scale: 1 + 0.12 * oC(lt / dur) });
  } else {
    bg(x, INK);
    const font = U(900, 260); const { ws, total } = layout(x, 'KIRO', font, 8);
    const ox = W / 2 - total / 2 + ws[0] + ws[1] + ws[2] + 24 + ws[3] * 0.11;
    const z = Math.exp(Math.log(60) * Math.pow(lt / dur, 2.2));
    x.save(); x.translate(ox, H / 2); x.scale(z, z); x.translate(-ox, -H / 2);
    word(x, 'KIRO', W / 2, H / 2, font, 260, { col: WHITE, track: 8 }); x.restore();
    tgt = null;
  }
  const p = pr(t, B(12), B(16)), bc = bgc === PAPER ? BLUE : WHITE;
  if (v !== 7) {
    x.fillStyle = bc; x.globalAlpha = 0.25; x.fillRect(80, H - 120, W - 160, 3); x.globalAlpha = 1; x.fillRect(80, H - 120, (W - 160) * p, 3);
    x.font = MONO(16); x.fillText(`LOADING KIRO  ${String(Math.floor(p * 100)).padStart(3, '0')}%`, 80, H - 140);
    // intensity meter
    for (let i = 0; i < 24; i++) { x.globalAlpha = i / 24 < p ? 0.9 : 0.2; x.fillRect(W - 110, H * 0.75 - i * 16, 26, 10); }
    x.globalAlpha = 1;
  }
  return { fg: bc, label: 'SCENE 06 — RISE', tgt, dark: bgc !== PAPER };
}

const SHARDS = Array.from({ length: 90 }, (_, i) => ({ a: hash(i) * 6.283, sp: 500 + hash(i + 99) * 2000, sz: 18 + hash(i + 7) * 80, rs: (hash(i + 3) - 0.5) * 10, c: [WHITE, BLUE, LAV][i % 3], k: i % 3 === 0 ? 17 : 16 }));
function sImpact(x, t) {
  bg(x, INK);
  const lt = t - B(16), b = t < B(17) ? 0 : 1;
  // light rays
  x.save(); x.translate(W / 2, H / 2); x.rotate(lt * 0.4);
  for (let i = 0; i < 12; i++) { x.rotate(Math.PI / 6); const g = x.createLinearGradient(0, 0, 1100, 0); g.addColorStop(0, 'rgba(38,38,230,0.35)'); g.addColorStop(1, 'rgba(38,38,230,0)'); x.fillStyle = g; x.beginPath(); x.moveTo(0, 0); x.lineTo(1100, -90); x.lineTo(1100, 90); x.closePath(); x.fill(); }
  x.restore();
  x.save(); x.strokeStyle = WHITE; x.lineWidth = 2; x.globalAlpha = 0.3;
  for (let i = 0; i < 90; i++) { const a = hash(i * 3.3) * 6.283, r1 = ((hash(i) * 1400 + lt * 2800) % 1400) + 90; x.beginPath(); x.moveTo(W / 2 + Math.cos(a) * r1, H / 2 + Math.sin(a) * r1); x.lineTo(W / 2 + Math.cos(a) * (r1 + 140), H / 2 + Math.sin(a) * (r1 + 140)); x.stroke(); }
  x.restore();
  for (const k of [16, 17]) if (t >= B(k)) {
    for (const [dl, c] of [[0, k === 16 ? WHITE : LAV], [0.08, BLUE]]) {
      const u = pr(t, B(k) + dl, B(k) + dl + 0.6); if (u >= 1 || u <= 0) continue;
      x.strokeStyle = c; x.globalAlpha = 1 - u; x.lineWidth = 2 + 10 * (1 - u); x.beginPath(); x.arc(W / 2, H / 2, 80 + oE(u) * 1300, 0, 7); x.stroke(); x.globalAlpha = 1;
    }
  }
  for (const s of SHARDS) {
    if (t < B(s.k)) continue; const l = t - B(s.k), d = s.sp * l * (1 - 0.3 * l) + 60;
    x.save(); x.globalAlpha = clamp(1 - l * 0.9); x.translate(W / 2 + Math.cos(s.a) * d, H / 2 + Math.sin(s.a) * d); x.rotate(s.rs * l + s.a);
    x.fillStyle = s.c; x.beginPath(); x.moveTo(0, -s.sz); x.lineTo(s.sz * 0.3, s.sz * 0.6); x.lineTo(-s.sz * 0.25, s.sz * 0.2); x.closePath(); x.fill(); x.restore();
  }
  const sc = 1 + 0.22 * dec(t, B(16 + b), 10), depth = Math.round(lerp(4, 22, oE(pr(lt, 0, 0.5))));
  const ang = Math.PI * 0.25 + Math.sin(lt * 2.2) * 0.9;
  if (b === 0) extrude(x, 'KIRO', W / 2, H / 2, U(900, 400), 400, depth, ang, WHITE, DEEP, 10, sc);
  else {
    extrude(x, 'KIRO', W / 2, H / 2, U(900, 400), 400, depth, ang + Math.PI, BLUE, INK, 10, sc);
    word(x, 'KIRO', W / 2, H / 2, U(900, 400), 400, { col: WHITE, track: 10, scale: sc, stroke: true, lw: 5 });
  }
  label(x, `IMPACT  ::  FORCE ${(aud(t).rms * 100).toFixed(1)}  ::  DEPTH ${depth}`, W / 2, H / 2 + 280, 1, LAV, 15, 'center');
  return { fg: WHITE, label: 'SCENE 07 — IMPACT', tgt: { x: W / 2, y: H / 2, r: 560 }, dark: true };
}

function sTunnel(x, t) {
  bg(x, INK);
  const lt = t - B(18);
  const rg = x.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 700);
  rg.addColorStop(0, 'rgba(38,38,230,0.55)'); rg.addColorStop(1, 'rgba(7,7,12,0)'); x.fillStyle = rg; x.fillRect(0, 0, W, H);
  const steps = lt / BP, fb = Math.floor(steps), travel = lt * 1400 + (fb + oE(clamp((steps - fb) * 2.5))) * 320;
  const N = 14, sp = 260, f = 800, R = 520;
  x.save(); x.translate(W / 2, H / 2); x.rotate(lt * 0.35); x.translate(-W / 2, -H / 2);
  // warp stars
  x.strokeStyle = WHITE; x.lineWidth = 1.5;
  for (const s of STARS) { const z = ((s[2] - travel * 2.2) % 4000 + 4000) % 4000 + 30; const p1 = proj([s[0] * 0.6, s[1] * 0.6, z], f), p2 = proj([s[0] * 0.6, s[1] * 0.6, z + 220], f); x.globalAlpha = clamp(1 - z / 4000) * 0.8; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  const rings = [];
  for (let i = 0; i < N; i++) rings.push({ i, z: (((i * sp - travel) % (N * sp)) + N * sp) % (N * sp) + 70 });
  rings.sort((a, b) => b.z - a.z);
  for (const { i, z } of rings) {
    const r = f * R / z; if (r > 1500) continue;
    const a = clamp((N * sp - z) / (N * sp * 0.6)) * clamp((1500 - r) / 400), col = i % 2 ? WHITE : LAV;
    x.strokeStyle = col; x.globalAlpha = a; x.lineWidth = Math.max(1, f * 5 / z);
    if (i % 3 === 0) dashedRing(x, W / 2, H / 2, r, i + lt, col, a, Math.max(1, f * 8 / z), 16, 0.6);
    else { x.beginPath(); x.arc(W / 2, H / 2, r, 0, 7); x.stroke(); }
    if (f * 40 / z > 5) ctext(x, 'KIRO • ', W / 2, H / 2, r * 0.9, (i % 2 ? 1 : -1) * lt * 0.9 + i * 0.4, f * 40 / z, col, a);
  }
  x.globalAlpha = 1; x.restore();
  ticks(x, W / 2, H / 2, 150, 72, 7, lt * 1.5, WHITE, 0.8);
  ticks(x, W / 2, H / 2, 175, 36, 5, -lt * 2, LAV, 0.7, 2, 3);
  mark(x, W / 2, H / 2, 70 + 45 * beatPulse(t, 7), t, WHITE, 1, { disc: INK });
  label(x, `WARP ${(1.4 + fb * 0.32 + oE(clamp((steps - fb) * 2.5)) * 0.32).toFixed(2)}c  ::  RING ${String(N).padStart(2, '0')}`, W / 2, H / 2 + 230, 1, WHITE, 15, 'center');
  return { fg: WHITE, label: 'SCENE 08 — TUNNEL', tgt: { x: W / 2, y: H / 2, r: 200 }, dark: true };
}

function sMirror(x, t) {
  const lt = t - B(20), b = t < B(21) ? 0 : 1;
  const Ac = b ? INK : PAPER, Bc = b ? PAPER : INK, ca = b ? WHITE : BLUE, cb = b ? BLUE : WHITE;
  const slide = (1 - oE(pr(t, B(20 + b), B(20 + b) + 0.35))) * 120;
  const rp = ioC(pr(t, B(20), B(22) - 0.1));
  const content = col => {
    rosette(x, W / 2, H / 2, 12, 5, 8, 430, lt * 0.6, rp, col, 1.3, 0.85);
    spiroRig(x, W / 2, H / 2, 12, 5, 8, 430, lt * 0.6, rp, col, 0.8);
    word(x, 'KIRO', W * 0.255, H / 2 + slide, U(900, 190), 190, { col, track: 10 });
    label(x, 'infinite  /  extension', W * 0.1, H / 2 + 190 - slide, pr(lt, 0.05, 0.4), col, 18);
    x.fillStyle = col; for (let i = 0; i < 6; i++) x.fillRect(W * 0.1 + i * 20, H / 2 - 190, 7, 7);
    // scan beam
    const bx = (lt * 900) % (W / 2);
    x.save(); x.fillStyle = col; x.globalAlpha = 0.5; x.fillRect(bx, 0, 2, H); x.globalAlpha = 0.08; x.fillRect(bx - 60, 0, 60, H); x.restore();
    // vertical type
    x.save(); x.translate(110, H / 2 + 260); x.rotate(-Math.PI / 2); x.font = MONO(14); x.fillStyle = col; x.fillText(decode('K  I  R  O  —  AXIS  SYMMETRY', pr(lt, 0, 0.6), 4), 0, 0); x.restore();
  };
  x.save(); x.beginPath(); x.rect(0, 0, W / 2, H); x.clip(); bg(x, Ac); content(ca); x.restore();
  x.save(); x.beginPath(); x.rect(W / 2, 0, W / 2, H); x.clip(); x.translate(W, 0); x.scale(-1, 1); bg(x, Bc); content(cb); x.restore();
  x.fillStyle = LAV; x.fillRect(W / 2 - 1, 0, 2, H * oE(pr(lt, 0, 0.3)));
  return { fg: LAV, label: 'SCENE 09 — MIRROR', tgt: { x: W * 0.255, y: H / 2, r: 260 }, dark: true };
}

const WALL_FONTS = [U(900, 104), '400 118px "Anton"', '800 104px "Syne"', '400 100px "Major Mono Display"', U(200, 104), '400 112px "Archivo Black"'];
function sWall(x, t) {
  const lt = t - B(22);
  const inv = t >= B(23) && Math.floor((t - B(23)) / (BP / 4)) % 2 === 1;
  const bgc = inv ? WHITE : INK, col = inv ? INK : WHITE;
  bg(x, bgc);
  x.save(); x.translate(W / 2, H / 2); x.transform(1, -0.12 + 0.06 * Math.sin(lt * 4), 0.18, 1, 0, 0); x.scale(1.15, 1.15); x.translate(-W / 2, -H / 2);
  const rowH = 122, hlRow = 1 + (Math.floor(lt / (BP / 2)) % 9);
  for (let j = -1; j < 11; j++) {
    const y = H / 2 + (j - 4.5) * rowH, dir = j % 2 ? 1 : -1, font = WALL_FONTS[((j % 6) + 6) % 6];
    const txt = j % 3 === 0 ? 'KIRO  SIGNAL  ' : j % 3 === 1 ? 'KIRO  FORM  ' : 'KIRO  NOISE  ';
    x.font = font; const unit = x.measureText(txt).width;
    const off = dir * lt * (900 + hash(j + 3) * 1300) + hash(j + 5) * unit;
    let px = ((off % unit) + unit) % unit - unit * 2;
    if (j === hlRow) { x.fillStyle = BLUE; x.fillRect(-500, y - rowH / 2 + 4, W + 1000, rowH - 8); }
    x.fillStyle = j === hlRow ? WHITE : col; x.globalAlpha = j === hlRow ? 1 : 0.8;
    for (; px < W + unit; px += unit) x.fillText(txt, px, y + 40);
    x.globalAlpha = 1;
  }
  x.restore();
  // vertical scanner + magnifier ring
  const sxp = W * (0.15 + 0.7 * ((lt / (BP * 2)) % 1));
  x.fillStyle = BLUE; x.fillRect(sxp - 1, 0, 3, H);
  x.save(); x.strokeStyle = BLUE; x.lineWidth = 3; x.fillStyle = bgc; x.beginPath(); x.arc(sxp, H / 2, 120, 0, 7); x.fill(); x.stroke();
  mark(x, sxp, H / 2, 85, t, BLUE, 1); x.restore();
  label(x, `X ${sxp.toFixed(0)}  ::  ROWS 12  ::  FONTS 6`, sxp + 140, H / 2 - 100, 1, BLUE, 13);
  return { fg: inv ? INK : WHITE, label: 'SCENE 10 — WALL', tgt: { x: sxp, y: H / 2, r: 150 }, dark: !inv };
}

const RSETS = [[8, 3, 5], [11, 4, 7], [9, 2, 6], [13, 5, 8]];
const PLX = Array.from({ length: 110 }, (_, i) => ({ r: 230 + hash(i) * 520, a: hash(i + 50) * 6.283, s: (0.2 + hash(i + 9) * 0.6) * (i % 2 ? 1 : -1) }));
function sBloom(x, t) {
  bg(x, INK);
  const lt = t - B(24), bi = clamp(Math.floor(lt / BP), 0, 3), bt = B(24 + bi);
  const [R, r, d] = RSETS[bi], p = oE(pr(t, bt, bt + 0.4)), pop = 1 + 0.08 * dec(t, bt, 8);
  const layers = [[BLUE, 500, lt * 0.5, 2.2], [LAV, 420, -lt * 0.7, 1.4], [WHITE, 340, lt * 0.9, 1.1]];
  gx.setTransform(1, 0, 0, 1, 0, 0); gx.fillStyle = '#000'; gx.fillRect(0, 0, W / 2, H / 2);
  for (const [c, s, rot, lw] of layers) rosette(gx, W / 4, H / 4, R, r, d, s * pop / 2, rot, p, c, lw, 1);
  x.save(); x.globalCompositeOperation = 'lighter'; x.filter = 'blur(14px)'; x.drawImage(G, 0, 0, W, H); x.filter = 'none'; x.restore();
  for (const [c, s, rot, lw] of layers) rosette(x, W / 2, H / 2, R, r, d, s * pop, rot, p, c, lw, 1);
  spiroRig(x, W / 2, H / 2, R, r, d, 340 * pop, lt * 0.9, p, WHITE, 0.9);
  const pts = PLX.map(q => { const a = q.a + lt * q.s; return [W / 2 + Math.cos(a) * q.r, H / 2 + Math.sin(a) * q.r * 0.9]; });
  plexus(x, pts, 120, LAV, 0.5);
  x.fillStyle = WHITE; for (const q of pts) x.fillRect(q[0] - 1.5, q[1] - 1.5, 3, 3);
  for (let k = 0; k <= bi; k++) { const u = pr(t, B(24 + k), B(24 + k) + 0.7); if (u < 1) { x.strokeStyle = WHITE; x.globalAlpha = 1 - u; x.lineWidth = 2; x.beginPath(); x.arc(W / 2, H / 2, 170 + u * 700, 0, 7); x.stroke(); x.globalAlpha = 1; } }
  ticks(x, W / 2, H / 2, 190, 90, 6, lt, WHITE, 0.7);
  mark(x, W / 2, H / 2, 150 * pop, t, WHITE, 1, { disc: INK });
  label(x, `HYPOTROCHOID  R${R} r${r} d${d}  ::  k=${((R - r) / r).toFixed(3)}`, 110, H - 130, pr(t, bt, bt + 0.3), LAV, 16, 'left', bi);
  return { fg: WHITE, label: 'SCENE 11 — BLOOM', tgt: { x: W / 2, y: H / 2, r: 200 }, dark: true };
}

const MONTAGE = [[sBoot, B(3) + 0.4], [sLight, B(5) + 0.2], [sMarquee, B(7) + 0.1], [sGrid, B(9)], [sSphere, B(11) + 0.3], [sImpact, B(16) + 0.05], [sTunnel, B(19)], [sBloom, B(25) + 0.3]];
function sMontage(x, t) {
  const i = clamp(Math.floor((t - B(26)) / (BP / 2)), 0, 7);
  const [fn, rep] = MONTAGE[i];
  const lt = t - B(26) - i * BP / 2;
  x.save(); x.translate(W / 2, H / 2); const z = 1.08 - 0.08 * oE(lt / 0.25); x.scale(z, z); x.translate(-W / 2, -H / 2);
  const r = fn(x, rep + lt); x.restore();
  label(x, `RECALL ${String(i + 1).padStart(2, '0')} / 08`, W / 2, 110, 1, r.fg, 16, 'center');
  return { ...r, label: 'SCENE 12 — RECALL' };
}

function sOutro(x, t) {
  const lt = t - B(28);
  if (t >= 16.02) {
    bg(x, INK); const a = 1 - pr(t, 16.15, 16.5);
    x.globalAlpha = a; mark(x, W / 2, H / 2 - 30, 34, t, WHITE, 1);
    x.font = MONO(20); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('K I R O', W / 2, H / 2 + 50); x.textAlign = 'left'; x.globalAlpha = 1;
    return { fg: WHITE, label: 'END', nohud: true };
  }
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.25);
  const mx = W * 0.3, gA = pr(t, B(28) + 0.1, B(28) + 0.5) * (1 - pr(t, 15.35, 15.8));
  rosette(x, mx, H / 2, 8, 3, 5, 330, lt * 0.15, oC(pr(t, B(28), B(30))), BLUE, 1, 0.3);
  // construction guides
  x.save(); x.strokeStyle = BLUE; x.lineWidth = 1; x.globalAlpha = 0.6 * gA; x.setLineDash([4, 6]);
  for (const k of [1.25, 1.618, 2.0]) { x.beginPath(); x.arc(mx, H / 2, 165 * k * oE(pr(t, B(28), B(29))), 0, 7); x.stroke(); }
  x.beginPath(); x.moveTo(mx, 0); x.lineTo(mx, H); x.moveTo(0, H / 2); x.lineTo(W, H / 2);
  x.moveTo(mx - 400, H / 2 - 400); x.lineTo(mx + 400, H / 2 + 400); x.moveTo(mx - 400, H / 2 + 400); x.lineTo(mx + 400, H / 2 - 400); x.stroke();
  x.restore();
  if (gA > 0) { label(x, 'φ 1.618', mx + 165 * 1.618 * 0.71 + 8, H / 2 - 165 * 1.618 * 0.71, gA, BLUE, 12); label(x, 'r 165', mx + 170, H / 2 - 8, gA, BLUE, 12); }
  mark(x, mx, H / 2, 165, t, BLUE, pr(t, B(28), B(29) + 0.1), { disc: PAPER });
  const track = lerp(4, 26, oC(pr(t, B(28), 16)));
  const pos = word(x, 'KIRO', W * 0.43, H / 2 - 10, U(900, 240), 240, { align: 'left', col: BLUE, track, reveal: i => oE(pr(t, B(28) + 0.12 + i * 0.1, B(28) + 0.5 + i * 0.1)) });
  const ww = pos[3].x + pos[3].w - pos[0].x;
  // letter guides + measures
  x.save(); x.strokeStyle = BLUE; x.lineWidth = 1; x.globalAlpha = 0.55 * gA;
  for (const p of pos) { x.beginPath(); x.moveTo(p.x, H / 2 - 220); x.lineTo(p.x, H / 2 + 120); x.moveTo(p.x + p.w, H / 2 - 220); x.lineTo(p.x + p.w, H / 2 + 120); x.stroke(); }
  for (const gy of [H / 2 - 97, H / 2 + 77]) { x.beginPath(); x.moveTo(W * 0.41, gy); x.lineTo(W * 0.43 + ww + 60, gy); x.stroke(); }
  x.restore();
  if (gA > 0) {
    pos.slice(0, 3).forEach((p, i) => measure(x, p.x + p.w, pos[i + 1].x, H / 2 - 160, BLUE, `${track.toFixed(0)}`, gA * 0.9));
    label(x, 'CAP HEIGHT 174', W * 0.43 + ww + 70, H / 2 - 92, gA, BLUE, 12);
    label(x, 'BASELINE', W * 0.43 + ww + 70, H / 2 + 82, gA, BLUE, 12);
  }
  x.fillStyle = BLUE; x.fillRect(W * 0.43, H / 2 + 135, ww * oE(pr(t, B(29), B(29) + 0.5)), 3);
  label(x, 'VISUAL SIGNAL  —  2026', W * 0.43, H / 2 + 180, pr(t, B(29) + 0.1, B(29) + 0.6), BLUE, 22, 'left', 9);
  return { fg: BLUE, label: 'SCENE 13 — KIRO', tgt: gA > 0.05 ? { x: mx, y: H / 2, r: 210 } : null };
}

const SCENES = [[0, B(4), sBoot], [B(4), B(6), sLight], [B(6), B(8), sMarquee], [B(8), B(10), sGrid], [B(10), B(12), sSphere], [B(12), B(16), sBuild],
  [B(16), B(18), sImpact], [B(18), B(20), sTunnel], [B(20), B(22), sMirror], [B(22), B(24), sWall], [B(24), B(26), sBloom], [B(26), B(28), sMontage], [B(28), 99, sOutro]];
const SHUT = { [B(4)]: INK, [B(6)]: WHITE, [B(8)]: BLUE, [B(10)]: LAV, [B(12)]: BLUE, [B(18)]: BLUE, [B(20)]: WHITE, [B(22)]: BLUE, [B(24)]: LAV, [B(28)]: BLUE };

const HITS = [];
for (let k = 0; k < 32; k++) HITS.push([B(k), k >= 16 && k < 28 ? 1 : k >= 12 && k < 16 ? 0.6 : 0.35]);
for (const h of [14.5, 15.25, 15.5, 15.75]) HITS.push([B(h), 0.65]);
for (let i = 1; i < 8; i += 2) HITS.push([B(26) + i * BP / 2, 0.9]);
HITS.push([15.9, 0.8]);
const hitAmt = t => HITS.reduce((m, [ht, s]) => Math.max(m, s * dec(t, ht, 13)), 0);

function drawScene(t) {
  NOW = t;
  sx.setTransform(1, 0, 0, 1, 0, 0); sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over'; sx.filter = 'none';
  const sc = SCENES.find(s => t >= s[0] && t < s[1]);
  sx.save(); const r = sc[2](sx, t); sx.restore();
  sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over';
  if (SHUT[sc[0]]) shutter(sx, t - sc[0], SHUT[sc[0]]);
  const fl = Math.max(dec(t, B(16), 9), t >= B(15.75) && t < B(16) ? Math.pow(pr(t, B(15.75), B(16)), 4) : 0);
  if (fl > 0.01) { sx.fillStyle = WHITE; sx.globalAlpha = fl; sx.fillRect(0, 0, W, H); sx.globalAlpha = 1; }
  if (!r.nohud) tech(sx, t, r.fg, r.tgt, r.label, r.dark);
}

const SAMPLES = Number(process.env.SAMPLES || 3), SHUTTER = 0.5 / 60;
function frame(t, fi) {
  // motion blur: average subframes
  for (let s = 0; s < SAMPLES; s++) {
    const ts = Math.max(0, t - (SAMPLES > 1 ? (s / (SAMPLES - 1)) * SHUTTER : 0));
    drawScene(ts);
    ax.globalCompositeOperation = 'source-over'; ax.globalAlpha = 1 / (s + 1); ax.drawImage(S, 0, 0);
  }
  ax.globalAlpha = 1;
  const h = hitAmt(t), inDrop = t >= B(16) && t < B(28), shake = inDrop ? h : h * 0.3;
  const ox = (hash(fi * 1.7) - 0.5) * 34 * shake, oy = (hash(fi * 2.3 + 5) - 0.5) * 34 * shake;
  const zs = 1 + 0.035 * shake + (inDrop ? 0.012 : 0), d = 1.5 + h * (inDrop ? 16 : 8);
  const place = (ctx, src, dx) => { ctx.save(); ctx.translate(W / 2 + ox + dx, H / 2 + oy); ctx.scale(zs, zs); ctx.drawImage(src, -W / 2, -H / 2); ctx.restore(); };
  t1.globalCompositeOperation = 'source-over'; t1.drawImage(A, 0, 0); t1.globalCompositeOperation = 'multiply'; t1.fillStyle = '#ff0000'; t1.fillRect(0, 0, W, H);
  t2.globalCompositeOperation = 'source-over'; t2.drawImage(A, 0, 0); t2.globalCompositeOperation = 'multiply'; t2.fillStyle = '#00ffff'; t2.fillRect(0, 0, W, H);
  cx.globalCompositeOperation = 'source-over'; cx.fillStyle = '#000'; cx.fillRect(0, 0, W, H);
  place(cx, T2, -d); cx.globalCompositeOperation = 'lighter'; place(cx, T1, d); cx.globalCompositeOperation = 'source-over';
  if (h > 0.3) {
    t1.globalCompositeOperation = 'source-over'; t1.drawImage(C, 0, 0);
    const n = Math.floor(3 + h * 6);
    for (let i = 0; i < n; i++) {
      const y = hash(fi * 7.1 + i * 3.3) * H, hh = 6 + hash(fi + i * 9.7) * 70, dx = (hash(fi * 3.7 + i) - 0.5) * 220 * h;
      cx.drawImage(T1, 0, y, W, hh, dx, y, W, hh);
      if (hash(i * 5 + fi) > 0.7) { cx.globalCompositeOperation = 'difference'; cx.fillStyle = WHITE; cx.globalAlpha = 0.9; cx.fillRect(dx * 0.5, y, W, hh * 0.3); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over'; }
    }
  }
  cx.globalCompositeOperation = 'overlay'; cx.globalAlpha = 0.09; cx.drawImage(grains[fi % 4], 0, 0, W, H); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  const vg = cx.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.05);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.38)'); cx.fillStyle = vg; cx.fillRect(0, 0, W, H);
}

const mode = process.argv[2] || 'video';
if (mode === 'sheet') {
  const times = process.argv[3].split(',').map(Number), cols = Number(process.env.COLS || 3), tw = 640, th = 360;
  const sheet = createCanvas(tw * cols, th * Math.ceil(times.length / cols)), shx = sheet.getContext('2d');
  times.forEach((tt, i) => { frame(tt, Math.round(tt * 60)); shx.drawImage(C, (i % cols) * tw, Math.floor(i / cols) * th, tw, th); shx.fillStyle = '#f0f'; shx.font = MONO(14); shx.fillText(tt.toFixed(2), (i % cols) * tw + 6, Math.floor(i / cols) * th + 16); });
  fs.writeFileSync(process.argv[4], sheet.toBuffer('image/jpeg', 88));
} else {
  const FPS = 60, out = process.argv[3], N = Math.ceil(DUR * FPS);
  const from = Number(process.argv[4] || 0), to = Math.min(N, Number(process.argv[5] || N));
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  (async () => {
    const t0 = Date.now();
    for (let fi = from; fi < to; fi++) {
      frame(fi / FPS, fi);
      if (!ff.stdin.write(C.data())) await new Promise(r => ff.stdin.once('drain', r));
      if (fi % 60 === 0) console.log(`frame ${fi}/${to}  ${((Date.now() - t0) / 1000).toFixed(1)}s`);
    }
    ff.stdin.end();
  })();
}
