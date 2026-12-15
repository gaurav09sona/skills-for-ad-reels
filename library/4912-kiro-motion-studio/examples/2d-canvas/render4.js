// KIRO v3 — layered, beat-synced, audio-reactive motion graphics
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas');
const fs = require('fs');
const { spawn } = require('child_process');
const FD = __dirname + '/../fonts/';
for (const f of fs.readdirSync(FD)) GlobalFonts.registerFromPath(FD + f);
const AUD = JSON.parse(fs.readFileSync(__dirname + '/audio_k3.json'));

const W = 1920, H = 1080;
const INK = '#07070c', PAPER = '#f1f0fa', BLUE = '#2626e6', LAV = '#b6b2f6', WHITE = '#ffffff', DEEP = '#15157e';
const BP = 0.46935, B0 = 0.056, B = k => B0 + k * BP, DUR = 61.6;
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
const CJKG = '数据模型生成智能流程代码实战方法作品算力信号执行交付';
function decode(str, u, seed = 0) {
  const n = str.length, k = Math.floor(u * n); let o = '';
  for (let i = 0; i < n; i++) {
    if (str[i] === ' ') { o += ' '; continue; }
    if (i < k) o += str[i];
    else if (i < k + 5 && u > 0) { const hh = hash(i * 31 + seed + Math.floor(NOW * 30)); o += str.charCodeAt(i) > 0x2e80 ? CJKG[Math.floor(hh * CJKG.length)] : GL[Math.floor(hh * GL.length)]; }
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
  x.fillText('KIRO  /  AI NEWS FLASH', m, m);
  const fr = Math.floor(t * 60), ss = String(Math.floor(t)).padStart(2, '0'), ff = String(fr % 60).padStart(2, '0');
  x.textAlign = 'right'; x.fillText(`TC 00:00:${ss}:${ff}`, W - m, m + 46);
  x.font = MONO(11); x.globalAlpha = 0.55; x.fillText(`RMS ${a.rms.toFixed(3)}  /  BAR ${String(Math.max(0, Math.floor(curBeat(t) / 4)) + 1).padStart(2, '0')}`, W - m, m + 68);
  x.font = MONO(15); x.globalAlpha = 0.85;
  x.textBaseline = "bottom"; x.fillText(lab, W - m, H - m);
  x.textAlign = 'left'; x.fillText('127.8 BPM  —  4/4', m, H - m);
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
    label(x, 'AI × EXECUTION  /  SYSTEM ONLINE', W / 2, H / 2 + 225, pr(t, B(3), B(3) + 0.4), LAV, 20, 'center', 3);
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

// ---- showcase helpers ----

const ZH = (w, s) => `${w} ${s}px "Noto Sans SC"`;
const NB = n => B(4 * n);
const M = createCanvas(960, 540), mxx = M.getContext('2d');
function mini(fn, tt) {
  const keep = NOW;
  mxx.setTransform(1, 0, 0, 1, 0, 0); mxx.globalAlpha = 1; mxx.globalCompositeOperation = 'source-over'; mxx.filter = 'none';
  mxx.fillStyle = INK; mxx.fillRect(0, 0, 960, 540);
  mxx.setTransform(0.5, 0, 0, 0.5, 0, 0); mxx.save(); fn(mxx, tt); mxx.restore();
  NOW = keep; return M;
}
function miniFrame(x, fn, tt, X, Y, w, h, col = WHITE, lw = 1.5) {
  const m = mini(fn, tt), a = w / h;
  let sw = 960, sh = 960 / a; if (sh > 540) { sh = 540; sw = 540 * a; }
  x.drawImage(m, (960 - sw) / 2, (540 - sh) / 2, sw, sh, X, Y, w, h);
  if (lw) { x.save(); x.strokeStyle = col; x.lineWidth = lw; x.strokeRect(X, Y, w, h); x.restore(); }
}
function rr(x, X, Y, w, h, r) { x.beginPath(); x.moveTo(X + r, Y); x.arcTo(X + w, Y, X + w, Y + h, r); x.arcTo(X + w, Y + h, X, Y + h, r); x.arcTo(X, Y + h, X, Y, r); x.arcTo(X, Y, X + w, Y, r); x.closePath(); }
function zlabel(x, str, px, py, u, col, size = 24, w = 500, align = 'left', seed = 0) {
  if (u <= 0) return; x.save(); x.font = ZH(w, size); x.fillStyle = col; x.textAlign = align; x.textBaseline = 'alphabetic'; x.fillText(decode(str, u, seed), px, py); x.restore();
}
const typed = (s, u) => [...s].slice(0, Math.floor(clamp(u) * [...s].length)).join('');
const stepE = (t, t0, k = 2.5) => { const s = (t - t0) / BP, f = Math.floor(s); return f + oE(clamp((s - f) * k)); };
function rays(x, lt, a = 0.35) {
  x.save(); x.translate(W / 2, H / 2); x.rotate(lt * 0.4);
  for (let i = 0; i < 12; i++) { x.rotate(Math.PI / 6); const g = x.createLinearGradient(0, 0, 1100, 0); g.addColorStop(0, `rgba(38,38,230,${a})`); g.addColorStop(1, 'rgba(38,38,230,0)'); x.fillStyle = g; x.beginPath(); x.moveTo(0, 0); x.lineTo(1100, -90); x.lineTo(1100, 90); x.closePath(); x.fill(); }
  x.restore();
}
function floorGrid(x, lt, ceiling = true, speed = 1100) {
  const f = 850, travel = lt * speed;
  const hg = x.createLinearGradient(0, H * 0.32, 0, H * 0.62);
  hg.addColorStop(0, 'rgba(38,38,230,0)'); hg.addColorStop(0.5, 'rgba(90,86,240,0.3)'); hg.addColorStop(1, 'rgba(38,38,230,0)');
  x.fillStyle = hg; x.fillRect(-100, H * 0.32, W + 200, H * 0.3);
  for (const fy of ceiling ? [300, -300] : [300]) {
    x.save(); x.strokeStyle = fy > 0 ? LAV : BLUE; x.lineWidth = 1.2;
    for (let g = -4000; g <= 4000; g += 250) { const p1 = proj([g, fy, 60], f), p2 = proj([g, fy, 7000], f); x.globalAlpha = 0.45; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
    for (let k = 0; k < 30; k++) { const z = k * 250 - (travel % 250) + 60; if (z < 60) continue; const p1 = proj([-4000, fy, z], f), p2 = proj([4000, fy, z], f); x.globalAlpha = clamp(1 - z / 7000) * 0.75; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
    x.restore();
  }
}
function ctextF(x, str, cxp, cyp, rad, a0, font, col, alpha = 1) {
  x.save(); x.font = font; x.fillStyle = col; x.globalAlpha = alpha; x.textBaseline = 'middle';
  const circ = 2 * Math.PI * rad, unit = x.measureText(str).width, reps = Math.max(1, Math.floor(circ / unit));
  const chars = [...str.repeat(reps)], spread = circ / x.measureText(str.repeat(reps)).width; let a = a0;
  for (const ch of chars) { const cw = x.measureText(ch).width, w = cw * spread; a += w / 2 / rad; x.save(); x.translate(cxp + Math.cos(a) * rad, cyp + Math.sin(a) * rad); x.rotate(a + Math.PI / 2); x.fillText(ch, -cw / 2, 0); x.restore(); a += w / 2 / rad; }
  x.restore();
}
function check(x, cx0, cy0, s, u, col, lw = 12) {
  if (u <= 0) return; const P = [[-0.5, 0], [-0.15, 0.35], [0.55, -0.4]];
  const L1 = Math.hypot(0.35, 0.35), L2 = Math.hypot(0.7, 0.75), tot = L1 + L2, d = u * tot;
  x.save(); x.strokeStyle = col; x.lineWidth = lw; x.lineCap = 'round'; x.lineJoin = 'round'; x.beginPath(); x.moveTo(cx0 + P[0][0] * s, cy0 + P[0][1] * s);
  if (d <= L1) { const k = d / L1; x.lineTo(cx0 + lerp(P[0][0], P[1][0], k) * s, cy0 + lerp(P[0][1], P[1][1], k) * s); }
  else { x.lineTo(cx0 + P[1][0] * s, cy0 + P[1][1] * s); const k = (d - L1) / L2; x.lineTo(cx0 + lerp(P[1][0], P[2][0], k) * s, cy0 + lerp(P[1][1], P[2][1], k) * s); }
  x.stroke(); x.restore();
}
function letterbox(x, u, col = '#000') { const h = 138 * oE(u); x.fillStyle = col; x.fillRect(0, 0, W, h); x.fillRect(0, H - h, W, h); }
function perfs(x, y, h, off, col, holeCol) {
  x.fillStyle = col; x.fillRect(0, y, W, h); x.fillStyle = holeCol;
  const o = ((off % 46) + 46) % 46; for (let px = -46 + o; px < W; px += 46) x.fillRect(px, y + h / 2 - 7, 24, 14);
}

// ---------------- CH.01 WHO ----------------
function s1Who(x, t) {
  const lt = t - NB(1), cxm = W * 0.27;
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 30);
  const rp = ioC(pr(t, NB(1), NB(2) - 0.1));
  rosette(x, cxm, H / 2, 10, 3, 6, 330, lt * 0.25, rp, BLUE, 1.3, 0.85);
  spiroRig(x, cxm, H / 2, 10, 3, 6, 330, lt * 0.25, rp, BLUE, 0.85);
  ticks(x, cxm, H / 2, 360, 120, 5, -lt * 0.2, BLUE, 0.5);
  mark(x, cxm, H / 2, 115, t, BLUE, pr(t, NB(1), NB(1) + 0.5), { disc: PAPER });
  const tx = W * 0.46;
  const pos = word(x, '我是谁', tx, H / 2 - 10, ZH(900, 230), 230, { align: 'left', col: BLUE, track: 6, reveal: i => oE(pr(t, B(4 + i), B(4 + i) + 0.3)) });
  const qx = pos[2].x + pos[2].w + 20, qs = oB(pr(t, B(7), B(7) + 0.35));
  if (qs > 0) { x.save(); x.translate(qx + 70, H / 2 - 10); x.rotate((1 - qs) * 1.2); x.scale(qs, qs); x.font = ZH(900, 230); x.fillStyle = BLUE; x.fillText('？', -100, 82); x.restore(); }
  const gu = oE(pr(t, NB(1) + 0.2, NB(1) + 0.6)), ww = 860;
  x.save(); x.strokeStyle = BLUE; x.globalAlpha = 0.5; x.lineWidth = 1; x.setLineDash([4, 6]);
  for (const gy of [H / 2 - 110, H / 2 + 92]) { x.beginPath(); x.moveTo(tx - 30, gy); x.lineTo(tx - 30 + ww * gu, gy); x.stroke(); }
  x.restore();
  label(x, 'WHO  IS  KIRO ?', tx, H / 2 + 160, pr(t, B(5), B(5) + 0.4), BLUE, 24);
  label(x, 'ID: KIRO  /  ROLE: ????????', cxm + 130, H / 2 - 190, pr(t, NB(1) + 0.3, NB(1) + 0.8), BLUE, 13);
  cube3(x, W * 0.88, H * 0.2, 44, lt * 1.3, 0.5 + lt * 0.7, BLUE, 0.85);
  return { fg: BLUE, tgt: { x: tx + 380, y: H / 2 - 10, r: 420 } };
}
const TERM1 = [['> 输入  INPUT ', '一个想法  /  an idea'], ['> 处理  PROCESS', 'ChatGPT · Claude · Codex · Skill'], ['> 输出  OUTPUT', '一个能交付的成品'], ['[ OK ]  DONE', '想法 → 成品，全程 AI 协作']];
function s1Prompt(x, t) {
  const lt = t - NB(2);
  bg(x, INK); x.save(); x.translate(W / 2, H / 2); x.rotate(Math.sin(lt * 1.4) * 0.03); x.translate(-W / 2, -H / 2); floorGrid(x, lt); x.restore();
  const sc = 220, ry = lt * 0.9, rx = lt * 0.5;
  const P = ICO.v.map(v => { const p = rotX(rotY(v, ry), rx); return proj([p[0] * sc / 1.9, p[1] * sc / 1.9, p[2] * sc / 1.9 + 900], 900, W * 0.84, H * 0.3); });
  drawPoly(x, P, ICO, LAV, 1.2, 0.7);
  const X = W / 2 - 560, Y = H / 2 - 230, w = 1120, h = 450, open = oE(pr(lt, 0, 0.3));
  x.save(); x.translate(W / 2, H / 2); x.scale(1, open); x.translate(-W / 2, -H / 2);
  x.fillStyle = 'rgba(7,7,12,0.88)'; rr(x, X, Y, w, h, 14); x.fill(); x.strokeStyle = LAV; x.lineWidth = 1.5; x.stroke();
  x.fillStyle = 'rgba(182,178,246,0.12)'; x.fillRect(X, Y, w, 44);
  for (let i = 0; i < 3; i++) { x.fillStyle = i ? LAV : BLUE; x.beginPath(); x.arc(X + 26 + i * 22, Y + 22, 6, 0, 7); x.fill(); }
  label(x, 'kiro@ai  ~/workflow', X + w / 2, Y + 28, 1, LAV, 14, 'center');
  TERM1.forEach(([a, b], i) => {
    const ts = B(8 + i), u = pr(t, ts, ts + 0.32); if (u <= 0) return;
    const y = Y + 110 + i * 82, ok = i === 3;
    if (ok) { x.fillStyle = BLUE; x.fillRect(X + 30, y - 40, w - 60, 58); }
    x.font = ZH(500, 22); x.fillStyle = ok ? WHITE : LAV; x.fillText(a, X + 50, y);
    x.font = ZH(ok ? 900 : 500, 32); x.fillStyle = WHITE; const s = typed(b, u); x.fillText(s, X + 300, y + 2);
    if (u < 1 || (i === 3 && Math.floor(lt * 4) % 2)) { const cw = x.measureText(s).width; x.fillRect(X + 304 + cw, y - 26, 14, 32); }
  });
  const p = pr(t, NB(2), NB(3) - 0.2);
  x.fillStyle = LAV; x.globalAlpha = 0.25; x.fillRect(X + 30, Y + h - 36, w - 60, 4); x.globalAlpha = 1; x.fillStyle = WHITE; x.fillRect(X + 30, Y + h - 36, (w - 60) * p, 4);
  label(x, `PIPELINE ${String(Math.floor(p * 100)).padStart(3, '0')}%`, X + w - 30, Y + h - 46, 1, LAV, 12, 'right');
  x.restore();
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2, r: 600 }, dark: true };
}
function s1Rise(x, t) {
  if (t >= B(14)) return sBuild(x, t);
  const v = t < B(13) ? 0 : 1, lt = t - B(12 + v), bgc = v ? BLUE : INK;
  bg(x, bgc);
  grid(x, 80, v ? WHITE : BLUE, 0.15, lt * 200);
  const en = v ? 'EXECUTE' : 'IDEA';
  word(x, en, W / 2, H / 2, U(900, 330), 330, { col: v ? LAV : BLUE, stroke: true, lw: 2, scale: 1 + 0.08 * lt });
  word(x, v ? '执行' : '想法', W / 2, H / 2, ZH(900, 280), 280, { col: WHITE, scale: lerp(1.15, 1, oE(lt / 0.4)) });
  ticks(x, W / 2, H / 2, 420, 144, 8, lt * (v ? 1.5 : -1.5), WHITE, 0.6);
  label(x, v ? '02 / 执行 → EXECUTE' : '01 / 想法 → IDEA', 80, 120, pr(lt, 0, 0.3), WHITE, 18);
  const p = pr(t, B(12), B(16));
  x.fillStyle = WHITE; x.globalAlpha = 0.25; x.fillRect(80, H - 120, W - 160, 3); x.globalAlpha = 1; x.fillRect(80, H - 120, (W - 160) * p, 3);
  x.font = MONO(16); x.fillText(`LOADING KIRO  ${String(Math.floor(p * 100)).padStart(3, '0')}%`, 80, H - 140);
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2, r: 380 }, dark: true };
}
function s1Me(x, t) {
  if (t < B(18)) {
    const r = sImpact(x, t);
    word(x, '我是', W / 2, H / 2 - 300, ZH(900, 90), 90, { col: WHITE, track: 20, reveal: i => oE(pr(t, B(16) + i * 0.06, B(16) + 0.3 + i * 0.06)) });
    return r;
  }
  const lt = t - B(18);
  bg(x, INK); rays(x, lt, 0.3);
  for (const k of [18, 19]) { const u = pr(t, B(k), B(k) + 0.6); if (u > 0 && u < 1) { x.strokeStyle = LAV; x.globalAlpha = 1 - u; x.lineWidth = 2 + 8 * (1 - u); x.beginPath(); x.arc(W / 2, H * 0.36, 80 + oE(u) * 1200, 0, 7); x.stroke(); x.globalAlpha = 1; } }
  extrude(x, 'KIRO', W / 2, H * 0.36, U(900, 250), 250, 16, Math.PI * 0.3 + Math.sin(lt * 2) * 0.5, WHITE, DEEP, 10, 1 + 0.08 * dec(t, B(18), 10));
  const str = '会用 AI 把事做完的人', font = ZH(900, 108), { ws, total } = layout(x, str, font, 4);
  let px = W / 2 - total / 2; const hs = [];
  [...str].forEach((ch, i) => { hs.push(px); px += ws[i] + 4; });
  const hu = oE(pr(t, B(19), B(19) + 0.3));
  if (hu > 0) { x.fillStyle = BLUE; x.fillRect(hs[5] - 12, H * 0.66 - 70, (hs[8] + ws[8] - hs[5] + 24) * hu, 140); }
  word(x, str, W / 2, H * 0.66, font, 108, { col: WHITE, track: 4, reveal: i => oE(pr(t, B(18) + 0.05 + i * 0.035, B(18) + 0.3 + i * 0.035)) });
  label(x, 'THE  ONE  WHO  SHIPS  WITH  AI', W / 2, H * 0.66 + 115, pr(t, B(19), B(19) + 0.4), LAV, 22, 'center');
  return { fg: WHITE, tgt: { x: W / 2, y: H * 0.66, r: total / 2 + 40 }, dark: true };
}
const DOMAINS = [['写作', 'WRITING'], ['设计', 'DESIGN'], ['编程', 'CODE'], ['视频', 'VIDEO'], ['自动化', 'AUTOMATION'], ['数据', 'DATA'], ['运营', 'GROWTH'], ['研究', 'RESEARCH']];
function s1Pan(x, t) {
  const lt = t - NB(5);
  bg(x, INK);
  const rg = x.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 800); rg.addColorStop(0, 'rgba(38,38,230,0.5)'); rg.addColorStop(1, 'rgba(7,7,12,0)'); x.fillStyle = rg; x.fillRect(0, 0, W, H);
  const rot = lt * 0.5 + stepE(t, NB(5)) * Math.PI / 4, tilt = 0.32, f = 1000, R = 640;
  const items = DOMAINS.map((d, i) => { const a = rot + i / 8 * Math.PI * 2; const p = rotX([Math.cos(a) * R, 0, Math.sin(a) * R], tilt); return { d, i, p: [p[0], p[1] + 30, p[2] + 1400] }; });
  x.save(); x.strokeStyle = LAV; x.lineWidth = 1.2; x.globalAlpha = 0.5; x.beginPath();
  for (let i = 0; i <= 120; i++) { const a = i / 120 * 6.283, p = rotX([Math.cos(a) * R, 0, Math.sin(a) * R], tilt), q = proj([p[0], p[1] + 30, p[2] + 1400], f); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
  x.stroke(); x.restore();
  const drawItem = it => {
    const q = proj(it.p, f), s = f / it.p[2], front = it.p[2] < 900;
    x.save(); x.globalAlpha = clamp(1.6 - it.p[2] / 1400); x.translate(q[0], q[1]); x.scale(s, s);
    x.font = ZH(900, 58); const w = x.measureText(it.d[0]).width;
    if (front) { x.fillStyle = BLUE; x.fillRect(-w / 2 - 20, -52, w + 40, 76); }
    x.fillStyle = WHITE; x.fillText(it.d[0], -w / 2, 6); x.font = MONO(16); x.fillStyle = front ? WHITE : LAV; x.textAlign = 'center'; x.fillText(it.d[1], 0, 50); x.restore();
  };
  items.filter(i => i.p[2] >= 1400).sort((a, b) => b.p[2] - a.p[2]).forEach(drawItem);
  const pulse = beatPulse(t, 7);
  for (let e = 3; e >= 1; e--) word(x, '泛AI实战', W / 2, H / 2 - 20, ZH(900, 200), 200, { col: LAV, stroke: true, lw: 1.2, scale: 1 + e * 0.07 * pulse + 0.01 });
  word(x, '泛AI实战', W / 2, H / 2 - 20, ZH(900, 200), 200, { col: WHITE, scale: 1 + 0.05 * pulse, reveal: i => oE(pr(t, NB(5) + i * 0.05, NB(5) + 0.3 + i * 0.05)) });
  label(x, 'GENERAL  AI  ·  IN  PRACTICE', W / 2, H / 2 + 110, pr(lt, 0.2, 0.6), LAV, 22, 'center');
  items.filter(i => i.p[2] < 1400).sort((a, b) => b.p[2] - a.p[2]).forEach(drawItem);
  label(x, `DOMAINS 08  ::  ACTIVE ${DOMAINS[((Math.floor(stepE(t, NB(5))) % 8) + 8) % 8][1]}`, 110, H - 130, 1, LAV, 14);
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2 - 20, r: 420 }, dark: true };
}
function s1Ship(x, t) {
  const lt = t - NB(6), fl = t >= B(27) && t < B(27) + 0.12;
  x.save(); x.beginPath(); x.rect(0, 0, W / 2, H); x.clip(); bg(x, fl ? BLUE : PAPER); grid(x, 60, LAV, 0.3, lt * 40);
  rosette(x, W / 2, H / 2, 12, 5, 8, 460, lt * 0.5, 1, BLUE, 1.2, 0.35);
  word(x, '不讲概念', W * 0.25, H / 2, ZH(900, 140), 140, { col: fl ? WHITE : BLUE, reveal: i => oE(pr(t, B(24) + i * 0.05, B(24) + 0.3 + i * 0.05)) });
  const su = oE(pr(t, B(25), B(25) + 0.25));
  if (su > 0) { x.fillStyle = fl ? WHITE : BLUE; x.save(); x.translate(W * 0.25, H / 2); x.rotate(-0.05); x.fillRect(-310, -8, 620 * su, 16); x.restore(); }
  label(x, 'LESS  TALK', W * 0.25, H / 2 + 140, pr(t, B(25), B(25) + 0.4), fl ? WHITE : BLUE, 26, 'center');
  x.restore();
  x.save(); x.beginPath(); x.rect(W / 2, 0, W / 2, H); x.clip(); bg(x, fl ? WHITE : INK); grid(x, 60, BLUE, 0.25, -lt * 40);
  rosette(x, W / 2, H / 2, 12, 5, 8, 460, -lt * 0.5, 1, LAV, 1.2, 0.35);
  if (t < B(26)) { x.save(); x.strokeStyle = LAV; x.setLineDash([8, 8]); x.globalAlpha = 0.6; x.strokeRect(W * 0.75 - 330, H / 2 - 90, 660, 180); x.restore(); label(x, 'AWAITING OUTPUT …', W * 0.75, H / 2 + 8, 1, LAV, 20, 'center'); }
  word(x, '只交付结果', W * 0.75, H / 2, ZH(900, 130), 130, { col: fl ? INK : WHITE, reveal: i => oE(pr(t, B(26) + i * 0.05, B(26) + 0.3 + i * 0.05)) });
  check(x, W * 0.75 + 380, H / 2 - 150, 90, pr(t, B(27), B(27) + 0.25), BLUE, 14);
  label(x, 'MORE  SHIP', W * 0.75, H / 2 + 140, pr(t, B(26) + 0.2, B(26) + 0.5), fl ? INK : WHITE, 26, 'center');
  x.restore();
  x.fillStyle = LAV; x.fillRect(W / 2 - 1, 0, 2, H);
  return { fg: LAV, tgt: t < B(26) ? { x: W * 0.25, y: H / 2, r: 340 } : { x: W * 0.75, y: H / 2, r: 340 }, dark: true };
}
function s1Cloud(x, t) {
  bg(x, INK);
  const lt = t - NB(7), m = ioC(pr(t, B(30), B(32) - 0.1)), pulse = beatPulse(t, 6), sc = 360 * (1 + 0.1 * pulse);
  const scanY = Math.sin(lt * 2.6) * 0.9, tilt = 0.35 + m * 0.75, scr = [];
  for (let i = 0; i < NP; i++) {
    let p = [lerp(SPH[i][0], TOR[i][0], m), lerp(SPH[i][1], TOR[i][1], m), lerp(SPH[i][2], TOR[i][2], m)];
    const inBand = Math.abs(p[1] - scanY) < 0.06; p = rotX(rotY(p, lt * 0.7), tilt);
    const q = proj([p[0] * sc, p[1] * sc, p[2] * sc + 1100], 1100), dpt = clamp((1 - p[2]) / 2);
    x.fillStyle = inBand || dpt > 0.5 ? WHITE : LAV; x.globalAlpha = inBand ? 1 : 0.3 + 0.6 * dpt; const s = inBand ? 5 : 1.2 + 2.4 * dpt; x.fillRect(q[0] - s / 2, q[1] - s / 2, s, s);
    if (i % 9 === 0 && dpt > 0.55) scr.push(q);
  }
  x.globalAlpha = 1; plexus(x, scr, 95, LAV, 0.5);
  x.save(); x.globalCompositeOperation = 'difference';
  word(x, 'AI × 执行力', W / 2, H / 2 - 10, ZH(900, 170), 170, { col: WHITE, scale: 1 + 0.05 * pulse });
  x.restore();
  zlabel(x, 'KIRO  =  想法  ×  AI  ×  执行', W / 2, H / 2 + 300, pr(lt, 0.3, 0.9), LAV, 26, 700, 'center');
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2, r: 300 }, dark: true };
}

// ---------------- CH.02 TOOLS ----------------
const TOOLS = [
  { n: 'ChatGPT', en: 'THINK', zh: '灵感 · 拆解 · 头脑风暴', chips: ['找灵感', '拆问题', '出方案'], bg: BLUE, fg: WHITE, vis: 'chat' },
  { n: 'Claude', en: 'REASON', zh: '长文 · 推理 · 写代码', chips: ['写长文', '深推理', '改代码'], bg: INK, fg: WHITE, vis: 'doc' },
  { n: 'Codex', en: 'BUILD', zh: '代码 · 自动化 · 交付', chips: ['写代码', '跑测试', '自动化'], bg: INK, fg: WHITE, vis: 'term' },
  { n: 'Skill', en: 'REUSE', zh: '把经验封装成能力', chips: ['沉淀经验', '一键复用', '越用越强'], bg: PAPER, fg: BLUE, vis: 'blocks' }];
function s2Intro(x, t) {
  const lt = t - NB(8), ox = W * 0.7, oy = H * 0.52;
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 20);
  x.save(); x.translate(ox, oy); x.scale(1 + lt * 0.015, 1 + lt * 0.015); x.translate(-ox, -oy);
  const rings = [170, 240, 310, 380];
  rings.forEach((r, i) => dashedRing(x, ox, oy, r * oE(pr(lt, i * 0.1, i * 0.1 + 0.6)), lt * 0.2 * (i % 2 ? 1 : -1), BLUE, 0.45, 1.2, 30 + i * 6, 0.5));
  ticks(x, ox, oy, 420, 120, 5, lt * 0.1, BLUE, 0.4);
  mark(x, ox, oy, 95, t, BLUE, pr(t, NB(8), NB(8) + 0.6), { disc: PAPER });
  TOOLS.forEach((tl, i) => {
    const a = i * Math.PI / 2 - 0.6 + lt * 0.25 * (i % 2 ? 1 : -1), r = rings[i], nx = ox + Math.cos(a) * r, ny = oy + Math.sin(a) * r;
    const u = oB(pr(t, B(33 + i * 0.5), B(33 + i * 0.5) + 0.35)); if (u <= 0) return;
    const lu = oE(pr(t, B(36 + i), B(36 + i) + 0.3));
    if (lu > 0) { x.save(); x.strokeStyle = BLUE; x.lineWidth = 1.5; x.beginPath(); x.moveTo(ox + Math.cos(a) * 100, oy + Math.sin(a) * 100); x.lineTo(ox + Math.cos(a) * lerp(100, r - 34, lu), oy + Math.sin(a) * lerp(100, r - 34, lu)); x.stroke(); x.restore(); }
    x.save(); x.translate(nx, ny); x.scale(u, u); x.fillStyle = lu > 0.5 ? BLUE : PAPER; x.strokeStyle = BLUE; x.lineWidth = 2; x.beginPath(); x.arc(0, 0, 34, 0, 7); x.fill(); x.stroke();
    x.font = MONO(16); x.fillStyle = lu > 0.5 ? WHITE : BLUE; x.textAlign = 'center'; x.fillText(`0${i + 1}`, 0, 6); x.restore();
    label(x, tl.n, nx + 48, ny + 6, pr(t, B(36 + i), B(36 + i) + 0.4), BLUE, 20, 'left', i * 5);
  });
  x.restore();
  word(x, '我平时用什么？', 110, H * 0.4, ZH(900, 120), 120, { align: 'left', col: BLUE, reveal: i => oE(pr(t, NB(8) + 0.1 + i * 0.07, NB(8) + 0.4 + i * 0.07)) });
  word(x, 'MY AI TOOLKIT', 110, H * 0.4 + 120, U(900, 64), 64, { align: 'left', col: BLUE, track: 4, reveal: i => oE(pr(t, B(33) + i * 0.03, B(33) + 0.3 + i * 0.03)) });
  zlabel(x, '不是工具清单，是一套组合拳', 112, H * 0.4 + 200, pr(t, B(34), B(34) + 0.6), BLUE, 30, 500);
  label(x, 'CH.02  /  TOOLS  ::  4 NODES  ::  1 WORKFLOW', 112, H * 0.4 + 250, pr(t, B(35), B(35) + 0.5), BLUE, 14);
  return { fg: BLUE, tgt: { x: ox, y: oy, r: 200 } };
}
function visChat(x, cx0, cy0, lt, col) {
  const X = cx0 - 320, Y = cy0 - 260, w = 640, h = 520;
  x.save(); x.strokeStyle = col; x.globalAlpha = 0.6; x.lineWidth = 1.5; rr(x, X, Y, w, h, 18); x.stroke(); x.globalAlpha = 1;
  label(x, 'chat.session  ::  live', X + 22, Y + 32, 1, col, 13); x.beginPath(); x.rect(X, Y + 50, w, h - 50); x.clip();
  const n = clamp(Math.floor(lt / (BP / 2)) + 1, 1, 8), scroll = Math.max(0, n - 5) * 84 - (n > 5 ? (1 - oE(clamp((lt % (BP / 2)) / 0.2))) * 84 : 0);
  for (let i = 0; i < n; i++) {
    const me = i % 2 === 0, bw = me ? 360 : 440, bx = me ? X + w - bw - 24 : X + 24, by = Y + 74 + i * 84 - scroll, ap = oE(clamp((lt - i * BP / 2) / 0.18));
    x.save(); x.globalAlpha = ap; x.translate(0, (1 - ap) * 30);
    rr(x, bx, by, bw, 64, 16); if (me) { x.strokeStyle = col; x.lineWidth = 1.5; x.stroke(); } else { x.fillStyle = col; x.fill(); }
    if (i === 0) { x.font = ZH(500, 24); x.fillStyle = col; x.fillText('帮我把这个想法拆成计划', bx + 22, by + 41); }
    else if (!me && i === n - 1 && lt - i * BP / 2 < 0.2) { for (let k = 0; k < 3; k++) { x.fillStyle = TOOLS[0].bg; x.globalAlpha = 0.4 + 0.6 * (Math.floor(lt * 10 + k) % 3 === 0); x.beginPath(); x.arc(bx + 34 + k * 22, by + 32, 6, 0, 7); x.fill(); } }
    else { x.fillStyle = me ? col : TOOLS[0].bg; x.globalAlpha = 0.8 * ap; const l1 = 0.5 + hash(i) * 0.4; x.fillRect(bx + 22, by + 18, (bw - 44) * l1, 9); x.fillRect(bx + 22, by + 38, (bw - 44) * (l1 - 0.2), 9); }
    x.restore();
  }
  x.restore();
}
function visDoc(x, cx0, cy0, lt) {
  const X = cx0 - 240, Y = cy0 - 290, w = 480, h = 580;
  x.save(); x.fillStyle = PAPER; rr(x, X, Y, w, h, 10); x.fill(); x.fillStyle = BLUE; x.fillRect(X, Y, w, 54);
  label(x, 'KIRO_PLAN.md', X + 22, Y + 34, 1, WHITE, 16);
  const u = pr(lt, 0, 4 * BP - 0.1), total = 18, done = u * total;
  for (let i = 0; i < total; i++) {
    const head = i % 6 === 0, lw = head ? 0.45 : 0.55 + hash(i * 3) * 0.4, y = Y + 86 + i * 27;
    const f = clamp(done - i); if (f <= 0) break;
    x.fillStyle = head ? BLUE : INK; x.globalAlpha = head ? 1 : 0.7; x.fillRect(X + 30 + (head ? 0 : 0), y, (w - 60) * lw * f, head ? 14 : 8);
    if (f < 1) { x.globalAlpha = 1; x.fillStyle = BLUE; x.fillRect(X + 34 + (w - 60) * lw * f, y - 6, 4, 22); }
  }
  x.restore();
  label(x, `CONTEXT  ${(Math.floor(u * 186000)).toLocaleString('en-US').padStart(7, ' ')} tok`, X + w + 30, Y + 80, 1, LAV, 14);
  label(x, `REASONING  depth ${(1 + Math.floor(u * 7))}`, X + w + 30, Y + 110, 1, LAV, 14);
  rosette(x, X + w + 120, Y + 300, 8, 3, 5, 90, lt, ioC(u), LAV, 1, 0.8);
  spiroRig(x, X + w + 120, Y + 300, 8, 3, 5, 90, lt, ioC(u), WHITE, 0.8);
}
const CODE = ['$ codex run --task "ship kiro workflow"', '> reading repo ...... 214 files', '> planning ......... 6 steps', '> write  src/agent.ts', '> write  src/flow.ts', '> write  src/skill.ts', '> running tests', '[ OK ]  128 passed   0 failed', '> deploying ...', '[ OK ]  shipped to production'];
function visTerm(x, cx0, cy0, lt) {
  const X = cx0 - 360, Y = cy0 - 250, w = 720, h = 500;
  x.save(); x.fillStyle = 'rgba(21,21,126,0.35)'; rr(x, X, Y, w, h, 14); x.fill(); x.strokeStyle = LAV; x.lineWidth = 1.5; x.stroke();
  for (let i = 0; i < 3; i++) { x.fillStyle = i ? LAV : BLUE; x.beginPath(); x.arc(X + 24 + i * 20, Y + 22, 5, 0, 7); x.fill(); }
  label(x, 'codex  —  agent session', X + w / 2, Y + 27, 1, LAV, 13, 'center');
  const n = clamp(Math.floor(lt / (BP / 3)) + 1, 1, CODE.length);
  for (let i = 0; i < n; i++) {
    const y = Y + 82 + i * 40, ok = CODE[i].startsWith('[ OK ]');
    if (ok) { x.fillStyle = BLUE; x.fillRect(X + 20, y - 26, w - 40, 36); }
    x.font = MONO(18); x.fillStyle = ok || i === 0 ? WHITE : LAV; x.fillText(i === n - 1 && !ok ? typed(CODE[i], clamp((lt - i * BP / 3) / 0.12)) : CODE[i], X + 30, y);
  }
  const sp = '|/-\\'[Math.floor(lt * 12) % 4];
  label(x, n < CODE.length ? `${sp}  working` : '■  idle', X + w - 30, Y + h - 24, 1, WHITE, 14, 'right');
  x.restore();
}
function iso(x, cx0, cy0, s, top, left, right) {
  const k = 0.866;
  x.fillStyle = top; x.beginPath(); x.moveTo(cx0, cy0 - s); x.lineTo(cx0 + s * k, cy0 - s / 2); x.lineTo(cx0, cy0); x.lineTo(cx0 - s * k, cy0 - s / 2); x.closePath(); x.fill();
  x.fillStyle = left; x.beginPath(); x.moveTo(cx0 - s * k, cy0 - s / 2); x.lineTo(cx0, cy0); x.lineTo(cx0, cy0 + s); x.lineTo(cx0 - s * k, cy0 + s / 2); x.closePath(); x.fill();
  x.fillStyle = right; x.beginPath(); x.moveTo(cx0 + s * k, cy0 - s / 2); x.lineTo(cx0, cy0); x.lineTo(cx0, cy0 + s); x.lineTo(cx0 + s * k, cy0 + s / 2); x.closePath(); x.fill();
}
function visBlocks(x, cx0, cy0, lt) {
  const s = 62, k = 0.866, cubes = [];
  for (let lv = 0; lv < 3; lv++) for (let i = 0; i < 3 - lv; i++) for (let j = 0; j < 3 - lv; j++) cubes.push([i + lv * 0.5, j + lv * 0.5, lv]);
  cubes.sort((a, b) => (a[2] - b[2]) || ((a[0] + a[1]) - (b[0] + b[1])));
  cubes.forEach((c, n) => {
    const u = oB(clamp((lt - n * BP / 4.5) / 0.22)); if (u <= 0) return;
    const px = cx0 + (c[0] - c[1]) * s * k, py = cy0 + 60 + (c[0] + c[1]) * s / 2 - c[2] * s - (1 - u) * 300;
    x.save(); x.globalAlpha = clamp(u * 2); iso(x, px, py, s, n === cubes.length - 1 ? WHITE : LAV, BLUE, DEEP); x.restore();
  });
  label(x, 'SKILL.md', cx0, cy0 - 230, pr(lt, 1.0, 1.3), BLUE, 22, 'center');
  dashedRing(x, cx0, cy0 + 20, 330, lt * 0.6, BLUE, 0.5, 1.5, 28, 0.5);
  label(x, `REUSE  ×${Math.floor(lt * 37)}`, cx0 + 260, cy0 + 260, 1, BLUE, 16);
}
function s2Tool(x, t) {
  const i = clamp(Math.floor((t - NB(10)) / (4 * BP)), 0, 3), tl = TOOLS[i], t0 = NB(10 + i), lt = t - t0;
  bg(x, tl.bg);
  if (tl.vis === 'term') grid(x, 60, BLUE, 0.3, lt * 60); else if (tl.vis === 'blocks') { wedge(x); grid(x, 60, LAV, 0.3, -lt * 40); } else grid(x, 80, WHITE, 0.08, lt * 40);
  word(x, tl.en, W * 0.74, H * 0.5, U(900, 300), 300, { col: tl.fg, stroke: true, lw: 1.2, scale: 1 + lt * 0.03 });
  x.save(); x.globalAlpha = 1;
  const vx = W * 0.74, vy = H * 0.5;
  if (tl.vis === 'chat') visChat(x, vx, vy, lt, WHITE); else if (tl.vis === 'doc') visDoc(x, vx, vy, lt); else if (tl.vis === 'term') visTerm(x, vx, vy, lt); else visBlocks(x, vx, vy, lt);
  x.restore();
  const pop = 1 + 0.18 * dec(t, t0, 10);
  label(x, `0${i + 1} / 04   ·   ROLE: ${tl.en}`, 110, H * 0.25, pr(lt, 0, 0.3), tl.fg, 18);
  word(x, tl.n, 110, H * 0.37, U(900, 132), 132, { align: 'left', col: tl.fg, scale: 1, reveal: k => oE(pr(lt, k * 0.03, 0.22 + k * 0.03)) });
  if (pop > 1.01) { x.save(); x.globalAlpha = (pop - 1) * 3; word(x, tl.n, 110, H * 0.37, U(900, 132), 132, { align: 'left', col: tl.fg, stroke: true, lw: 2, scale: pop }); x.restore(); }
  zlabel(x, tl.zh, 112, H * 0.52, pr(lt, 0.1, 0.5), tl.fg, 44, 700, 'left', i);
  tl.chips.forEach((c, k) => {
    const u = oB(pr(t, B(4 * (10 + i) + 1 + k), B(4 * (10 + i) + 1 + k) + 0.3)); if (u <= 0) return;
    const cxp = 112 + k * 230, cyp = H * 0.62;
    x.save(); x.translate(cxp + 100, cyp + 34); x.scale(u, u); x.translate(-cxp - 100, -cyp - 34);
    const last = k === Math.min(2, Math.floor((t - B(4 * (10 + i) + 1)) / BP));
    rr(x, cxp, cyp, 200, 68, 34); if (last) { x.fillStyle = tl.fg; x.fill(); } else { x.strokeStyle = tl.fg; x.lineWidth = 2; x.stroke(); }
    x.font = ZH(700, 30); x.fillStyle = last ? tl.bg : tl.fg; x.textAlign = 'center'; x.fillText(c, cxp + 100, cyp + 45); x.restore();
  });
  for (let k = 0; k < 4; k++) { x.fillStyle = tl.fg; x.globalAlpha = k === i ? 1 : 0.25; x.fillRect(112 + k * 34, H * 0.78, 24, 6); } x.globalAlpha = 1;
  return { fg: tl.fg, tgt: { x: vx, y: vy, r: 330 }, dark: tl.bg !== PAPER };
}
const FLOW = [['想法', 'IDEA'], ['ChatGPT', 'THINK'], ['Claude', 'REASON'], ['Codex', 'BUILD'], ['Skill', 'REUSE'], ['成品', 'SHIP']];
function s2Flow(x, t) {
  const lt = t - NB(14);
  bg(x, INK); x.save(); x.translate(0, 120); floorGrid(x, lt, false, 900); x.restore();
  const k = Math.floor((t - NB(14)) / (BP / 2)), y = H * 0.56, x0 = W * 0.11, dx = W * 0.78 / 5, cw = 236, ch = 128;
  for (let i = 0; i < 5; i++) {
    const a = x0 + i * dx + cw / 2, b = x0 + (i + 1) * dx - cw / 2, u = oE(pr(lt, i * 0.06, i * 0.06 + 0.3));
    x.strokeStyle = i < k ? WHITE : LAV; x.globalAlpha = i < k ? 0.9 : 0.4; x.lineWidth = 2; x.beginPath(); x.moveTo(a, y); x.lineTo(a + (b - a) * u, y); x.stroke(); x.globalAlpha = 1;
    for (let p = 0; p < 3; p++) { const ph = (lt * 1.4 + p / 3 + i * 0.13) % 1, px = lerp(a, b, ph); x.fillStyle = WHITE; x.fillRect(px - 5, y - 5, 10, 10); x.globalAlpha = 0.4; x.fillRect(px - 40, y - 1, 35, 2); x.globalAlpha = 1; }
  }
  FLOW.forEach(([n, e], i) => {
    const cx0 = x0 + i * dx, lit = i <= k, u = oB(pr(lt, i * 0.06, i * 0.06 + 0.35)); if (u <= 0) return;
    x.save(); x.translate(cx0, y); x.scale(u, u);
    rr(x, -cw / 2, -ch / 2, cw, ch, 14); x.fillStyle = lit ? BLUE : 'rgba(7,7,12,0.9)'; x.fill(); x.strokeStyle = lit ? WHITE : LAV; x.lineWidth = 2; x.stroke();
    x.font = /[一-龥]/.test(n) ? ZH(900, 44) : U(900, 34); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText(n, 0, 10);
    x.font = MONO(14); x.fillStyle = lit ? WHITE : LAV; x.fillText(`${String(i).padStart(2, '0')} · ${e}`, 0, 44); x.restore();
    if (lit && i === Math.min(k, 5)) brackets(x, cx0 - cw / 2 - 14, y - ch / 2 - 14, cw + 28, ch + 28, 16, WHITE, 0.9, 2);
  });
  word(x, '我的 AI 工作流', W / 2, H * 0.24, ZH(900, 100), 100, { col: WHITE, reveal: i => oE(pr(lt, i * 0.04, 0.3 + i * 0.04)) });
  label(x, 'WORKFLOW  ::  IDEA  →  SHIP', W / 2, H * 0.24 + 90, pr(lt, 0.2, 0.6), LAV, 22, 'center');
  return { fg: WHITE, tgt: { x: x0 + Math.min(k, 5) * dx, y, r: 150 }, dark: true };
}
const COMBO_F = [U(900, 104), '400 118px "Anton"', '800 104px "Syne"', U(200, 104), '400 112px "Archivo Black"'];
function s2Combo(x, t) {
  const lt = t - NB(15), inv = t >= B(63) && Math.floor((t - B(63)) / (BP / 4)) % 2 === 1;
  const bgc = inv ? WHITE : INK, col = inv ? INK : WHITE; bg(x, bgc);
  x.save(); x.translate(W / 2, H / 2); x.transform(1, -0.1, 0.16, 1, 0, 0); x.scale(1.15, 1.15); x.translate(-W / 2, -H / 2);
  for (let j = -1; j < 11; j++) {
    const yy = H / 2 + (j - 4.5) * 122, dir = j % 2 ? 1 : -1, txt = 'ChatGPT  ×  Claude  ×  Codex  ×  Skill  ×  ';
    x.font = COMBO_F[((j % 5) + 5) % 5]; const unit = x.measureText(txt).width;
    let px = (((dir * lt * (800 + hash(j + 3) * 1200) + hash(j) * unit) % unit) + unit) % unit - unit * 2;
    x.fillStyle = col; x.globalAlpha = 0.5; for (; px < W + unit; px += unit) x.fillText(txt, px, yy + 40); x.globalAlpha = 1;
  }
  x.restore();
  const ph = oE(pr(lt, 0, 0.25));
  x.fillStyle = INK; x.fillRect(0, H / 2 - 160 * ph, W, 320 * ph); x.fillStyle = BLUE; x.fillRect(0, H / 2 - 160 * ph, W, 4); x.fillRect(0, H / 2 + 160 * ph - 4, W, 4);
  if (t < B(62)) word(x, '工具不重要', W / 2, H / 2 - 10, ZH(900, 150), 150, { col: WHITE, reveal: i => oE(pr(t, B(60) + 0.05 + i * 0.05, B(60) + 0.3 + i * 0.05)) });
  else {
    const str = '组合，才是生产力', font = ZH(900, 150), { ws, total } = layout(x, str, font, 0);
    x.fillStyle = BLUE; x.fillRect(W / 2 - total / 2 - 14, H / 2 - 95, (ws[0] + ws[1] + 28) * oE(pr(t, B(62), B(62) + 0.2)), 170);
    word(x, str, W / 2, H / 2 - 10, font, 150, { col: WHITE, reveal: i => oE(pr(t, B(62) + i * 0.04, B(62) + 0.25 + i * 0.04)) });
  }
  label(x, 'COMBO  >  TOOLS', W / 2, H / 2 + 125, 1, LAV, 22, 'center');
  return { fg: inv ? INK : WHITE, tgt: { x: W / 2, y: H / 2, r: 600 }, dark: !inv };
}

// ---------------- CH.03 CREATE ----------------
function s3Ask(x, t) {
  const lt = t - NB(16);
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.25, lt * 30);
  perfs(x, 0, 64, lt * 160, BLUE, PAPER); perfs(x, H - 64, 64, -lt * 160, BLUE, PAPER);
  const cxm = W * 0.78, rp = ioC(pr(t, NB(16), NB(17) - 0.1));
  rosette(x, cxm, H / 2, 9, 2, 6, 300, lt * 0.3, rp, BLUE, 1.3, 0.8); spiroRig(x, cxm, H / 2, 9, 2, 6, 300, lt * 0.3, rp, BLUE, 0.8);
  zlabel(x, '除了用工具，', 110, H * 0.36, pr(t, B(64), B(64) + 0.4), BLUE, 60, 700);
  const pos = word(x, '还能做出啥', 110, H * 0.53, ZH(900, 190), 190, { align: 'left', col: BLUE, reveal: i => oE(pr(t, B(65) + i * 0.09, B(65) + 0.3 + i * 0.09)) });
  const qs = oB(pr(t, B(66) + 0.2, B(66) + 0.55));
  if (qs > 0) { const qx = pos[4].x + pos[4].w + 90; x.save(); x.translate(qx, H * 0.53); x.rotate((1 - qs) * 2 + Math.sin(lt * 3) * 0.08); x.scale(qs, qs); x.font = ZH(900, 190); x.fillStyle = BLUE; x.fillText('？', -95, 68); x.restore(); }
  label(x, 'WHAT  ELSE  CAN  BE  MADE ?', 112, H * 0.53 + 150, pr(t, B(67), B(67) + 0.4), BLUE, 26);
  return { fg: BLUE, tgt: { x: cxm, y: H / 2, r: 260 } };
}
const RISE3 = [[68, 69, '剧本', 'SCRIPT', INK], [69, 70, '分镜', 'STORYBOARD', BLUE], [70, 70.5, '画面', 'FRAME', PAPER], [70.5, 71, '配音', 'VOICE', INK], [71, 71.25, '剪辑', 'EDIT', BLUE], [71.25, 71.5, '调色', 'GRADE', INK], [71.5, 71.75, '成片', 'FINAL', PAPER], [71.75, 72, 'AIGC', '', INK]];
function s3Rise(x, t) {
  const ci = RISE3.findIndex(c => t >= B(c[0]) && t < B(c[1])), c = RISE3[ci < 0 ? 7 : ci], idx = ci < 0 ? 7 : ci;
  const lt = t - B(c[0]), dur = B(c[1]) - B(c[0]), bgc = c[4], fg = bgc === PAPER ? BLUE : WHITE;
  bg(x, bgc);
  if (idx === 7) {
    const z = Math.exp(Math.log(40) * Math.pow(lt / dur, 2.2));
    x.save(); x.translate(W / 2, H / 2); x.scale(z, z); x.translate(-W / 2, -H / 2); word(x, 'AIGC', W / 2, H / 2, U(900, 300), 300, { col: WHITE, track: 10 }); x.restore();
    return { fg: WHITE, tgt: null, dark: true };
  }
  const R = 360, sw = (lt / dur) * Math.PI * 2;
  x.save(); x.strokeStyle = fg; x.globalAlpha = 0.5; x.lineWidth = 3; x.beginPath(); x.arc(W / 2, H / 2, R, 0, 7); x.stroke(); x.beginPath(); x.arc(W / 2, H / 2, R * 0.82, 0, 7); x.stroke();
  x.lineWidth = 2; x.beginPath(); x.moveTo(W / 2 - R - 80, H / 2); x.lineTo(W / 2 + R + 80, H / 2); x.moveTo(W / 2, H / 2 - R - 80); x.lineTo(W / 2, H / 2 + R + 80); x.stroke();
  x.globalAlpha = 0.18; x.fillStyle = fg; x.beginPath(); x.moveTo(W / 2, H / 2); x.arc(W / 2, H / 2, R * 0.82, -Math.PI / 2, -Math.PI / 2 + sw); x.closePath(); x.fill(); x.restore();
  word(x, String(7 - idx), W / 2, H / 2, U(900, 520), 520, { col: fg, stroke: true, lw: 2 });
  word(x, c[2], W / 2, H / 2 - 20, ZH(900, 230), 230, { col: fg, scale: lerp(1.12, 1, oE(lt / dur)) });
  label(x, c[3], W / 2, H / 2 + 150, 1, fg, 28, 'center');
  const p = pr(t, NB(17), NB(18));
  x.fillStyle = fg; x.globalAlpha = 0.25; x.fillRect(80, H - 120, W - 160, 3); x.globalAlpha = 1; x.fillRect(80, H - 120, (W - 160) * p, 3);
  x.font = MONO(16); x.fillText(`RENDERING  EP.01  ${String(Math.floor(p * 100)).padStart(3, '0')}%`, 80, H - 140);
  return { fg, tgt: { x: W / 2, y: H / 2, r: 400 }, dark: bgc !== PAPER };
}
function flare(x, cx0, cy0, w, a) {
  const g = x.createLinearGradient(cx0 - w / 2, 0, cx0 + w / 2, 0);
  g.addColorStop(0, 'rgba(120,120,255,0)'); g.addColorStop(0.5, `rgba(200,200,255,${a})`); g.addColorStop(1, 'rgba(120,120,255,0)');
  x.fillStyle = g; x.fillRect(cx0 - w / 2, cy0 - 3, w, 6); x.globalAlpha = a * 0.5; x.fillRect(cx0 - w / 2, cy0 - 14, w, 28); x.globalAlpha = 1;
}
function s3Title(x, t) {
  const lt = t - NB(18);
  bg(x, INK); rays(x, lt, 0.4);
  for (const k of [72, 73, 74, 75]) { const u = pr(t, B(k), B(k) + 0.6); if (u > 0 && u < 1) { x.strokeStyle = k % 2 ? LAV : WHITE; x.globalAlpha = 1 - u; x.lineWidth = 2 + 8 * (1 - u); x.beginPath(); x.arc(W / 2, H / 2, 100 + oE(u) * 1200, 0, 7); x.stroke(); x.globalAlpha = 1; } }
  for (const s of SHARDS) { const l = t - B(72); if (l < 0) continue; const d = s.sp * l * (1 - 0.25 * l) + 60; x.save(); x.globalAlpha = clamp(1 - l * 0.6); x.translate(W / 2 + Math.cos(s.a) * d, H / 2 + Math.sin(s.a) * d); x.rotate(s.rs * l + s.a); x.fillStyle = s.c; x.beginPath(); x.moveTo(0, -s.sz); x.lineTo(s.sz * 0.3, s.sz * 0.6); x.lineTo(-s.sz * 0.25, s.sz * 0.2); x.closePath(); x.fill(); x.restore(); }
  const sc = 1 + 0.15 * beatPulse(t, 9);
  extrude(x, 'AIGC 精品剧', W / 2, H / 2 - 20, ZH(900, 200), 200, 18, Math.PI * 0.32 + Math.sin(lt * 1.8) * 0.4, WHITE, DEEP, 8, sc);
  flare(x, W / 2, H / 2 - 20, W * (0.6 + 0.4 * beatPulse(t, 5)), 0.9);
  word(x, 'AI-GENERATED  PREMIUM  SERIES', W / 2, H / 2 + 140, U(200, 34), 34, { col: LAV, track: 6, reveal: i => oE(pr(t, B(73) + i * 0.015, B(73) + 0.3 + i * 0.015)) });
  letterbox(x, pr(t, B(72), B(72) + 0.3));
  label(x, 'EP.01   SC.01   TK.01', 110, 92, 1, LAV, 16);
  label(x, 'KIRO  PICTURES  ::  2.39 : 1', W - 110, H - 70, 1, LAV, 16, 'right');
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2 - 20, r: 620 }, dark: true };
}
const STAGES = [['剧本', 'SCRIPT', sLight, B(4) + 0.3], ['分镜', 'BOARD', sGrid, B(8)], ['生成', 'GENERATE', sSphere, B(10)], ['配音', 'VOICE', sTunnel, B(18)], ['剪辑', 'EDIT', sBloom, B(24)]];
function s3Pipe(x, t) {
  const lt = t - NB(19), u = pr(t, NB(19), NB(20) - 0.05), si = clamp(Math.floor(u * 5), 0, 4), st = STAGES[si];
  bg(x, INK); grid(x, 40, BLUE, 0.12);
  const MX = W / 2 - 470, MY = 130, Mw = 940, Mh = 420;
  miniFrame(x, st[2], st[3] + lt, MX, MY, Mw, Mh, LAV, 1.5);
  x.fillStyle = 'rgba(0,0,0,0.6)'; x.fillRect(MX, MY + Mh - 64, Mw, 64);
  x.font = ZH(900, 40); x.fillStyle = WHITE; x.fillText(st[0], MX + 24, MY + Mh - 20);
  label(x, `${st[1]}  ::  ${String(si + 1).padStart(2, '0')}/05`, MX + 120, MY + Mh - 26, 1, LAV, 16);
  label(x, `REC ●  TC 00:00:${String(Math.floor(lt * 24)).padStart(2, '0')}:${String(Math.floor(lt * 600) % 24).padStart(2, '0')}`, MX + Mw - 20, MY + 32, 1, WHITE, 14, 'right');
  const TX = 210, TW = W - 110 - TX, TY = 640, tracks = ['V2', 'V1', 'A1', 'A2'];
  x.save(); x.strokeStyle = LAV; x.globalAlpha = 0.6; x.lineWidth = 1; x.beginPath();
  for (let i = 0; i <= 100; i++) { const px = TX + i / 100 * TW; x.moveTo(px, TY - 12); x.lineTo(px, TY - (i % 10 ? 16 : 26)); } x.stroke(); x.restore();
  const playX = TX + u * TW;
  tracks.forEach((tr, j) => {
    const y = TY + 10 + j * 66; label(x, tr, 110, y + 36, 1, LAV, 16);
    x.fillStyle = 'rgba(182,178,246,0.06)'; x.fillRect(TX, y, TW, 56);
    for (let s = 0; s < 5; s++) {
      const segs = j === 0 ? [[0.1, 0.55]] : j === 1 ? [[0.02, 0.48], [0.52, 0.98]] : j === 2 ? [[0.0, 0.9]] : [[0.3, 0.7]];
      for (const [a, b] of segs) {
        const cx0 = TX + (s + a) / 5 * TW, cw0 = (b - a) / 5 * TW, vis = clamp(playX - cx0, 0, cw0); if (vis <= 0) continue;
        rr(x, cx0, y + 4, vis, 48, 6);
        if (j < 2) { x.fillStyle = j === 1 ? BLUE : LAV; x.fill(); x.font = ZH(700, 16); x.fillStyle = j === 1 ? WHITE : INK; if (vis > 90) x.fillText(`${STAGES[s][0]} ${j === 1 ? 'A' : 'B'}${s + 1}`, cx0 + 10, y + 34); }
        else { x.strokeStyle = LAV; x.lineWidth = 1.5; x.stroke(); x.save(); x.beginPath(); x.rect(cx0, y + 4, vis, 48); x.clip(); x.beginPath(); x.strokeStyle = WHITE; const wv = aud(t).wave; for (let q = 0; q < 60; q++) { const px = cx0 + q / 59 * cw0, py = y + 28 + wv[(q * 2 + s * 13) % 160] * 18; q ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); x.restore(); }
      }
    }
  });
  STAGES.forEach((s, i) => { const on = si >= i; zlabel(x, s[0], TX + (i + 0.5) / 5 * TW, TY - 40, 1, on ? WHITE : LAV, 24, on ? 900 : 500, 'center'); });
  x.fillStyle = WHITE; x.fillRect(playX - 1, TY - 30, 3, 300); x.beginPath(); x.moveTo(playX - 10, TY - 30); x.lineTo(playX + 11, TY - 30); x.lineTo(playX + 1, TY - 16); x.fill();
  label(x, 'AIGC  PIPELINE  ::  一条龙全流程', 110, 92, 1, WHITE, 16);
  return { fg: WHITE, tgt: { x: playX, y: TY + 140, r: 60 }, dark: true };
}
const SHOTS = [[sTunnel, B(18.5)], [sSphere, B(10.5)], [sBloom, B(24.5)], [sGrid, B(8.5)], [sImpact, B(16.3)], [sMarquee, B(6.5)], [sLight, B(5)], [sMirror, B(20.5)], [sBoot, B(3.5)]];
const NOTES = ['WS 全景', 'CU 特写', 'PAN →', 'DOLLY IN', 'OTS 过肩', 'TOP 俯拍', 'ECU 大特写', 'TRACK ←', 'FADE 淡出'];
function s3Strip(x, t) {
  const lt = t - NB(20);
  bg(x, INK); grid(x, 60, BLUE, 0.15, lt * 80);
  x.save(); x.translate(W / 2, H * 0.58); x.rotate(-0.07); x.translate(-W / 2, -H * 0.58);
  const sh = 420, sy = H * 0.58 - sh / 2, fw = 600, fh = 338, gap = 50, unit = fw + gap;
  x.fillStyle = '#0d0d16'; x.fillRect(-300, sy, W + 600, sh);
  const off = lt * 420 + stepE(t, NB(20)) * 160;
  x.save(); x.translate(-300, 0); perfs(x, sy + 4, 30, -off, '#0d0d16', LAV); perfs(x, sy + sh - 34, 30, -off, '#0d0d16', LAV); x.restore();
  for (let k = -1; k < 5; k++) {
    const idx = Math.floor(off / unit) + k, px = -300 + idx * unit - off + 100, n = ((idx % 9) + 9) % 9;
    if (px > W + 300 || px + fw < -300) continue;
    miniFrame(x, SHOTS[n][0], SHOTS[n][1] + lt, px, sy + 41, fw, fh, LAV, 1);
    label(x, `SHOT ${String(n + 1).padStart(2, '0')}`, px + 12, sy + 41 + 24, 1, WHITE, 14);
  }
  x.restore();
  word(x, '每一帧，都是生成的', 110, H * 0.16, ZH(900, 84), 84, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.04, 0.3 + i * 0.04)) });
  label(x, 'EVERY  FRAME,  GENERATED  ::  24 FPS  ::  ANAMORPHIC', 112, H * 0.16 + 70, pr(lt, 0.2, 0.6), LAV, 18);
  return { fg: WHITE, tgt: { x: W / 2, y: H * 0.58, r: 330 }, dark: true };
}
const CREW = [['编剧', 'WRITER'], ['导演', 'DIRECTOR'], ['摄影', 'CAMERA'], ['美术', 'ART'], ['演员', 'CAST'], ['配音', 'VOICE'], ['剪辑', 'EDITOR'], ['调色', 'COLOR']];
function s3Crew(x, t) {
  const lt = t - NB(21);
  bg(x, INK); grid(x, 60, BLUE, 0.15);
  const pulse = beatPulse(t, 7);
  word(x, '一个人 = 一个剧组', W / 2, H * 0.2, ZH(900, 110), 110, { col: WHITE, scale: 1 + 0.03 * pulse, reveal: i => oE(pr(lt, i * 0.04, 0.3 + i * 0.04)) });
  word(x, 'ONE  PERSON  =  ONE  CREW', W / 2, H * 0.2 + 95, U(200, 30), 30, { col: LAV, track: 6 });
  const cw = 300, ch = 170, gx0 = W / 2 - (4 * cw + 3 * 30) / 2, gy0 = H * 0.42;
  CREW.forEach(([z, e], i) => {
    const cx0 = gx0 + (i % 4) * (cw + 30), cy0 = gy0 + Math.floor(i / 4) * (ch + 30), tf = NB(21) + 0.08 + i * BP / 2, u = pr(t, tf, tf + 0.16), ai = u >= 0.5;
    x.save(); x.translate(cx0 + cw / 2, cy0 + ch / 2); x.scale(1, Math.max(0.02, Math.abs(Math.cos(u * Math.PI))));
    rr(x, -cw / 2, -ch / 2, cw, ch, 14); x.fillStyle = ai ? BLUE : 'rgba(182,178,246,0.06)'; x.fill(); x.strokeStyle = ai ? WHITE : LAV; x.lineWidth = 1.5; x.stroke();
    x.textAlign = 'center';
    if (!ai) { x.font = ZH(900, 52); x.fillStyle = WHITE; x.fillText(z, 0, 10); x.font = MONO(14); x.fillStyle = LAV; x.fillText(e, 0, 50); }
    else { x.font = U(900, 60); x.fillStyle = WHITE; x.fillText('AI', -30, 22); x.font = ZH(700, 26); x.fillText(z, 70, 16); x.font = MONO(12); x.fillText(`${e} :: ON`, 0, 62); }
    x.restore();
  });
  const n = clamp(Math.floor((t - NB(21) - 0.08) / (BP / 2)) + 1, 0, 8);
  label(x, `CREW ${n}/8 → AI`, W / 2, gy0 + 2 * (ch + 30) + 30, 1, LAV, 18, 'center');
  mark(x, W - 170, H * 0.2, 60, t, WHITE, 1);
  return { fg: WHITE, tgt: { x: W / 2, y: gy0 + ch + 15, r: 680 }, dark: true };
}
function s3Board(x, t) {
  const lt = t - NB(22), fw = 400, fh = 225, g = 28, tw = 3 * fw + 2 * g, th = 3 * fh + 2 * g;
  bg(x, INK); grid(x, 60, BLUE, 0.12);
  const n = clamp(Math.floor(lt / (BP / 3)) + 1, 1, 9), z = 1 + 0.1 * (lt / (4 * BP));
  x.save(); x.translate(W / 2, H / 2 + 30); x.scale(z, z); x.rotate(-0.015 + lt * 0.006); x.translate(-W / 2, -H / 2 - 30);
  const ox = W / 2 - tw / 2, oy = H / 2 + 30 - th / 2;
  for (let i = 0; i < 9; i++) {
    const px = ox + (i % 3) * (fw + g), py = oy + Math.floor(i / 3) * (fh + g);
    if (i >= n) { x.save(); x.strokeStyle = LAV; x.globalAlpha = 0.35; x.setLineDash([6, 6]); x.strokeRect(px, py, fw, fh); x.restore(); label(x, String(i + 1).padStart(2, '0'), px + fw / 2, py + fh / 2 + 6, 1, LAV, 18, 'center'); continue; }
    const cur = i === n - 1;
    miniFrame(x, SHOTS[i][0], SHOTS[i][1] + lt, px, py, fw, fh, cur ? WHITE : LAV, cur ? 4 : 1);
    x.fillStyle = 'rgba(0,0,0,0.6)'; x.fillRect(px, py + fh - 30, fw, 30);
    label(x, String(i + 1).padStart(2, '0'), px + 10, py + fh - 9, 1, WHITE, 14); zlabel(x, NOTES[i], px + fw - 10, py + fh - 8, 1, WHITE, 16, 500, 'right');
  }
  x.restore();
  label(x, 'STORYBOARD  ::  9 SHOTS  ::  AI-GENERATED', 110, 92, 1, WHITE, 16);
  const ci = n - 1, cpx = ox + (ci % 3) * (fw + g) + fw / 2, cpy = oy + Math.floor(ci / 3) * (fh + g) + fh / 2;
  return { fg: WHITE, tgt: { x: W / 2 + (cpx - W / 2) * z, y: H / 2 + 30 + (cpy - H / 2 - 30) * z, r: 230 * z }, dark: true };
}
function s3Line(x, t) {
  const lt = t - NB(23);
  bg(x, INK); grid(x, 60, BLUE, 0.12, -lt * 40);
  const PX = 110, PY = 230, PW = 640, PH = 300;
  rr(x, PX, PY, PW, PH, 16); x.fillStyle = 'rgba(182,178,246,0.07)'; x.fill(); x.strokeStyle = LAV; x.lineWidth = 1.5; x.stroke();
  label(x, 'PROMPT  ::  一句话', PX + 24, PY + 40, 1, LAV, 16);
  const s = '「一个关于时间的悬疑短剧」', u = pr(t, B(92), B(92) + 0.45); x.font = ZH(700, 40); x.fillStyle = WHITE; const ts = typed(s, u); x.fillText(ts, PX + 24, PY + 150);
  if (u < 1 || Math.floor(lt * 4) % 2) x.fillRect(PX + 28 + x.measureText(ts).width, PY + 116, 16, 44);
  label(x, '> generate --series --ep 01', PX + 24, PY + 240, pr(t, B(92) + 0.4, B(92) + 0.6), LAV, 16);
  const au = oE(pr(t, B(93), B(93) + 0.3)), ax0 = PX + PW + 30, ax1 = W * 0.47;
  x.save(); x.strokeStyle = WHITE; x.lineWidth = 2; x.setLineDash([10, 8]); x.lineDashOffset = -lt * 80; x.beginPath(); x.moveTo(ax0, PY + PH / 2); x.lineTo(lerp(ax0, ax1, au), PY + PH / 2); x.stroke(); x.restore();
  if (au > 0.9) { x.fillStyle = WHITE; x.beginPath(); x.moveTo(ax1 + 18, PY + PH / 2); x.lineTo(ax1 - 4, PY + PH / 2 - 14); x.lineTo(ax1 - 4, PY + PH / 2 + 14); x.fill(); }
  const fu = oE(pr(t, B(93) + 0.15, B(93) + 0.6)), FW = 940 * lerp(0.3, 1, fu), FH = FW * 9 / 16, FX = W * 0.735 - FW / 2, FY = PY + PH / 2 - FH / 2;
  if (fu > 0) { miniFrame(x, sTunnel, B(19) + lt, FX, FY, FW, FH, WHITE, 2); x.fillStyle = '#000'; x.fillRect(FX, FY, FW, FH * 0.11); x.fillRect(FX, FY + FH * 0.89, FW, FH * 0.11); label(x, 'EP.01  时间之外', FX + 20, FY + FH * 0.89 + 28, fu, WHITE, 16); }
  word(x, '从一句话，到一部剧', W / 2, H * 0.8, ZH(900, 104), 104, { col: WHITE, reveal: i => oE(pr(t, B(94) + i * 0.04, B(94) + 0.3 + i * 0.04)) });
  label(x, 'FROM  ONE  LINE  TO  A  SERIES', W / 2, H * 0.8 + 85, pr(t, B(95), B(95) + 0.4), LAV, 22, 'center');
  return { fg: WHITE, tgt: fu > 0.5 ? { x: FX + FW / 2, y: FY + FH / 2, r: FW / 2 } : { x: PX + PW / 2, y: PY + PH / 2, r: PW / 2 }, dark: true };
}

// ---------------- CH.04 FOLLOW ----------------
const PILLARS = [['实战', 'PRACTICE', '真实项目 · 全流程拆解', sGrid, B(8.5)], ['方法', 'METHOD', '可复制的 AI 工作流', sBloom, B(25)], ['作品', 'WORKS', '持续更新的 AIGC 作品', sTunnel, B(18.5)]];
function s4Intro(x, t) {
  const lt = t - NB(24), late = t >= NB(25);
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 20);
  word(x, '关注我，你能持续看到', 110, H * 0.2, ZH(900, 96), 96, { align: 'left', col: BLUE, reveal: i => oE(pr(t, NB(24) + 0.05 + i * 0.06, NB(24) + 0.35 + i * 0.06)) });
  word(x, 'FOLLOW  FOR', 112, H * 0.2 + 92, U(900, 44), 44, { align: 'left', col: BLUE, track: 4, reveal: i => oE(pr(t, B(97) + i * 0.03, B(97) + 0.3 + i * 0.03)) });
  const cw = 540, ch = 520, g = 40, x0 = W / 2 - (3 * cw + 2 * g) / 2, y0 = H * 0.4;
  PILLARS.forEach((p, i) => {
    const X = x0 + i * (cw + g), du = oE(pr(t, B(98 + i * 0.5), B(98 + i * 0.5) + 0.5));
    x.save(); x.strokeStyle = BLUE; x.lineWidth = 1.5; x.setLineDash([8, 8]); x.globalAlpha = 0.8;
    x.beginPath(); x.moveTo(X, y0); x.lineTo(X + cw * du, y0); x.moveTo(X + cw, y0); x.lineTo(X + cw, y0 + ch * du); x.moveTo(X + cw, y0 + ch); x.lineTo(X + cw - cw * du, y0 + ch); x.moveTo(X, y0 + ch); x.lineTo(X, y0 + ch - ch * du); x.stroke(); x.restore();
    if (du <= 0) return;
    word(x, `0${i + 1}`, X + 30, y0 + 70, U(900, 70), 70, { align: 'left', col: BLUE, stroke: true, lw: 1.5 });
    const fill = late ? pr(t, NB(25) + i * 0.15, NB(26) - 0.3) : 0;
    if (late) { x.fillStyle = BLUE; x.globalAlpha = 0.25; x.fillRect(X + 30, y0 + ch - 50, cw - 60, 6); x.globalAlpha = 1; x.fillRect(X + 30, y0 + ch - 50, (cw - 60) * fill, 6); }
    x.save(); x.globalAlpha = late ? 0.2 + 0.8 * fill : 0.15; zlabel(x, p[0], X + 30, y0 + 230, 1, BLUE, 110, 900); x.restore();
    label(x, p[1], X + 32, y0 + 290, late ? fill : 0, BLUE, 22, 'left', i);
    if (late && Math.floor((t - NB(25)) / (BP / 4)) % 2 && t > B(102)) { x.fillStyle = BLUE; x.globalAlpha = 0.15; x.fillRect(X, y0, cw, ch); x.globalAlpha = 1; }
  });
  label(x, late ? 'SYNCING CHANNEL …' : 'CH.04  /  FOLLOW', W - 110, H * 0.2 + 80, 1, BLUE, 16, 'right');
  return { fg: BLUE, tgt: { x: W / 2, y: y0 + ch / 2, r: 860 } };
}
function s4Pillars(x, t) {
  const lt = t - NB(26), fl = t >= B(107) && t < B(107) + 0.15;
  bg(x, INK); grid(x, 60, BLUE, 0.15, lt * 60); rays(x, lt, 0.2);
  const cw = 540, ch = 760, g = 40, x0 = W / 2 - (3 * cw + 2 * g) / 2, y0 = H / 2 - ch / 2 + 20;
  PILLARS.forEach((p, i) => {
    const u = oE(pr(t, B(104 + i), B(104 + i) + 0.35)); if (u <= 0) return;
    const X = x0 + i * (cw + g), Y = y0 + (1 - u) * 300, on = fl || i === Math.min(2, Math.floor((t - NB(26)) / BP));
    x.save(); x.globalAlpha = clamp(u * 1.5);
    rr(x, X, Y, cw, ch, 18); x.fillStyle = on ? BLUE : 'rgba(182,178,246,0.06)'; x.fill(); x.strokeStyle = on ? WHITE : LAV; x.lineWidth = 2; x.stroke();
    miniFrame(x, p[3], p[4] + lt, X + 24, Y + 24, cw - 48, 250, WHITE, 1);
    word(x, `0${i + 1}`, X + 34, Y + 340, U(900, 64), 64, { align: 'left', col: WHITE, stroke: true, lw: 1.5 });
    word(x, p[0], X + 30, Y + 470, ZH(900, 150), 150, { align: 'left', col: WHITE });
    word(x, p[1], X + 34, Y + 580, U(200, 40), 40, { align: 'left', col: on ? WHITE : LAV, track: 6 });
    x.font = ZH(500, 30); x.fillStyle = WHITE; x.fillText(p[2], X + 34, Y + 660);
    x.restore();
  });
  return { fg: WHITE, tgt: { x: x0 + Math.min(2, Math.floor((t - NB(26)) / BP)) * (cw + g) + cw / 2, y: y0 + ch / 2, r: 300 }, dark: true };
}
function s4Tunnel(x, t) {
  bg(x, INK);
  const lt = t - NB(27);
  const rg = x.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 700); rg.addColorStop(0, 'rgba(38,38,230,0.55)'); rg.addColorStop(1, 'rgba(7,7,12,0)'); x.fillStyle = rg; x.fillRect(0, 0, W, H);
  const travel = lt * 1400 + stepE(t, NB(27)) * 320, N = 12, sp = 300, f = 800, R = 560;
  x.save(); x.translate(W / 2, H / 2); x.rotate(lt * 0.35); x.translate(-W / 2, -H / 2);
  x.strokeStyle = WHITE; x.lineWidth = 1.5;
  for (const s of STARS) { const z = ((s[2] - travel * 2.2) % 4000 + 4000) % 4000 + 30; const p1 = proj([s[0] * 0.6, s[1] * 0.6, z], f), p2 = proj([s[0] * 0.6, s[1] * 0.6, z + 220], f); x.globalAlpha = clamp(1 - z / 4000) * 0.8; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  const rings = []; for (let i = 0; i < N; i++) rings.push({ i, z: (((i * sp - travel) % (N * sp)) + N * sp) % (N * sp) + 80 });
  rings.sort((a, b) => b.z - a.z);
  for (const { i, z } of rings) {
    const r = f * R / z; if (r > 1500) continue; const a = clamp((N * sp - z) / (N * sp * 0.6)) * clamp((1500 - r) / 400), col = i % 2 ? WHITE : LAV;
    x.strokeStyle = col; x.globalAlpha = a; x.lineWidth = Math.max(1, f * 4 / z); x.beginPath(); x.arc(W / 2, H / 2, r, 0, 7); x.stroke();
    if (f * 46 / z > 7) ctextF(x, '实战 · 方法 · 作品 · ', W / 2, H / 2, r * 0.88, (i % 2 ? 1 : -1) * lt * 0.9 + i * 0.4, ZH(700, f * 46 / z), col, a);
  }
  x.globalAlpha = 1; x.restore();
  const bi = clamp(Math.floor((t - NB(27)) / BP), 0, 3), wd = ['实战', '方法', '作品', 'KIRO'][bi], pop = 1 + 0.2 * dec(t, B(108 + bi), 10);
  x.fillStyle = INK; x.beginPath(); x.arc(W / 2, H / 2, 250, 0, 7); x.fill();
  ticks(x, W / 2, H / 2, 255, 90, 8, lt, WHITE, 0.8); dashedRing(x, W / 2, H / 2, 300, -lt * 1.5, LAV, 0.7, 2, 24);
  word(x, wd, W / 2, H / 2 - 10, bi === 3 ? U(900, 130) : ZH(900, 170), bi === 3 ? 130 : 170, { col: WHITE, scale: pop, track: bi === 3 ? 6 : 0 });
  label(x, ['PRACTICE', 'METHOD', 'WORKS', 'FOLLOW'][bi], W / 2, H / 2 + 120, 1, LAV, 20, 'center');
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2, r: 320 }, dark: true };
}

// ---------------- RECAP + END ----------------
const RECAP = [[s1Me, B(18.6)], [s1Pan, B(21)], [s2Tool, B(40.4)], [s2Tool, B(49)], [s2Flow, B(58.5)], [s3Title, B(73)], [s3Board, B(90.5)], [s4Pillars, B(107.3)]];
function s5Recap(x, t) {
  const i = clamp(Math.floor((t - NB(28)) / (BP / 2)), 0, 7), [fn, rep] = RECAP[i], lt = t - NB(28) - i * BP / 2;
  x.save(); x.translate(W / 2, H / 2); const z = 1.08 - 0.08 * oE(lt / 0.25); x.scale(z, z); x.translate(-W / 2, -H / 2);
  const r = fn(x, rep + lt); x.restore();
  label(x, `RECAP ${String(i + 1).padStart(2, '0')} / 08`, W / 2, 130, 1, r.fg, 16, 'center');
  return r;
}
function s5End(x, t) {
  const t0 = NB(29), lt = t - t0;
  if (lt >= 1.8) {
    bg(x, INK); const a = 1 - pr(lt, 1.95, 2.3);
    x.globalAlpha = a; mark(x, W / 2, H / 2 - 40, 38, t, WHITE, 1);
    x.font = MONO(20); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('K I R O', W / 2, H / 2 + 46);
    x.font = ZH(500, 18); x.fillText('关注 · 持续更新', W / 2, H / 2 + 80); x.textAlign = 'left'; x.globalAlpha = 1;
    return { fg: WHITE, nohud: true };
  }
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.25);
  const mx0 = W * 0.27, gA = pr(lt, 0.1, 0.4) * (1 - pr(lt, 1.15, 1.55));
  rosette(x, mx0, H / 2, 8, 3, 5, 330, lt * 0.15, oC(pr(lt, 0, 1.0)), BLUE, 1, 0.3);
  x.save(); x.strokeStyle = BLUE; x.lineWidth = 1; x.globalAlpha = 0.6 * gA; x.setLineDash([4, 6]);
  for (const k of [1.25, 1.618, 2.0]) { x.beginPath(); x.arc(mx0, H / 2, 165 * k * oE(pr(lt, 0, 0.5)), 0, 7); x.stroke(); }
  x.beginPath(); x.moveTo(mx0, 0); x.lineTo(mx0, H); x.moveTo(0, H / 2); x.lineTo(W, H / 2); x.stroke(); x.restore();
  mark(x, mx0, H / 2, 165, t, BLUE, pr(lt, 0, 0.55), { disc: PAPER });
  const pos = word(x, 'KIRO', W * 0.41, H / 2 - 70, U(900, 220), 220, { align: 'left', col: BLUE, track: lerp(4, 22, oC(pr(lt, 0, 1.8))), reveal: i => oE(pr(lt, 0.08 + i * 0.07, 0.4 + i * 0.07)) });
  const ww = pos[3].x + pos[3].w - pos[0].x;
  x.fillStyle = BLUE; x.fillRect(W * 0.41, H / 2 + 50, ww * oE(pr(lt, 0.3, 0.7)), 3);
  zlabel(x, '会用 AI 把事做完的人', W * 0.41, H / 2 + 120, pr(lt, 0.35, 0.8), BLUE, 52, 900);
  const cu = oB(pr(lt, 0.7, 1.0));
  if (cu > 0) { const cx0 = W * 0.41, cy0 = H / 2 + 170, s = 1 + 0.05 * beatPulse(t, 6); x.save(); x.translate(cx0 + 150, cy0 + 36); x.scale(cu * s, cu * s); x.translate(-cx0 - 150, -cy0 - 36); rr(x, cx0, cy0, 300, 72, 36); x.fillStyle = BLUE; x.fill(); x.font = ZH(900, 32); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('＋ 关注 KIRO', cx0 + 150, cy0 + 48); x.restore(); }
  zlabel(x, '实战 / 方法 / 作品 — 持续更新', W * 0.41 + 330, H / 2 + 216, pr(lt, 0.9, 1.3), BLUE, 24, 500);
  return { fg: BLUE, tgt: gA > 0.05 ? { x: mx0, y: H / 2, r: 210 } : null };
}

// ===================== Kimi K3.1 Pro — KIRO news flash =====================
const END_T = 61.6;
function termPanel(x, X, Y, w, h, lines, lt, title, step) {
  x.save(); x.fillStyle = 'rgba(21,21,126,0.35)'; rr(x, X, Y, w, h, 14); x.fill(); x.strokeStyle = LAV; x.lineWidth = 1.5; x.stroke();
  for (let i = 0; i < 3; i++) { x.fillStyle = i ? LAV : BLUE; x.beginPath(); x.arc(X + 24 + i * 20, Y + 22, 5, 0, 7); x.fill(); }
  label(x, title, X + w / 2, Y + 27, 1, LAV, 13, 'center');
  const n = clamp(Math.floor(lt / step) + 1, 1, lines.length);
  for (let i = 0; i < n; i++) {
    const y = Y + 78 + i * 38, ok = lines[i].startsWith('[ OK ]');
    if (ok) { x.fillStyle = BLUE; x.fillRect(X + 18, y - 25, w - 36, 34); }
    x.font = MONO(17); x.fillStyle = ok || i === 0 ? WHITE : LAV; x.fillText(i === n - 1 && !ok ? typed(lines[i], clamp((lt - i * step) / 0.12)) : lines[i], X + 28, y);
  }
  x.restore();
}
function chip(x, X, Y, txt, u, fg, bgc, filled, size = 28) {
  if (u <= 0) return 0; x.save(); x.font = ZH(700, size); const w = x.measureText(txt).width + size * 1.4, h = size * 2;
  x.translate(X + w / 2, Y + h / 2); x.scale(u, u); x.translate(-X - w / 2, -Y - h / 2);
  rr(x, X, Y, w, h, h / 2); if (filled) { x.fillStyle = fg; x.fill(); } else { x.strokeStyle = fg; x.lineWidth = 2; x.stroke(); }
  x.fillStyle = filled ? bgc : fg; x.textAlign = 'center'; x.fillText(txt, X + w / 2, Y + h * 0.66); x.restore(); return w;
}
function source(x, txt, fg) { label(x, txt, W / 2, H - 52, 1, fg, 12, 'center'); }
function bigNum(x, str, px, py, size, col, align = 'left', scale = 1) { return word(x, str, px, py, U(900, size), size, { align, col, scale }); }
const cnt = (v, u, d = 1) => (v * oE(clamp(u))).toFixed(d);

// ---------- intro ----------
function kIntro(x, t) {
  bg(x, INK);
  const pg = oC(pr(t, 0, 1.6));
  x.save(); x.strokeStyle = LAV; x.globalAlpha = 0.1; x.lineWidth = 1;
  for (let i = 1; i <= 8; i++) { x.beginPath(); x.arc(W / 2, H / 2, i * 75 * pg, 0, 7); x.stroke(); }
  x.restore(); ticks(x, W / 2, H / 2, 470, 180, 6, -t * 0.1, LAV, 0.35 * pg);
  const a = aud(t), lw = oE(pr(t, 0, 0.5)) * W;
  x.save(); x.beginPath(); x.rect(W / 2 - lw / 2, 0, lw, H); x.clip(); x.strokeStyle = WHITE; x.globalAlpha = 0.45; x.lineWidth = 1.2; x.beginPath();
  for (let i = 0; i < 160; i++) { const px = i / 159 * W, py = H / 2 + 190 + a.wave[i] * 30 * Math.sin(i / 159 * Math.PI); i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); x.restore();
  chip(x, W / 2 - 110, H / 2 - 220, '抖音热搜 · HOT', oB(pr(t, 0.05, 0.35)), WHITE, BLUE, true, 26);
  label(x, 'BREAKING  ·  2026.10.24  01:15', W / 2, H / 2 - 60, pr(t, 0.1, 0.8), LAV, 30, 'center', 2);
  word(x, '月之暗面 凌晨发布', W / 2, H / 2 + 60, ZH(900, 110), 110, { col: WHITE, reveal: i => oE(pr(t, B(1) + i * 0.06, B(1) + 0.3 + i * 0.06)) });
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2 + 60, r: 480 }, dark: true };
}
// ---------- chorus 1 ----------
function kImpact(x, t) {
  const lt = t - B(4);
  bg(x, INK); rays(x, lt, 0.4);
  x.save(); x.strokeStyle = WHITE; x.lineWidth = 2; x.globalAlpha = 0.3;
  for (let i = 0; i < 90; i++) { const a = hash(i * 3.3) * 6.283, r1 = ((hash(i) * 1400 + lt * 2800) % 1400) + 90; x.beginPath(); x.moveTo(W / 2 + Math.cos(a) * r1, H / 2 + Math.sin(a) * r1); x.lineTo(W / 2 + Math.cos(a) * (r1 + 140), H / 2 + Math.sin(a) * (r1 + 140)); x.stroke(); }
  x.restore();
  for (let k = 4; k < 8; k++) { const u = pr(t, B(k), B(k) + 0.6); if (u > 0 && u < 1) { x.strokeStyle = k % 2 ? LAV : WHITE; x.globalAlpha = 1 - u; x.lineWidth = 2 + 10 * (1 - u); x.beginPath(); x.arc(W / 2, H / 2, 80 + oE(u) * 1300, 0, 7); x.stroke(); x.globalAlpha = 1; } }
  for (const s of SHARDS) { const l = t - B(s.k === 16 ? 4 : 6); if (l < 0) continue; const d = s.sp * l * (1 - 0.3 * l) + 60; x.save(); x.globalAlpha = clamp(1 - l * 0.9); x.translate(W / 2 + Math.cos(s.a) * d, H / 2 + Math.sin(s.a) * d); x.rotate(s.rs * l + s.a); x.fillStyle = s.c; x.beginPath(); x.moveTo(0, -s.sz); x.lineTo(s.sz * 0.3, s.sz * 0.6); x.lineTo(-s.sz * 0.25, s.sz * 0.2); x.closePath(); x.fill(); x.restore(); }
  const sc = 1 + 0.2 * beatPulse(t, 10);
  word(x, 'Kimi', W / 2, H / 2 - 230, U(200, 90), 90, { col: LAV, track: 30, reveal: i => oE(pr(t, B(4) + i * 0.05, B(4) + 0.3 + i * 0.05)) });
  extrude(x, 'K3.1 Pro', W / 2, H / 2 - 30, U(900, 250), 250, 20, Math.PI * 0.28 + Math.sin(lt * 2.2) * 0.6, WHITE, DEEP, 8, sc);
  const lu = oB(pr(t, B(6), B(6) + 0.3));
  if (lu > 0) { x.save(); x.translate(W / 2, H / 2 + 200); x.scale(lu, lu); x.fillStyle = BLUE; x.fillRect(-170, -78, 340, 156); x.font = ZH(900, 120); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('来了', 0, 44); x.restore(); }
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2 - 30, r: 760 }, dark: true };
}
function kTitle(x, t) {
  const lt = t - B(8);
  bg(x, BLUE);
  x.save(); x.translate(W / 2, H / 2); x.rotate(-0.08); x.scale(1.15, 1.15); x.translate(-W / 2, -H / 2);
  x.font = U(900, 130); const unit = x.measureText('K3.1 PRO   ').width;
  for (let j = 0; j < 8; j++) { const y = H / 2 + (j - 3.5) * 150, dir = j % 2 ? 1 : -1; let px = ((((dir * (lt * 380 + stepE(t, B(8)) * 220)) + j * 137) % unit) + unit) % unit - unit * 2; x.strokeStyle = WHITE; x.globalAlpha = 0.18; x.lineWidth = 2; for (; px < W + unit; px += unit) x.strokeText('K3.1 PRO', px, y + 46); }
  x.restore(); x.globalAlpha = 1;
  x.fillStyle = INK; x.fillRect(0, H / 2 - 250, W, 500);
  word(x, 'Kimi K3.1 Pro', 120, H / 2 - 120, U(900, 120), 120, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.025, 0.25 + i * 0.025)) });
  label(x, 'MOONSHOT AI  ::  K3.1 SERIES · NO.01  ::  首个 Pro', 124, H / 2 - 30, pr(lt, 0.1, 0.5), LAV, 16);
  const tags = ['3T 级参数', '1M 上下文', '开源权重', '速度版 2–3×'];
  let px = 120; tags.forEach((tg, i) => { const w = chip(x, px, H / 2 + 40, tg, oB(pr(t, B(8 + i), B(8 + i) + 0.3)), i === Math.min(3, Math.floor((t - B(8)) / BP)) ? WHITE : LAV, INK, i === Math.min(3, Math.floor((t - B(8)) / BP)), 34); px += (w || 260) + 24; });
  mark(x, W - 230, H / 2 - 90, 110, t, WHITE, 1, { disc: INK });
  label(x, 'KIRO · 热点速递', W - 230, H / 2 + 80, 1, LAV, 15, 'center');
  return { fg: WHITE, tgt: { x: W - 230, y: H / 2 - 90, r: 140 }, dark: true };
}
function kParams(x, t) {
  bg(x, INK);
  const lt = t - B(12), m = ioC(pr(t, B(13), B(16) - 0.1)), pulse = beatPulse(t, 6), sc = 330 * (1 + 0.1 * pulse), cxp = W * 0.66;
  const scanY = Math.sin(lt * 2.6) * 0.9, tilt = 0.35 + m * 0.6, scr = [];
  for (let i = 0; i < NP; i++) {
    let p = [lerp(SPH[i][0], TOR[i][0], m), lerp(SPH[i][1], TOR[i][1], m), lerp(SPH[i][2], TOR[i][2], m)];
    const inBand = Math.abs(p[1] - scanY) < 0.06; p = rotX(rotY(p, lt * 0.8), tilt);
    const q = proj([p[0] * sc, p[1] * sc, p[2] * sc + 1100], 1100, cxp, H / 2), dpt = clamp((1 - p[2]) / 2);
    x.fillStyle = inBand || dpt > 0.5 ? WHITE : LAV; x.globalAlpha = inBand ? 1 : 0.3 + 0.6 * dpt; const s = inBand ? 5 : 1.2 + 2.4 * dpt; x.fillRect(q[0] - s / 2, q[1] - s / 2, s, s);
    if (i % 9 === 0 && dpt > 0.55) scr.push(q);
  }
  x.globalAlpha = 1; plexus(x, scr, 95, LAV, 0.5);
  label(x, '01 / SCALE', 120, H * 0.26, 1, LAV, 18);
  const u = pr(t, B(12), B(13) + 0.2);
  bigNum(x, u >= 1 ? '3T' : `${cnt(3, u)}T`, 110, H * 0.45, 300, WHITE, 'left', 1 + 0.06 * pulse);
  zlabel(x, '3T 级参数 · 开源最大', 120, H * 0.65, pr(t, B(13), B(13) + 0.4), WHITE, 56, 900);
  label(x, 'MoE  ::  总参 2.8T  /  激活 104B', 122, H * 0.65 + 60, pr(t, B(14), B(14) + 0.4), LAV, 18);
  zlabel(x, '* 官方口径 3T-class；参数拆分据 aisidaily', 122, H * 0.65 + 100, pr(t, B(14), B(14) + 0.4), LAV, 16, 500);
  return { fg: WHITE, tgt: { x: cxp, y: H / 2, r: 300 }, dark: true };
}
function kContext(x, t) {
  bg(x, INK);
  const lt = t - B(16);
  const rg = x.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 700); rg.addColorStop(0, 'rgba(38,38,230,0.55)'); rg.addColorStop(1, 'rgba(7,7,12,0)'); x.fillStyle = rg; x.fillRect(0, 0, W, H);
  const travel = lt * 1500 + stepE(t, B(16)) * 320, N = 13, sp = 280, f = 800, R = 560;
  x.save(); x.translate(W / 2, H / 2); x.rotate(lt * 0.35); x.translate(-W / 2, -H / 2);
  x.strokeStyle = WHITE; x.lineWidth = 1.5;
  for (const s of STARS) { const z = ((s[2] - travel * 2.2) % 4000 + 4000) % 4000 + 30; const p1 = proj([s[0] * 0.6, s[1] * 0.6, z], f), p2 = proj([s[0] * 0.6, s[1] * 0.6, z + 220], f); x.globalAlpha = clamp(1 - z / 4000) * 0.8; x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  const rings = []; for (let i = 0; i < N; i++) rings.push({ i, z: (((i * sp - travel) % (N * sp)) + N * sp) % (N * sp) + 80 }); rings.sort((a, b) => b.z - a.z);
  for (const { i, z } of rings) { const r = f * R / z; if (r > 1500) continue; const a = clamp((N * sp - z) / (N * sp * 0.6)) * clamp((1500 - r) / 400), col = i % 2 ? WHITE : LAV; x.strokeStyle = col; x.globalAlpha = a; x.lineWidth = Math.max(1, f * 4 / z); x.beginPath(); x.arc(W / 2, H / 2, r, 0, 7); x.stroke(); if (f * 38 / z > 5) ctext(x, '1,000,000 TOKENS • ', W / 2, H / 2, r * 0.9, (i % 2 ? 1 : -1) * lt * 0.9 + i * 0.4, f * 38 / z, col, a); }
  x.globalAlpha = 1; x.restore();
  x.fillStyle = INK; x.beginPath(); x.arc(W / 2, H / 2, 270, 0, 7); x.fill();
  ticks(x, W / 2, H / 2, 275, 100, 8, lt, WHITE, 0.8); dashedRing(x, W / 2, H / 2, 320, -lt * 1.5, LAV, 0.7, 2, 24);
  const n = Math.floor(1000000 * oE(pr(t, B(16), B(18))));
  word(x, n.toLocaleString('en-US'), W / 2, H / 2 - 40, U(900, 66), 66, { col: WHITE });
  word(x, '1M 上下文', W / 2, H / 2 + 70, ZH(900, 80), 80, { col: WHITE, scale: 1 + 0.1 * beatPulse(t, 9) });
  label(x, 'CONTEXT WINDOW  ::  一次读完整个代码库 / 整摞财报', W / 2, H / 2 + 380, pr(t, B(17), B(17) + 0.5), LAV, 18, 'center');
  return { fg: WHITE, tgt: { x: W / 2, y: H / 2, r: 330 }, dark: true };
}
function padlock(x, cxp, cyp, s, open, col) {
  x.save(); x.strokeStyle = col; x.fillStyle = col; x.lineWidth = s * 0.14;
  x.save(); x.translate(cxp + s * 0.35, cyp - s * 0.55 - open * s * 0.45); x.rotate(-open * 0.5); x.beginPath(); x.arc(-s * 0.35, 0, s * 0.35, Math.PI, 0); x.lineTo(0, s * 0.25); x.moveTo(-s * 0.7, 0); x.lineTo(-s * 0.7, s * 0.2 + open * s * 0.1); x.stroke(); x.restore();
  rr(x, cxp - s * 0.6, cyp - s * 0.45, s * 1.2, s * 0.95, s * 0.12); x.fill();
  x.fillStyle = INK; x.beginPath(); x.arc(cxp, cyp, s * 0.12, 0, 7); x.fill(); x.fillRect(cxp - s * 0.04, cyp, s * 0.08, s * 0.25); x.restore();
}
function kOpen(x, t) {
  const lt = t - B(20); bg(x, INK); x.save(); x.translate(0, 80); floorGrid(x, lt, false); x.restore();
  const op = oB(pr(t, B(22), B(22) + 0.35));
  for (let i = 0; i < 70 && t > B(22); i++) { const l = t - B(22), a = hash(i) * 6.283, d = (300 + hash(i + 9) * 900) * oC(clamp(l * 1.2)); x.fillStyle = i % 2 ? WHITE : LAV; x.globalAlpha = clamp(1 - l); x.fillRect(W * 0.3 + Math.cos(a) * d, H * 0.45 + Math.sin(a) * d, 6, 6); }
  x.globalAlpha = 1;
  ticks(x, W * 0.3, H * 0.45, 230, 90, 6, lt, LAV, 0.6);
  padlock(x, W * 0.3, H * 0.47, 210, op, op > 0.5 ? WHITE : LAV);
  word(x, '开源权重', W * 0.52, H * 0.38, ZH(900, 150), 150, { align: 'left', col: WHITE, reveal: i => oE(pr(t, B(20) + i * 0.05, B(20) + 0.3 + i * 0.05)) });
  word(x, 'OPEN WEIGHTS', W * 0.52, H * 0.38 + 120, U(900, 56), 56, { align: 'left', col: LAV, track: 4 });
  zlabel(x, '11 月 4 日前开放完整权重', W * 0.52, H * 0.38 + 220, pr(t, B(22), B(22) + 0.5), WHITE, 44, 700);
  label(x, `STATUS  ::  ${op > 0.5 ? 'UNLOCKED' : 'LOCKED'}  ::  T-11 DAYS`, W * 0.52 + 2, H * 0.38 + 270, 1, LAV, 16);
  return { fg: WHITE, tgt: { x: W * 0.3, y: H * 0.45, r: 260 }, dark: true };
}
const CUTS1 = [['3T', INK], ['1M', BLUE], ['OPEN', PAPER], ['PRO', INK], ['K3.1', BLUE], ['编程', INK], ['3D', PAPER], ['金融', BLUE]];
function cutWord(x, t, list, t0, step) {
  const i = clamp(Math.floor((t - t0) / step), 0, list.length - 1), [w, c] = list[i], lt = t - t0 - i * step, fg = c === PAPER ? BLUE : WHITE;
  bg(x, c); grid(x, 80, fg, 0.1, lt * 300);
  ticks(x, W / 2, H / 2, 440, 144, 8, lt * (i % 2 ? 2 : -2), fg, 0.6); dashedRing(x, W / 2, H / 2, 500, -lt * 3, fg, 0.4, 2, 30);
  const isZ = /[一-龥]/.test(w), sz = isZ ? 360 : w.length > 3 ? 300 : 420;
  word(x, w, W / 2, H / 2, isZ ? ZH(900, sz) : U(900, sz), sz, { col: fg, stroke: true, lw: 2, scale: 1.15 });
  word(x, w, W / 2, H / 2, isZ ? ZH(900, sz) : U(900, sz), sz, { col: fg, scale: lerp(1.15, 1, oE(lt / step)) });
  label(x, `${String(i + 1).padStart(2, '0')} / ${String(list.length).padStart(2, '0')}`, 110, 140, 1, fg, 18);
  return { fg, tgt: { x: W / 2, y: H / 2, r: 420 }, dark: c !== PAPER };
}
const kRecap1 = (x, t) => cutWord(x, t, CUTS1, B(24), BP / 2);

// ---------- verse 1: abilities ----------
const ABIL = [['编程', 'CODE'], ['3D 创作', '3D'], ['金融研究', 'FINANCE'], ['长程 Agent', 'AGENT']];
function kWhere(x, t) {
  const lt = t - B(28), ox = W * 0.7, oy = H * 0.52;
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 20);
  const rings = [180, 250, 320, 390];
  rings.forEach((r, i) => dashedRing(x, ox, oy, r * oE(pr(lt, i * 0.1, i * 0.1 + 0.6)), lt * 0.2 * (i % 2 ? 1 : -1), BLUE, 0.45, 1.2, 30 + i * 6, 0.5));
  ticks(x, ox, oy, 430, 120, 5, lt * 0.1, BLUE, 0.4);
  rosette(x, ox, oy, 10, 3, 6, 150, lt * 0.3, ioC(pr(lt, 0, 2)), BLUE, 1, 0.5);
  x.fillStyle = BLUE; x.beginPath(); x.arc(ox, oy, 92, 0, 7); x.fill(); word(x, 'K3.1', ox, oy - 12, U(900, 46), 46, { col: WHITE }); label(x, 'PRO', ox, oy + 40, 1, WHITE, 16, 'center');
  ABIL.forEach(([z, e], i) => {
    const a = i * Math.PI / 2 - 0.7 + lt * 0.2 * (i % 2 ? 1 : -1), r = rings[i], nx = ox + Math.cos(a) * r, ny = oy + Math.sin(a) * r, tb = B(30 + i);
    const lu = oE(pr(t, tb, tb + 0.3)); if (lu <= 0) return;
    x.save(); x.strokeStyle = BLUE; x.lineWidth = 2; x.beginPath(); x.moveTo(ox + Math.cos(a) * 95, oy + Math.sin(a) * 95); x.lineTo(ox + Math.cos(a) * lerp(95, r, lu), oy + Math.sin(a) * lerp(95, r, lu)); x.stroke(); x.restore();
    chip(x, nx - 20, ny - 30, z, oB(pr(t, tb + 0.1, tb + 0.4)), BLUE, PAPER, true, 26);
    label(x, e, nx, ny + 46, pr(t, tb + 0.2, tb + 0.5), BLUE, 13);
  });
  word(x, '强在哪？', 110, H * 0.38, ZH(900, 150), 150, { align: 'left', col: BLUE, reveal: i => oE(pr(t, B(28) + 0.05 + i * 0.08, B(28) + 0.35 + i * 0.08)) });
  word(x, "WHAT'S NEW", 112, H * 0.38 + 125, U(900, 60), 60, { align: 'left', col: BLUE, track: 4 });
  zlabel(x, '基于 K3 后训练：算力大幅加码', 112, H * 0.38 + 210, pr(t, B(29), B(29) + 0.6), BLUE, 32, 500);
  zlabel(x, '大规模强化学习 → 长程任务全面提升', 112, H * 0.38 + 260, pr(t, B(30), B(30) + 0.6), BLUE, 32, 500);
  return { fg: BLUE, tgt: { x: ox, y: oy, r: 200 } };
}
const WALK_CODE = ['$ kimi code  /model kimi-k3.1-pro', '> task: humanoid walking sim', '> before: falls within seconds', '> fix: 36 moment-arm errors', '> tune gait + RL loop ...', '[ OK ]  walks 11.2 s'];
function walker(x, cxp, gy, s, ph, col) {
  const hip = [cxp, gy - s * 1.0 + Math.abs(Math.sin(ph)) * s * 0.05], sh = [cxp, gy - s * 1.75], head = [cxp, gy - s * 2.05];
  x.save(); x.strokeStyle = col; x.lineWidth = s * 0.08; x.lineCap = 'round';
  const leg = (p, sgn) => { const th = Math.sin(p) * 0.5 * sgn, kn = Math.max(0, Math.sin(p + 1.4 * sgn)) * 0.7; const k = [hip[0] + Math.sin(th) * s * 0.5, hip[1] + Math.cos(th) * s * 0.5]; const f = [k[0] + Math.sin(th - kn) * s * 0.5, k[1] + Math.cos(th - kn) * s * 0.5]; x.beginPath(); x.moveTo(...hip); x.lineTo(...k); x.lineTo(...f); x.stroke(); };
  leg(ph, 1); leg(ph + Math.PI, 1);
  const arm = sg => { const th = -Math.sin(ph) * 0.45 * sg; x.beginPath(); x.moveTo(...sh); x.lineTo(sh[0] + Math.sin(th) * s * 0.4, sh[1] + Math.cos(th) * s * 0.4); x.lineTo(sh[0] + Math.sin(th + 0.4) * s * 0.75, sh[1] + Math.cos(th + 0.4) * s * 0.75); x.stroke(); };
  arm(1); arm(-1);
  x.beginPath(); x.moveTo(...hip); x.lineTo(...sh); x.stroke(); x.beginPath(); x.arc(head[0], head[1], s * 0.17, 0, 7); x.stroke(); x.restore();
}
function kCode(x, t) {
  const lt = t - B(36);
  bg(x, INK); grid(x, 60, BLUE, 0.25, lt * 50);
  label(x, '01 / CODE  ::  编程', 110, H * 0.2, 1, LAV, 18);
  word(x, '长程编程', 110, H * 0.32, ZH(900, 120), 120, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.06, 0.3 + i * 0.06)) });
  let px = 110; ['Unity', 'Unreal', 'Godot', 'Three.js'].forEach((e, i) => { const w = chip(x, px, H * 0.42, e, oB(pr(t, B(37 + i), B(37 + i) + 0.3)), WHITE, INK, i === 3, 26); px += (w || 150) + 16; });
  label(x, 'TERMINAL-BENCH 4.0', 112, H * 0.62, pr(t, B(38), B(38) + 0.3), LAV, 18);
  if (t > B(38)) bigNum(x, `${cnt(65.7, pr(t, B(38), B(40)))}%`, 106, H * 0.73, 150, WHITE);
  zlabel(x, '官方数据 · AA 实测 67%，为全部模型最高', 112, H * 0.83, pr(t, B(40), B(40) + 0.5), LAV, 22, 500);
  termPanel(x, W * 0.5, H * 0.16, 840, 300, WALK_CODE, lt, 'kimi code  —  agent', BP / 1.5);
  const PX = W * 0.5, PY = H * 0.16 + 330, PW = 840, PH = 300;
  x.save(); x.strokeStyle = LAV; x.lineWidth = 1.5; rr(x, PX, PY, PW, PH, 14); x.stroke(); x.beginPath(); x.rect(PX, PY, PW, PH); x.clip();
  const ok = lt > 5 * BP / 1.5, gy = PY + PH - 50;
  x.fillStyle = LAV; x.globalAlpha = 0.5; x.fillRect(PX, gy, PW, 2); x.globalAlpha = 1;
  for (let k = 0; k < 20; k++) { const tx = PX + ((k * 60 - lt * (ok ? 160 : 0)) % PW + PW) % PW; x.fillStyle = LAV; x.fillRect(tx, gy + 8, 2, 8); }
  if (ok) walker(x, PX + PW * 0.45, gy, 100, lt * 7, WHITE);
  else { x.save(); x.translate(PX + PW * 0.45, gy); x.rotate(Math.min(1.4, (lt % 1.2) * 2)); walker(x, 0, 0, 100, 0, LAV); x.restore(); }
  label(x, ok ? `SIM  ::  STABLE  ${Math.min(11.2, (lt - 5 * BP / 1.5) * 4).toFixed(1)} s` : 'SIM  ::  FALL', PX + 24, PY + 36, 1, ok ? WHITE : LAV, 15);
  x.restore();
  return { fg: WHITE, tgt: { x: PX + PW * 0.45, y: gy - 100, r: 150 }, dark: true };
}
function kThreeD(x, t) {
  const lt = t - B(44), cxp = W * 0.68, cyp = H * 0.54;
  bg(x, INK); grid(x, 60, BLUE, 0.2);
  const sl = lerp(1.1, -1.1, ioC(pr(t, B(45), B(51)))), R = 280, ry = lt * 0.6, f = 1100;
  const P = (a, b) => { let p = [Math.cos(b) * Math.cos(a), Math.sin(b), Math.cos(b) * Math.sin(a)]; const y = p[1]; p = rotX(rotY(p, ry), 0.35); return { q: proj([p[0] * R, p[1] * R, p[2] * R + 1200], f, cxp, cyp), y, z: p[2] }; };
  const seg = (A, Bq) => { const built = A.y > sl && Bq.y > sl; x.strokeStyle = built ? WHITE : LAV; x.globalAlpha = built ? 0.9 : 0.18; x.lineWidth = built ? 1.6 : 1; x.beginPath(); x.moveTo(A.q[0], A.q[1]); x.lineTo(Bq.q[0], Bq.q[1]); x.stroke(); };
  for (let i = 1; i < 12; i++) { const b = -Math.PI / 2 + i * Math.PI / 12; let prv = null; for (let k = 0; k <= 48; k++) { const c = P(k / 48 * 6.283, b); if (prv) seg(prv, c); prv = c; } }
  for (let k = 0; k < 16; k++) { let prv = null; for (let i = 0; i <= 24; i++) { const c = P(k / 16 * 6.283, -Math.PI / 2 + i * Math.PI / 24); if (prv) seg(prv, c); prv = c; } }
  x.globalAlpha = 1;
  const rs = Math.sqrt(Math.max(0, 1 - sl * sl)); x.save(); x.strokeStyle = BLUE; x.lineWidth = 3; x.beginPath();
  for (let k = 0; k <= 60; k++) { let p = [Math.cos(k / 60 * 6.283) * rs * 1.25, sl, Math.sin(k / 60 * 6.283) * rs * 1.25]; p = rotX(rotY(p, ry), 0.35); const q = proj([p[0] * R, p[1] * R, p[2] * R + 1200], f, cxp, cyp); k ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke(); x.restore();
  label(x, `LAYER ${Math.floor((1.1 - sl) / 2.2 * 240)} / 240`, cxp + 330, cyp - sl * R * 0.9, 1, WHITE, 14);
  label(x, '02 / 3D  ::  3D 创作', 110, H * 0.2, 1, LAV, 18);
  word(x, '一句话，建模', 110, H * 0.32, ZH(900, 110), 110, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.05, 0.3 + i * 0.05)) });
  let px = 110; ['文字', '草图', '参考图'].forEach((e, i) => { const w = chip(x, px, H * 0.42, e, oB(pr(t, B(45 + i), B(45 + i) + 0.3)), WHITE, INK, false, 28); px += (w || 120) + 14; });
  chip(x, px + 30, H * 0.42, '→ 3D 模型', oB(pr(t, B(48), B(48) + 0.3)), WHITE, INK, true, 28);
  zlabel(x, '直接写脚本操控 Blender / CAD', 112, H * 0.62, pr(t, B(48), B(48) + 0.5), WHITE, 34, 700);
  zlabel(x, '3D Make 已上线 · 可导出 3D 打印', 112, H * 0.69, pr(t, B(49), B(49) + 0.5), LAV, 30, 500);
  return { fg: WHITE, tgt: { x: cxp, y: cyp, r: 320 }, dark: true };
}
function kFinance(x, t) {
  const lt = t - B(52);
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 30);
  x.save(); x.strokeStyle = BLUE; x.globalAlpha = 0.25; x.lineWidth = 2; x.beginPath();
  for (let i = 0; i <= 80; i++) { const px = i / 80 * W, py = H * 0.85 - (Math.sin(i * 0.3 + lt) * 30 + i * 3 + hash(i) * 40); i ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); x.restore();
  label(x, '03 / FINANCE  ::  金融研究', 110, H * 0.2, 1, BLUE, 18);
  word(x, '金融全流程', 110, H * 0.32, ZH(900, 110), 110, { align: 'left', col: BLUE, reveal: i => oE(pr(lt, i * 0.05, 0.3 + i * 0.05)) });
  let px = 110; ['检索', '交叉核对', '建模', '盈利分析'].forEach((e, i) => { const w = chip(x, px, H * 0.42, e, oB(pr(t, B(53 + i), B(53 + i) + 0.3)), BLUE, PAPER, i === Math.min(3, Math.floor((t - B(53)) / BP)), 26); px += (w || 120) + 12; if (i < 3) label(x, '→', px - 6, H * 0.42 + 36, 1, BLUE, 18, 'center'); });
  zlabel(x, 'OfficeQA Pro v2：64.4（官方称 SOTA）', 112, H * 0.62, pr(t, B(56), B(56) + 0.5), BLUE, 30, 700);
  const X = W * 0.56, Y = H * 0.24, Wd = 720;
  zlabel(x, '幻觉率', X, Y, 1, BLUE, 56, 900);
  label(x, 'KIMI HALLU BENCH HARD  ::  WITH TOOLS', X + 190, Y - 8, 1, BLUE, 14);
  [['K3', 23.4, LAV], ['K3.1 Pro', 8.3, BLUE]].forEach(([n, v, c], i) => {
    const y = Y + 90 + i * 150, u = oE(pr(t, B(54 + i * 1.5), B(54 + i * 1.5) + 0.5));
    label(x, n, X, y - 10, u, BLUE, 18);
    x.fillStyle = c; x.fillRect(X, y, Wd * (v / 25) * u, 70);
    if (u > 0) bigNum(x, `${cnt(v, u)}%`, X + Wd * (v / 25) * u + 24, y + 36, 64, BLUE);
  });
  const du = oB(pr(t, B(57), B(57) + 0.35));
  if (du > 0) { x.save(); x.translate(X + 560, Y + 420); x.scale(du, du); x.fillStyle = BLUE; rr(x, -130, -50, 260, 100, 50); x.fill(); x.font = U(900, 52); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('-65%', 0, 20); x.restore(); }
  source(x, '数据来源：Kimi 官方博客（厂商自测）', BLUE);
  return { fg: BLUE, tgt: { x: X + 300, y: Y + 200, r: 300 } };
}
const AG = [['金融建模', 50.4, 57.6, '+7.2'], ['金融研究', 58.8, 70.4, '+11.6'], ['商业运营', 8.9, 37, '×4.2']];
function kAgent(x, t) {
  const lt = t - B(60);
  bg(x, INK); grid(x, 60, BLUE, 0.2, lt * 40);
  label(x, '04 / AGENT  ::  长程任务', 110, H * 0.2, 1, LAV, 18);
  word(x, '比 K3 强多少？', 110, H * 0.32, ZH(900, 100), 100, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.04, 0.3 + i * 0.04)) });
  const base = H * 0.82, X0 = W * 0.12, gw = 480, mh = 380;
  x.fillStyle = LAV; x.globalAlpha = 0.5; x.fillRect(X0 - 20, base, W * 0.78, 2); x.globalAlpha = 1;
  AG.forEach(([n, a, b, d], i) => {
    const gx0 = X0 + i * (gw + 80), u1 = oE(pr(t, B(61 + i), B(61 + i) + 0.4)), u2 = oE(pr(t, B(61 + i) + 0.15, B(61 + i) + 0.6));
    x.fillStyle = LAV; x.globalAlpha = 0.55; x.fillRect(gx0, base - mh * a / 75 * u1, 180, mh * a / 75 * u1); x.globalAlpha = 1;
    x.fillStyle = BLUE; x.fillRect(gx0 + 200, base - mh * b / 75 * u2, 180, mh * b / 75 * u2);
    if (u1 > 0) label(x, `K3 ${cnt(a, u1)}`, gx0 + 90, base - mh * a / 75 * u1 - 14, u1, LAV, 16, 'center');
    if (u2 > 0) label(x, `K3.1 ${cnt(b, u2)}`, gx0 + 290, base - mh * b / 75 * u2 - 14, u2, WHITE, 16, 'center');
    zlabel(x, n, gx0 + 190, base + 50, u1, WHITE, 30, 700, 'center');
    if (u2 > 0.5) { const s = oB(pr(t, B(61 + i) + 0.4, B(61 + i) + 0.7)); x.save(); x.translate(gx0 + 390, base - mh * b / 75 - 60); x.scale(s, s); x.font = U(900, 44); x.fillStyle = WHITE; x.fillText(d, 0, 0); x.restore(); }
  });
  source(x, '数据来源：Kimi 官方博客（内部评测）', LAV);
  return { fg: WHITE, tgt: { x: X0 + 2 * (gw + 80) + 290, y: base - 200, r: 160 }, dark: true };
}
// ---------- chorus 2: data ----------
function kPause(x, t) {
  bg(x, '#000'); x.font = ZH(500, 34); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('数据说话', W / 2, H / 2 + 12); x.textAlign = 'left';
  if (Math.floor(t * 8) % 2) x.fillRect(W / 2 + 80, H / 2 - 18, 14, 34);
  return { fg: WHITE, nohud: true };
}
function barRace(x, t, t0, title, rows, max, unit, note, dp = 1) {
  const lt = t - t0;
  bg(x, INK); rays(x, lt, 0.25); grid(x, 60, BLUE, 0.15, lt * 60);
  word(x, title, 110, H * 0.2, /[\u4e00-\u9fa5]/.test(title) ? ZH(900, 76) : U(900, 72), 72, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.015, 0.25 + i * 0.015)) });
  const X = 520, Wd = W - X - 300;
  rows.forEach(([n, v, hl], i) => {
    const y = H * 0.36 + i * 150, u = oE(pr(t, t0 + i * BP * 0.5, t0 + i * BP * 0.5 + 0.6));
    if (hl) { x.fillStyle = 'rgba(38,38,230,0.25)'; x.fillRect(80, y - 20, W - 160, 130); }
    word(x, n, 110, y + 45, n.match(/[一-龥]/) ? ZH(900, 40) : U(hl ? 900 : 600, 34), 40, { align: 'left', col: hl ? WHITE : LAV });
    x.fillStyle = hl ? WHITE : LAV; x.globalAlpha = hl ? 1 : 0.6; x.fillRect(X, y + 10, Wd * v / max * u, 70); x.globalAlpha = 1;
    if (u > 0) bigNum(x, `${cnt(v, u, dp)}${unit}`, X + Wd * v / max * u + 24, y + 45, 60, hl ? WHITE : LAV);
  });
  source(x, note, LAV);
}
function kTB(x, t) {
  barRace(x, t, B(69), 'Terminal-Bench 4.0', [['Claude Opus 5.5', 66.4, false], ['Kimi K3.1 Pro', 65.7, true], ['GPT-6 Astra', 58.2, false]], 75, '%', '数据来源：Kimi 官方博客 · 厂商自测（AA 实测 K3.1 Pro 为 67%）');
  return { fg: WHITE, tgt: { x: 300, y: H * 0.36 + 195, r: 230 }, dark: true };
}
function kAA(x, t) {
  barRace(x, t, B(73), 'AA 智能指数', [['Claude Opus 5.5', 58, false], ['Claude Sonnet 5.5', 56, false], ['Muse Wonder Full', 56, false], ['Kimi K3.1 Pro', 55, true]], 70, '', '数据来源：Artificial Analysis Intelligence Index', 0);
  const u = oB(pr(t, B(75), B(75) + 0.35));
  if (u > 0) { x.save(); x.translate(W - 250, H * 0.2); x.scale(u, u); x.fillStyle = BLUE; rr(x, -170, -70, 340, 140, 20); x.fill(); x.font = ZH(900, 72); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('全球第 4', 0, 26); x.restore(); }
  zlabel(x, '开源 vs 闭源差距：12 分 → 3 分', W - 110, H * 0.2 + 120, pr(t, B(76), B(76) + 0.4), WHITE, 30, 700, 'right');
  return { fg: WHITE, tgt: { x: W - 250, y: H * 0.2, r: 190 }, dark: true };
}
function kPrice(x, t) {
  const lt = t - B(77); bg(x, BLUE); grid(x, 60, WHITE, 0.1, lt * 80);
  word(x, '价格', 110, H * 0.18, ZH(900, 80), 80, { align: 'left', col: WHITE });
  label(x, 'USD / 1M TOKENS', 300, H * 0.18 + 10, 1, WHITE, 18);
  [['输入', '$2'], ['输出', '$10'], ['缓存命中', '$0.20']].forEach(([n, v], i) => {
    const u = oB(pr(t, B(77 + i), B(77 + i) + 0.3)); if (u <= 0) return;
    const X = 110 + i * 370, Y = H * 0.32;
    x.save(); x.translate(X + 170, Y + 160); x.scale(u, u); x.translate(-X - 170, -Y - 160);
    rr(x, X, Y, 340, 320, 18); x.fillStyle = INK; x.fill(); x.strokeStyle = WHITE; x.lineWidth = 2; x.stroke();
    x.font = ZH(700, 34); x.fillStyle = LAV; x.fillText(n, X + 30, Y + 60);
    bigNum(x, v, X + 30, Y + 190, v.length > 4 ? 82 : 100, WHITE); x.restore();
  });
  const du = oB(pr(t, B(80), B(80) + 0.3));
  if (du > 0) { x.save(); x.translate(W - 290, H * 0.52); x.scale(du, du); x.rotate(-0.08); bigNum(x, '-33%', 0, 0, 150, WHITE, 'center'); x.font = ZH(900, 44); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('比 K3 全线下调', 0, 140); x.restore(); }
  source(x, '数据来源：aisidaily 引第一方定价', WHITE);
  return { fg: WHITE, tgt: { x: W - 300, y: H * 0.55, r: 230 }, dark: true };
}
function kSpeed(x, t) {
  const lt = t - B(81);
  bg(x, INK);
  const travel = lt * 3200; x.strokeStyle = WHITE; x.lineWidth = 2;
  for (const s of STARS) { const z = ((s[2] - travel) % 4000 + 4000) % 4000 + 30, p1 = proj([s[0], s[1], z], 800), p2 = proj([s[0], s[1], z + 500], 800); x.globalAlpha = clamp(1 - z / 4000); x.beginPath(); x.moveTo(p1[0], p1[1]); x.lineTo(p2[0], p2[1]); x.stroke(); }
  x.globalAlpha = 1;
  const gx0 = W / 2, gy0 = H * 0.62, R = 330, a0 = Math.PI * 0.8, a1 = Math.PI * 2.2, v = oE(pr(t, B(81), B(83))) * (1 + 0.05 * Math.sin(lt * 30)), val = lerp(0, 3, clamp(v));
  x.fillStyle = 'rgba(7,7,12,0.8)'; x.beginPath(); x.arc(gx0, gy0, R + 20, 0, 7); x.fill();
  x.strokeStyle = LAV; x.lineWidth = 4; x.beginPath(); x.arc(gx0, gy0, R, a0, a1); x.stroke();
  x.strokeStyle = BLUE; x.lineWidth = 16; x.beginPath(); x.arc(gx0, gy0, R - 20, a0, a0 + (a1 - a0) * val / 3); x.stroke();
  for (let i = 0; i <= 30; i++) { const a = a0 + (a1 - a0) * i / 30, l = i % 10 ? 14 : 30; x.strokeStyle = WHITE; x.lineWidth = 2; x.beginPath(); x.moveTo(gx0 + Math.cos(a) * (R - 40), gy0 + Math.sin(a) * (R - 40)); x.lineTo(gx0 + Math.cos(a) * (R - 40 - l), gy0 + Math.sin(a) * (R - 40 - l)); x.stroke(); if (i % 10 === 0) label(x, `${i / 10}×`, gx0 + Math.cos(a) * (R - 100), gy0 + Math.sin(a) * (R - 100) + 6, 1, WHITE, 18, 'center'); }
  const na = a0 + (a1 - a0) * val / 3; x.strokeStyle = WHITE; x.lineWidth = 6; x.beginPath(); x.moveTo(gx0, gy0); x.lineTo(gx0 + Math.cos(na) * (R - 60), gy0 + Math.sin(na) * (R - 60)); x.stroke();
  bigNum(x, `${val.toFixed(1)}×`, gx0, gy0 + 150, 90, WHITE, 'center');
  word(x, 'K3.1 Pro Highspeed', W / 2, H * 0.14, U(900, 70), 70, { col: WHITE });
  zlabel(x, '速度是 Pro 的 2–3 倍', W / 2, H * 0.14 + 90, pr(t, B(82), B(82) + 0.4), LAV, 40, 700, 'center');
  return { fg: WHITE, tgt: { x: gx0, y: gy0, r: 360 }, dark: true };
}
function kGap(x, t) {
  const lt = t - B(85), inv = t >= B(88) && Math.floor((t - B(88)) / (BP / 4)) % 2 === 1, bgc = inv ? WHITE : INK, col = inv ? INK : WHITE;
  bg(x, bgc);
  x.save(); x.translate(W / 2, H / 2); x.transform(1, -0.1, 0.16, 1, 0, 0); x.scale(1.15, 1.15); x.translate(-W / 2, -H / 2);
  for (let j = -1; j < 11; j++) { const yy = H / 2 + (j - 4.5) * 122, dir = j % 2 ? 1 : -1, txt = j % 2 ? 'OPEN  ×  CLOSED  ×  ' : '开源  追平  闭源  '; x.font = j % 2 ? COMBO_F[j % 5] : ZH(900, 100); const unit = x.measureText(txt).width; let px = (((dir * lt * (800 + hash(j + 3) * 1200) + hash(j) * unit) % unit) + unit) % unit - unit * 2; x.fillStyle = col; x.globalAlpha = 0.4; for (; px < W + unit; px += unit) x.fillText(txt, px, yy + 40); x.globalAlpha = 1; }
  x.restore();
  const ph = oE(pr(lt, 0, 0.25)); x.fillStyle = INK; x.fillRect(0, H / 2 - 170 * ph, W, 340 * ph); x.fillStyle = BLUE; x.fillRect(0, H / 2 - 170 * ph, W, 4); x.fillRect(0, H / 2 + 170 * ph - 4, W, 4);
  if (t < B(87)) word(x, '国产开源', W / 2, H / 2 - 10, ZH(900, 170), 170, { col: WHITE, reveal: i => oE(pr(t, B(85) + 0.05 + i * 0.05, B(85) + 0.3 + i * 0.05)) });
  else { const str = '追到了闭源身后', font = ZH(900, 160), { ws, total } = layout(x, str, font, 0); x.fillStyle = BLUE; x.fillRect(W / 2 - total / 2 - 14, H / 2 - 100, (ws[0] + ws[1] + ws[2] + 28) * oE(pr(t, B(87), B(87) + 0.2)), 180); word(x, str, W / 2, H / 2 - 10, font, 160, { col: WHITE, reveal: i => oE(pr(t, B(87) + i * 0.04, B(87) + 0.25 + i * 0.04)) }); }
  label(x, 'THE GAP  ::  12 → 3 PTS  (AA INDEX)', W / 2, H / 2 + 135, 1, LAV, 22, 'center');
  return { fg: col, tgt: { x: W / 2, y: H / 2, r: 600 }, dark: !inv };
}
const CUTS2 = [['3T', BLUE], ['1M', INK], ['65.7%', PAPER], ['55', BLUE], ['-33%', INK], ['3×', BLUE]];
const kRecap2 = (x, t) => cutWord(x, t, CUTS2, B(89), BP / 2);
// ---------- outro verse ----------
function kAccess(x, t) {
  const lt = t - B(92);
  bg(x, INK); x.save(); x.translate(0, 120); floorGrid(x, lt, false, 600); x.restore();
  word(x, '在哪用？', 110, H * 0.2, ZH(900, 110), 110, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.06, 0.3 + i * 0.06)) });
  label(x, 'WHERE TO USE  ::  已全量上线', 114, H * 0.2 + 80, pr(lt, 0.2, 0.5), LAV, 18);
  const cards = [['Kimi.ai', '网页端'], ['Kimi App', '手机端'], ['Kimi Work', '桌面 3.1.0+'], ['Kimi Code', '/model 切换'], ['Kimi API', '两个模型 ID']];
  const cw = 316, g = 22, x0 = W / 2 - (5 * cw + 4 * g) / 2, y0 = H * 0.38;
  cards.forEach(([n, d], i) => {
    const u = oB(pr(t, B(93 + i * 0.5), B(93 + i * 0.5) + 0.3)); if (u <= 0) return; const X = x0 + i * (cw + g);
    x.save(); x.translate(X + cw / 2, y0 + 110); x.scale(u, u); x.translate(-X - cw / 2, -y0 - 110);
    rr(x, X, y0, cw, 220, 16); x.fillStyle = i === 4 ? BLUE : 'rgba(182,178,246,0.07)'; x.fill(); x.strokeStyle = i === 4 ? WHITE : LAV; x.lineWidth = 1.5; x.stroke();
    x.font = U(900, 34); x.fillStyle = WHITE; x.fillText(n, X + 24, y0 + 80); x.font = ZH(500, 28); x.fillStyle = i === 4 ? WHITE : LAV; x.fillText(d, X + 24, y0 + 140);
    label(x, `0${i + 1}`, X + cw - 24, y0 + 190, 1, i === 4 ? WHITE : LAV, 14, 'right'); x.restore();
  });
  termPanel(x, W / 2 - 560, H * 0.66, 1120, 210, ['$ curl api.moonshot.cn  ...', 'model: "kimi-k3.1-pro"', 'model: "kimi-k3.1-pro-highspeed"'], t - B(96), 'kimi api', BP);
  zlabel(x, '* 企业版需管理员手动开启', W - 110, H * 0.66 + 240, pr(t, B(97), B(97) + 0.4), LAV, 18, 500, 'right');
  return { fg: WHITE, tgt: { x: x0 + 4 * (cw + g) + cw / 2, y: y0 + 110, r: 190 }, dark: true };
}
function kWeights(x, t) {
  const lt = t - B(100);
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28, -lt * 20);
  const flip = pr(t, B(102), B(102) + 0.35), cxp = W * 0.3, cyp = H * 0.5;
  x.save(); x.translate(cxp, cyp); x.scale(1, Math.max(0.02, Math.abs(Math.cos(flip * Math.PI)))); rr(x, -300, -200, 600, 400, 24); x.fillStyle = BLUE; x.fill();
  x.fillStyle = PAPER; x.fillRect(-300, -6, 600, 6); bigNum(x, flip < 0.5 ? '10.24' : '11.04', 0, -10, 170, WHITE, 'center'); x.restore();
  label(x, flip < 0.5 ? 'RELEASE' : 'WEIGHTS', cxp, cyp + 250, 1, BLUE, 22, 'center');
  ticks(x, cxp, cyp, 380, 120, 6, lt * 0.3, BLUE, 0.4);
  word(x, '11 月 4 日前', W * 0.56, H * 0.36, ZH(900, 120), 120, { align: 'left', col: BLUE, reveal: i => oE(pr(t, B(100) + i * 0.05, B(100) + 0.3 + i * 0.05)) });
  word(x, '开放完整权重', W * 0.56, H * 0.36 + 140, ZH(900, 120), 120, { align: 'left', col: BLUE, reveal: i => oE(pr(t, B(101) + i * 0.05, B(101) + 0.3 + i * 0.05)) });
  zlabel(x, '开放后将成为 AA 指数最高的开源权重模型', W * 0.56, H * 0.36 + 260, pr(t, B(103), B(103) + 0.5), BLUE, 30, 700);
  label(x, `COUNTDOWN  ::  T-${String(11 - Math.min(11, Math.floor(pr(t, B(102), B(106)) * 11))).padStart(2, '0')} DAYS`, W * 0.56, H * 0.36 + 310, pr(t, B(103), B(103) + 0.4), BLUE, 18);
  return { fg: BLUE, tgt: { x: cxp, y: cyp, r: 320 } };
}
function kTake(x, t) {
  const lt = t - B(108);
  bg(x, INK);
  gx.setTransform(1, 0, 0, 1, 0, 0); gx.fillStyle = '#000'; gx.fillRect(0, 0, W / 2, H / 2);
  rosette(gx, W * 0.37, H / 4, 11, 4, 7, 220, lt * 0.4, 1, BLUE, 2, 1); x.save(); x.globalCompositeOperation = 'lighter'; x.filter = 'blur(12px)'; x.drawImage(G, 0, 0, W, H); x.filter = 'none'; x.restore();
  rosette(x, W * 0.74, H / 2, 11, 4, 7, 440, lt * 0.4, 1, BLUE, 1.6, 0.9); rosette(x, W * 0.74, H / 2, 11, 4, 7, 360, -lt * 0.5, 1, LAV, 1, 0.7);
  mark(x, W * 0.74, H / 2, 130, t, WHITE, 1, { disc: INK });
  word(x, 'KIRO 怎么看', 110, H * 0.22, ZH(900, 96), 96, { align: 'left', col: WHITE, reveal: i => oE(pr(lt, i * 0.05, 0.3 + i * 0.05)) });
  ['开源阵营的天花板，又被抬高了', '长程任务 + 更便宜 = 真能干活', '值不值？实测见分晓'].forEach((s, i) => {
    const tb = B(109 + i * 2), u = pr(t, tb, tb + 0.4), y = H * 0.42 + i * 120;
    if (u <= 0) return; x.fillStyle = i === 2 ? BLUE : 'rgba(182,178,246,0.08)'; x.fillRect(110, y - 62, 860 * oE(u), 92);
    zlabel(x, s, 140, y + 2, u, WHITE, 46, i === 2 ? 900 : 700);
  });
  return { fg: WHITE, tgt: { x: W * 0.74, y: H / 2, r: 180 }, dark: true };
}
function kEnd(x, t) {
  const t0 = B(116), lt = t - t0;
  if (t >= 60.2) {
    bg(x, INK); const a = 1 - pr(t, 60.9, 61.5);
    x.globalAlpha = a; mark(x, W / 2, H / 2 - 40, 38, t, WHITE, 1);
    x.font = MONO(20); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('K I R O', W / 2, H / 2 + 46); x.font = ZH(500, 18); x.fillText('AI 热点 · 第一时间实测', W / 2, H / 2 + 80); x.textAlign = 'left'; x.globalAlpha = 1;
    return { fg: WHITE, nohud: true };
  }
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.25);
  const mx0 = W * 0.27, gA = pr(lt, 0.1, 0.5) * (1 - pr(lt, 2.0, 2.6));
  rosette(x, mx0, H / 2, 8, 3, 5, 330, lt * 0.15, oC(pr(lt, 0, 1.5)), BLUE, 1, 0.3);
  x.save(); x.strokeStyle = BLUE; x.lineWidth = 1; x.globalAlpha = 0.6 * gA; x.setLineDash([4, 6]);
  for (const k of [1.25, 1.618, 2.0]) { x.beginPath(); x.arc(mx0, H / 2, 165 * k * oE(pr(lt, 0, 0.6)), 0, 7); x.stroke(); }
  x.beginPath(); x.moveTo(mx0, 0); x.lineTo(mx0, H); x.moveTo(0, H / 2); x.lineTo(W, H / 2); x.stroke(); x.restore();
  mark(x, mx0, H / 2, 165, t, BLUE, pr(lt, 0, 0.6), { disc: PAPER });
  const pos = word(x, 'KIRO', W * 0.41, H / 2 - 70, U(900, 220), 220, { align: 'left', col: BLUE, track: lerp(4, 22, oC(pr(lt, 0, 5))), reveal: i => oE(pr(lt, 0.08 + i * 0.08, 0.45 + i * 0.08)) });
  const ww = pos[3].x + pos[3].w - pos[0].x;
  x.fillStyle = BLUE; x.fillRect(W * 0.41, H / 2 + 50, ww * oE(pr(lt, 0.4, 0.9)), 3);
  zlabel(x, '会用 AI 把事做完的人', W * 0.41, H / 2 + 120, pr(lt, 0.5, 1.0), BLUE, 52, 900);
  const cu = oB(pr(lt, 1.0, 1.35));
  if (cu > 0) { const cx0 = W * 0.41, cy0 = H / 2 + 170, s = 1 + 0.05 * beatPulse(t, 6); x.save(); x.translate(cx0 + 150, cy0 + 36); x.scale(cu * s, cu * s); x.translate(-cx0 - 150, -cy0 - 36); rr(x, cx0, cy0, 300, 72, 36); x.fillStyle = BLUE; x.fill(); x.font = ZH(900, 32); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('＋ 关注 KIRO', cx0 + 150, cy0 + 48); x.restore(); }
  zlabel(x, '第一时间实测 Kimi K3.1 Pro', W * 0.41 + 330, H / 2 + 216, pr(lt, 1.3, 1.8), BLUE, 26, 700);
  return { fg: BLUE, tgt: gA > 0.05 ? { x: mx0, y: H / 2, r: 210 } : null };
}

// ---------- timeline ----------
const KS = [[0, B(4), kIntro, 'BREAKING'], [B(4), B(8), kImpact, '01 — 来了'], [B(8), B(12), kTitle, '01 — K3.1 PRO'], [B(12), B(16), kParams, '01 — 3T'], [B(16), B(20), kContext, '01 — 1M CONTEXT'], [B(20), B(24), kOpen, '01 — OPEN WEIGHTS'], [B(24), B(28), kRecap1, '01 — RECAP'],
  [B(28), B(36), kWhere, '02 — 能力'], [B(36), B(44), kCode, '02 — CODE'], [B(44), B(52), kThreeD, '02 — 3D'], [B(52), B(60), kFinance, '02 — FINANCE'], [B(60), B(68), kAgent, '02 — AGENT'],
  [B(68), B(69), kPause, ''], [B(69), B(73), kTB, '03 — TERMINAL-BENCH'], [B(73), B(77), kAA, '03 — AA INDEX'], [B(77), B(81), kPrice, '03 — PRICE'], [B(81), B(85), kSpeed, '03 — HIGHSPEED'], [B(85), B(89), kGap, '03 — GAP'], [B(89), B(92), kRecap2, '03 — RECAP'],
  [B(92), B(100), kAccess, '04 — ACCESS'], [B(100), B(108), kWeights, '04 — WEIGHTS'], [B(108), B(116), kTake, '04 — TAKE'], [B(116), 99, kEnd, 'KIRO']];
const KSHUT = new Map([[B(8), INK], [B(12), BLUE], [B(16), LAV], [B(20), BLUE], [B(28), INK], [B(36), BLUE], [B(44), LAV], [B(52), INK], [B(60), BLUE], [B(73), BLUE], [B(77), INK], [B(81), BLUE], [B(85), LAV], [B(92), BLUE], [B(100), INK], [B(108), BLUE], [B(116), BLUE]]);
const isDrop = t => { const b = curBeat(t); return (b >= 4 && b < 28) || (b >= 69 && b < 92); };
const KH = [];
for (let k = 0; k < 132; k++) { const d = (k >= 4 && k < 28) || (k >= 69 && k < 92); if (k !== 68) KH.push([B(k), d ? 1 : 0.32]); }
for (let i = 1; i < 8; i += 2) KH.push([B(24) + i * BP / 2, 0.9]);
for (let i = 1; i < 6; i += 2) KH.push([B(89) + i * BP / 2, 0.9]);
KH.push([60.2, 0.8]);
const khit = t => KH.reduce((m, [ht, s]) => Math.max(m, s * dec(t, ht, 13)), 0);
const KCH = [['01', 'NEWS', '发布', B(4), B(28)], ['02', 'ABILITY', '能力', B(28), B(68)], ['03', 'DATA', '数据', B(68), B(92)], ['04', 'ACCESS', '上手', B(92), B(116)]];
function kChapters(x, t, fg) {
  if (t < B(4) || t >= B(116)) return;
  const sw = 190, g = 14, x0 = W / 2 - (4 * sw + 3 * g) / 2, y = 84;
  x.save(); x.fillStyle = fg;
  KCH.forEach(([n, e, z, a, b], i) => { const p = pr(t, a, b), on = t >= a && t < b, px = x0 + i * (sw + g); x.globalAlpha = on ? 1 : 0.4; x.font = MONO(12); x.fillText(`${n} ${e}`, px, y); x.font = ZH(on ? 900 : 500, 13); x.fillText(z, px + 92, y); x.globalAlpha = 0.25; x.fillRect(px, y + 9, sw, 2); x.globalAlpha = on ? 1 : 0.6; x.fillRect(px, y + 9, sw * p, 2); });
  x.restore();
}
function watermark(x, t, fg) {
  x.save(); mark(x, W - 66, 66, 22, t, fg, 1); x.font = U(900, 24); x.fillStyle = fg; x.textAlign = 'right'; x.fillText('KIRO', W - 100, 75); x.restore();
}
function drawScene(t) {
  NOW = t;
  sx.setTransform(1, 0, 0, 1, 0, 0); sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over'; sx.filter = 'none';
  const sc = KS.find(s => t >= s[0] && t < s[1]) || KS[KS.length - 1];
  sx.save(); const r = sc[2](sx, t); sx.restore();
  sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over';
  if (KSHUT.has(sc[0])) shutter(sx, t - sc[0], KSHUT.get(sc[0]));
  let fl = Math.max(dec(t, B(4), 9), dec(t, B(69), 9));
  if (t >= B(3.75) && t < B(4)) fl = Math.max(fl, Math.pow(pr(t, B(3.75), B(4)), 4));
  if (fl > 0.01) { sx.fillStyle = WHITE; sx.globalAlpha = fl; sx.fillRect(0, 0, W, H); sx.globalAlpha = 1; }
  if (!r.nohud) { tech(sx, t, r.fg, r.tgt, sc[3], r.dark); kChapters(sx, t, r.fg); }
  watermark(sx, t, r.fg || WHITE);
}
const SAMPLES = Number(process.env.SAMPLES || 3), SHUTTER = 0.5 / 60;
function frame(t, fi) {
  for (let s = 0; s < SAMPLES; s++) { const ts = Math.max(0, t - (SAMPLES > 1 ? (s / (SAMPLES - 1)) * SHUTTER : 0)); drawScene(ts); ax.globalCompositeOperation = 'source-over'; ax.globalAlpha = 1 / (s + 1); ax.drawImage(S, 0, 0); }
  ax.globalAlpha = 1;
  const h = khit(t), inDrop = isDrop(t), shake = inDrop ? h : h * 0.3;
  const ox = (hash(fi * 1.7) - 0.5) * 30 * shake, oy = (hash(fi * 2.3 + 5) - 0.5) * 30 * shake, zs = 1 + 0.035 * shake + (inDrop ? 0.012 : 0), d = 1.5 + h * (inDrop ? 14 : 7);
  const place = (ctx, src, dx) => { ctx.save(); ctx.translate(W / 2 + ox + dx, H / 2 + oy); ctx.scale(zs, zs); ctx.drawImage(src, -W / 2, -H / 2); ctx.restore(); };
  t1.globalCompositeOperation = 'source-over'; t1.drawImage(A, 0, 0); t1.globalCompositeOperation = 'multiply'; t1.fillStyle = '#ff0000'; t1.fillRect(0, 0, W, H);
  t2.globalCompositeOperation = 'source-over'; t2.drawImage(A, 0, 0); t2.globalCompositeOperation = 'multiply'; t2.fillStyle = '#00ffff'; t2.fillRect(0, 0, W, H);
  cx.globalCompositeOperation = 'source-over'; cx.fillStyle = '#000'; cx.fillRect(0, 0, W, H);
  place(cx, T2, -d); cx.globalCompositeOperation = 'lighter'; place(cx, T1, d); cx.globalCompositeOperation = 'source-over';
  if (h > 0.3) {
    t1.globalCompositeOperation = 'source-over'; t1.drawImage(C, 0, 0); const n = Math.floor(3 + h * 6);
    for (let i = 0; i < n; i++) { const y = hash(fi * 7.1 + i * 3.3) * H, hh = 6 + hash(fi + i * 9.7) * 70, dx = (hash(fi * 3.7 + i) - 0.5) * 220 * h; cx.drawImage(T1, 0, y, W, hh, dx, y, W, hh); if (hash(i * 5 + fi) > 0.7) { cx.globalCompositeOperation = 'difference'; cx.fillStyle = WHITE; cx.globalAlpha = 0.9; cx.fillRect(dx * 0.5, y, W, hh * 0.3); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over'; } }
  }
  cx.globalCompositeOperation = 'overlay'; cx.globalAlpha = 0.09; cx.drawImage(grains[fi % 4], 0, 0, W, H); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  const vg = cx.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.05); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.38)'); cx.fillStyle = vg; cx.fillRect(0, 0, W, H);
}
const mode = process.argv[2] || 'video';
if (mode === 'sheet') {
  const times = process.argv[3].split(',').map(Number), cols = Number(process.env.COLS || 3), tw = 640, th = 360;
  const sheet = createCanvas(tw * cols, th * Math.ceil(times.length / cols)), shx = sheet.getContext('2d');
  times.forEach((tt, i) => { frame(tt, Math.round(tt * 60)); shx.drawImage(C, (i % cols) * tw, Math.floor(i / cols) * th, tw, th); shx.fillStyle = '#f0f'; shx.font = MONO(14); shx.fillText(tt.toFixed(2), (i % cols) * tw + 6, Math.floor(i / cols) * th + 16); });
  fs.writeFileSync(process.argv[4], sheet.toBuffer('image/jpeg', 88));
} else {
  const FPS = 60, out = process.argv[3], N = Math.ceil(END_T * FPS), from = Number(process.argv[4] || 0), to = Math.min(N, Number(process.argv[5] || N));
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  ff.on('close', () => { fs.writeFileSync(out + '.done', 'ok'); });
  (async () => {
    const t0 = Date.now();
    for (let fi = from; fi < to; fi++) { frame(fi / FPS, fi); if (!ff.stdin.write(C.data())) await new Promise(r => ff.stdin.once('drain', r)); if (fi % 120 === 0) console.log(`frame ${fi}/${to}  ${((Date.now() - t0) / 1000).toFixed(1)}s`); }
    ff.stdin.end();
  })();
}
