// KIRO — beat-synced kinetic typography, rendered frame by frame
const { createCanvas, GlobalFonts } = require('@napi-rs/canvas');
const fs = require('fs');
const { spawn } = require('child_process');
const FD = __dirname + '/../fonts/';
for (const f of fs.readdirSync(FD)) GlobalFonts.registerFromPath(FD + f);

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
const beatPulse = (t, k = 7) => { const b = Math.floor((t - B0) / BP); return b < 0 ? 0 : dec(t, B(b), k); };
const U = (w, s) => `${w} ${s}px "Unbounded"`;
const MONO = s => `${s}px "Space Mono"`;

// ---------- canvases ----------
const C = createCanvas(W, H), cx = C.getContext('2d');
const S = createCanvas(W, H), sx = S.getContext('2d');
const T1 = createCanvas(W, H), t1 = T1.getContext('2d');
const T2 = createCanvas(W, H), t2 = T2.getContext('2d');
const G = createCanvas(W / 2, H / 2), gx = G.getContext('2d');
const grains = [];
for (let g = 0; g < 4; g++) {
  const c = createCanvas(640, 360), x = c.getContext('2d'), id = x.createImageData(640, 360);
  for (let i = 0; i < id.data.length; i += 4) { const v = Math.random() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  x.putImageData(id, 0, 0); grains.push(c);
}

// ---------- drawing helpers ----------
function bg(x, col) { x.fillStyle = col; x.fillRect(-50, -50, W + 100, H + 100); }

function layout(x, str, font, track) {
  x.font = font; const ws = [...str].map(ch => x.measureText(ch).width);
  const total = ws.reduce((a, b) => a + b, 0) + track * (ws.length - 1);
  return { ws, total };
}
// draws a word; opts: align, track, stroke, lw, col, reveal(i)->0..1, comp
function word(x, str, px, cy, font, size, o = {}) {
  const { align = 'center', track = 0, stroke = false, lw = 3, col = WHITE, reveal = null, scale = 1 } = o;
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
      if (stroke) { x.strokeStyle = col; x.lineWidth = lw; x.strokeText(ch, sx0, base); }
      else { x.fillStyle = col; x.fillText(ch, sx0, base); }
      x.restore();
    }
    sx0 += ws[i] + track;
  });
  x.restore();
  return pos;
}

function rosette(x, cxp, cyp, R, r, d, scale, rot, prog, col, lw, alpha = 1) {
  const g = (a, b) => (b ? g(b, a % b) : a);
  const period = 2 * Math.PI * r / g(R, r);
  const steps = 1600, s = scale / (R - r + d);
  const n = Math.floor(steps * prog); if (n < 2) return;
  x.save(); x.globalAlpha = alpha; x.strokeStyle = col; x.lineWidth = lw;
  x.translate(cxp, cyp); x.rotate(rot); x.beginPath();
  for (let i = 0; i <= n; i++) {
    const th = (i / steps) * period;
    const px = ((R - r) * Math.cos(th) + d * Math.cos(((R - r) / r) * th)) * s;
    const py = ((R - r) * Math.sin(th) - d * Math.sin(((R - r) / r) * th)) * s;
    i ? x.lineTo(px, py) : x.moveTo(px, py);
  }
  x.stroke(); x.restore();
}

function ctext(x, str, cxp, cyp, rad, a0, size, col, alpha = 1) {
  x.save(); x.font = MONO(size); x.fillStyle = col; x.globalAlpha = alpha; x.textBaseline = 'middle';
  const circ = 2 * Math.PI * rad; let full = '';
  const unit = x.measureText(str).width;
  const reps = Math.max(1, Math.floor(circ / unit));
  for (let i = 0; i < reps; i++) full += str;
  const fw = x.measureText(full).width, spread = circ / fw;
  let a = a0;
  for (const ch of full) {
    const w = x.measureText(ch).width * spread;
    a += w / 2 / rad;
    x.save(); x.translate(cxp + Math.cos(a) * rad, cyp + Math.sin(a) * rad); x.rotate(a + Math.PI / 2);
    x.fillText(ch, -x.measureText(ch).width / 2, 0); x.restore();
    a += w / 2 / rad;
  }
  x.restore();
}

// the KIRO seal: ring + circular text + 8-petal star
function mark(x, cxp, cyp, r, t, col, u = 1, o = {}) {
  const { disc = null, spin = 0 } = o;
  x.save();
  if (disc) { x.fillStyle = disc; x.beginPath(); x.arc(cxp, cyp, r * 1.04, 0, 7); x.fill(); }
  x.strokeStyle = col; x.fillStyle = col;
  x.lineWidth = Math.max(1.5, r * 0.035);
  x.beginPath(); x.arc(cxp, cyp, r, -Math.PI / 2, -Math.PI / 2 + 2 * Math.PI * oE(u)); x.stroke();
  x.lineWidth = Math.max(1, r * 0.012);
  x.beginPath(); x.arc(cxp, cyp, r * 0.66, Math.PI / 2, Math.PI / 2 + 2 * Math.PI * oE(clamp(u * 1.3 - 0.2))); x.stroke();
  if (u > 0.2) ctext(x, 'KIRO • ', cxp, cyp, r * 0.83, t * 0.6 + spin, Math.max(8, r * 0.13), col, clamp((u - 0.2) * 2));
  for (let i = 0; i < 8; i++) {
    const ui = oB(clamp(u * 1.6 - i * 0.07));
    if (ui <= 0) continue;
    const a = i * Math.PI / 4 + t * 0.35 + spin;
    const len = (i % 2 ? 0.36 : 0.5) * r * ui;
    x.save(); x.translate(cxp, cyp); x.rotate(a);
    x.beginPath(); x.ellipse(len * 0.55, 0, len * 0.5, r * 0.055 * (i % 2 ? 0.8 : 1.2), 0, 0, 7); x.fill();
    x.restore();
  }
  x.beginPath(); x.arc(cxp, cyp, r * 0.07 * oE(u), 0, 7); x.fill();
  const oa = t * 2.2 + spin;
  x.beginPath(); x.arc(cxp + Math.cos(oa) * r, cyp + Math.sin(oa) * r, r * 0.045 * oE(u), 0, 7); x.fill();
  x.restore();
}

function hud(x, t, fg, label) {
  x.save(); x.fillStyle = fg; x.strokeStyle = fg; x.globalAlpha = 0.85; x.font = MONO(15); x.textBaseline = 'top';
  const m = 46;
  x.fillText('KIRO  /  VISUAL SIGNAL', m, m);
  const fr = Math.floor(t * 60), ss = String(Math.floor(t)).padStart(2, '0'), ff = String(fr % 60).padStart(2, '0');
  x.textAlign = 'right'; x.fillText(`TC 00:00:${ss}:${ff}`, W - m, m);
  x.textBaseline = 'bottom'; x.fillText(label, W - m, H - m);
  x.textAlign = 'left'; x.fillText('118.6 BPM  —  4/4', m, H - m);
  const b = Math.floor((t - B0) / BP), bi = ((b % 4) + 4) % 4;
  for (let i = 0; i < 4; i++) { x.lineWidth = 1.2; x.strokeRect(m + 210 + i * 18, H - m - 13, 10, 10); if (i === bi && t >= B0) x.fillRect(m + 210 + i * 18, H - m - 13, 10, 10); }
  x.lineWidth = 1.5; const L = 22, mm = 26;
  for (const [ax, ay, dx, dy] of [[mm, mm, 1, 1], [W - mm, mm, -1, 1], [mm, H - mm, 1, -1], [W - mm, H - mm, -1, -1]]) {
    x.beginPath(); x.moveTo(ax + dx * L, ay); x.lineTo(ax, ay); x.lineTo(ax, ay + dy * L); x.stroke();
  }
  x.restore();
}

function wedge(x) {
  const g = x.createLinearGradient(W, 0, W * 0.45, H);
  g.addColorStop(0, 'rgba(160,154,240,0.95)'); g.addColorStop(1, 'rgba(241,240,250,0)');
  x.fillStyle = g; x.beginPath(); x.moveTo(W * 0.52, 0); x.lineTo(W, 0); x.lineTo(W, H); x.lineTo(W * 0.78, H); x.closePath(); x.fill();
}
function grid(x, step, col, alpha) {
  x.save(); x.strokeStyle = col; x.globalAlpha = alpha; x.lineWidth = 1; x.beginPath();
  for (let i = 0; i <= W; i += step) { x.moveTo(i + 0.5, 0); x.lineTo(i + 0.5, H); }
  for (let j = 0; j <= H; j += step) { x.moveTo(0, j + 0.5); x.lineTo(W, j + 0.5); }
  x.stroke(); x.restore();
}
const rotY = (p, a) => [p[0] * Math.cos(a) + p[2] * Math.sin(a), p[1], -p[0] * Math.sin(a) + p[2] * Math.cos(a)];
const rotX = (p, a) => [p[0], p[1] * Math.cos(a) - p[2] * Math.sin(a), p[1] * Math.sin(a) + p[2] * Math.cos(a)];
const proj = (p, f, ox = W / 2, oy = H / 2) => [ox + f * p[0] / p[2], oy + f * p[1] / p[2]];

// ---------- scenes ----------
const LETTERS = ['K', 'I', 'R', 'O'];
function sBoot(x, t) {
  bg(x, INK);
  rosette(x, W / 2, H / 2, 8, 3, 5, 470, t * 0.2, oC(pr(t, 0, 2)), LAV, 1, 0.16);
  const lw = oE(pr(t, 0, 0.55)) * W;
  x.fillStyle = WHITE; x.globalAlpha = 0.35; x.fillRect(W / 2 - lw / 2, H / 2 + 175, lw, 1); x.globalAlpha = 1;
  const inflate = ioC(pr(t, B(3) + 0.06, B(4) - 0.04));
  const wgt = Math.round(lerp(200, 900, inflate)), size = 300, track = lerp(70, 14, inflate);
  const font = U(wgt, size);
  const { ws, total } = layout(x, 'KIRO', font, track);
  let px = W / 2 - total / 2;
  LETTERS.forEach((ch, i) => {
    const on = t >= B(i);
    x.save();
    x.font = MONO(15); x.fillStyle = WHITE; x.globalAlpha = on ? 0.9 : 0.35;
    x.fillText(`[ 0${i + 1} ]`, px, H / 2 - 210);
    if (!on) { x.strokeStyle = WHITE; x.lineWidth = 1; x.setLineDash([6, 6]); x.strokeRect(px, H / 2 - 160, ws[i], 320); x.setLineDash([]); }
    x.restore();
    if (on) {
      const s = 1 + 0.35 * dec(t, B(i), 14);
      x.save(); x.translate(px + ws[i] / 2, H / 2); x.scale(s, s);
      x.font = font; x.fillStyle = WHITE; x.fillText(ch, -ws[i] / 2, size * 0.36);
      const fl = dec(t, B(i), 16);
      if (fl > 0.02) { x.globalCompositeOperation = 'difference'; x.globalAlpha = fl; x.fillStyle = WHITE; x.fillRect(-ws[i] / 2 - 20, -170, ws[i] + 40, 340); }
      x.restore();
    }
    px += ws[i] + track;
  });
  if (t > B(3)) {
    const s = 'VISUAL SIGNAL  /  SYSTEM ONLINE', n = Math.floor(pr(t, B(3), B(3) + 0.35) * s.length);
    x.font = MONO(20); x.fillStyle = LAV; x.textAlign = 'center'; x.fillText(s.slice(0, n) + (n < s.length ? '_' : ''), W / 2, H / 2 + 225); x.textAlign = 'left';
  }
  return { fg: WHITE, label: 'SCENE 01 — BOOT' };
}

function sLight(x, t) {
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.28);
  const lt = t - B(4), cxm = W * 0.33;
  x.save(); x.strokeStyle = BLUE; x.globalAlpha = 0.45; x.lineWidth = 1;
  const g = oE(pr(lt, 0, 0.5));
  x.beginPath(); x.moveTo(cxm, H / 2 - g * H / 2); x.lineTo(cxm, H / 2 + g * H / 2); x.moveTo(cxm - g * W, H / 2); x.lineTo(cxm + g * W, H / 2); x.stroke(); x.restore();
  rosette(x, cxm, H / 2, 10, 3, 6, 370, lt * 0.25, oE(pr(t, B(4), B(5) + 0.1)), BLUE, 1.3, 0.9);
  const step = oE(pr(t, B(5), B(5) + 0.3));
  mark(x, cxm, H / 2, 135, t, BLUE, pr(t, B(4) + 0.05, B(5) + 0.1), { disc: PAPER, spin: step * Math.PI / 4 });
  const pos = word(x, 'KIRO', W * 0.47, H / 2, U(900, 230), 230, { align: 'left', col: BLUE, track: 6, reveal: i => oE(pr(t, B(4) + 0.08 + i * 0.09, B(4) + 0.45 + i * 0.09)) });
  const ww = pos[3].x + pos[3].w - pos[0].x;
  x.fillStyle = BLUE; x.fillRect(W * 0.47, H / 2 + 135, ww * oE(pr(t, B(5), B(5) + 0.4)), 10);
  x.font = MONO(22); x.globalAlpha = pr(t, B(5) + 0.1, B(5) + 0.3);
  x.fillText('signal  /  form  /  noise', W * 0.47, H / 2 + 185); x.globalAlpha = 1;
  for (let i = 0; i < 7; i++) { const on = i <= Math.floor((t - B(4)) / (BP / 3)); x.fillStyle = BLUE; x.globalAlpha = on ? 1 : 0.25; x.fillRect(W * 0.47 + i * 22, H / 2 - 180, 8, 8); }
  x.globalAlpha = 1;
  return { fg: BLUE, label: 'SCENE 02 — FORM' };
}

function sMarquee(x, t) {
  const inv = t >= B(7);
  const bgc = inv ? INK : BLUE, col = WHITE, hl = inv ? BLUE : LAV;
  bg(x, bgc);
  const lt = t - B(6), steps = lt / BP, fb = Math.floor(steps);
  const stepE = fb + oE(clamp((steps - fb) * 2.5));
  const rowH = 158, font = U(900, 140);
  x.font = font; const unit = x.measureText('KIRO  ').width;
  for (let j = 0; j < 7; j++) {
    const y = H / 2 + (j - 3) * rowH, dir = j % 2 ? 1 : -1;
    const off = dir * (lt * 380 + stepE * 240) + j * 137;
    let px = ((off % unit) + unit) % unit - unit;
    const flash = hash(j * 13 + fb) > 0.75;
    x.save(); x.font = font;
    if (j === 3) { x.fillStyle = hl; x.fillRect(0, y - rowH / 2 + 6, W, rowH - 12); }
    for (; px < W; px += unit) {
      if (j === 3 || flash) { x.fillStyle = col; x.fillText('KIRO', px, y + 50); }
      else { x.strokeStyle = col; x.globalAlpha = 0.65; x.lineWidth = 2; x.strokeText('KIRO', px, y + 50); }
    }
    x.restore();
  }
  return { fg: WHITE, label: 'SCENE 03 — REPEAT' };
}

const ICO = (() => {
  const p = (1 + Math.sqrt(5)) / 2, v = [];
  for (const a of [-1, 1]) for (const b of [-1, 1]) { v.push([0, a, b * p], [a, b * p, 0], [b * p, 0, a]); }
  const e = [];
  for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) { const d = Math.hypot(v[i][0] - v[j][0], v[i][1] - v[j][1], v[i][2] - v[j][2]); if (Math.abs(d - 2) < 0.01) e.push([i, j]); }
  return { v, e };
})();
function sGrid(x, t) {
  bg(x, INK);
  const lt = t - B(8), f = 850, pulse = beatPulse(t, 6);
  x.save(); x.translate(W / 2, H / 2); x.rotate(Math.sin(lt * 1.6) * 0.05); x.translate(-W / 2, -H / 2);
  const hg = x.createLinearGradient(0, H * 0.32, 0, H * 0.62);
  hg.addColorStop(0, 'rgba(38,38,230,0)'); hg.addColorStop(0.5, 'rgba(90,86,240,0.35)'); hg.addColorStop(1, 'rgba(38,38,230,0)');
  x.fillStyle = hg; x.fillRect(-100, H * 0.32, W + 200, H * 0.3);
  const travel = lt * 1100;
  for (const fy of [300, -300]) {
    x.strokeStyle = fy > 0 ? LAV : BLUE; x.lineWidth = 1.2;
    for (let gx_ = -4000; gx_ <= 4000; gx_ += 250) {
      const a = proj([gx_, fy, 60], f), b = proj([gx_, fy, 7000], f);
      x.globalAlpha = 0.55; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke();
    }
    for (let k = 0; k < 30; k++) {
      const z = k * 250 - (travel % 250) + 60; if (z < 60) continue;
      const a = proj([-4000, fy, z], f), b = proj([4000, fy, z], f);
      x.globalAlpha = clamp(1 - z / 7000) * 0.8; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(b[0], b[1]); x.stroke();
    }
  }
  x.globalAlpha = 1; x.restore();
  const sc = 240 * (1 + 0.14 * pulse), ry = lt * 0.9, rx = lt * 0.55;
  const pts = ICO.v.map(v => { let p = rotX(rotY(v, ry), rx); return proj([p[0] * sc / 1.9, p[1] * sc / 1.9 - 20, p[2] * sc / 1.9 + 900], 900); });
  x.strokeStyle = WHITE; x.lineWidth = 1.6; x.globalAlpha = 0.9; x.beginPath();
  for (const [i, j] of ICO.e) { x.moveTo(pts[i][0], pts[i][1]); x.lineTo(pts[j][0], pts[j][1]); } x.stroke();
  x.fillStyle = WHITE; for (const p of pts) x.fillRect(p[0] - 3, p[1] - 3, 6, 6);
  x.font = MONO(15); x.fillStyle = LAV; x.strokeStyle = LAV; x.lineWidth = 1;
  [0, 3, 7, 10].forEach((vi, n) => { const p = pts[vi]; x.beginPath(); x.moveTo(p[0], p[1]); x.lineTo(p[0] + 60, p[1] - 40); x.lineTo(p[0] + 130, p[1] - 40); x.stroke(); x.fillText(`${LETTERS[n]}.0${n + 1}`, p[0] + 68, p[1] - 48); });
  x.globalAlpha = 1;
  word(x, 'DIMENSION', 110, H * 0.8, U(200, 48), 48, { align: 'left', col: WHITE, track: 8, reveal: i => oE(pr(lt, 0.05 + i * 0.03, 0.4 + i * 0.03)) });
  word(x, '03', 110, H * 0.8 + 70, U(900, 48), 48, { align: 'left', col: LAV });
  return { fg: WHITE, label: 'SCENE 04 — DEPTH' };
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
  const lt = t - B(10), m = ioC(pr(t, B(11), B(12) - 0.12)), pulse = beatPulse(t, 6);
  const sc = 340 * (1 + 0.1 * pulse);
  for (let i = 0; i < NP; i++) {
    let p = [lerp(SPH[i][0], TOR[i][0], m), lerp(SPH[i][1], TOR[i][1], m), lerp(SPH[i][2], TOR[i][2], m)];
    p = rotX(rotY(p, lt * 0.7), 0.35 + m * 0.75);
    const z = p[2] * sc + 1100, q = proj([p[0] * sc, p[1] * sc, z], 1100);
    const dpt = clamp((1 - p[2]) / 2);
    x.fillStyle = dpt > 0.5 ? WHITE : LAV; x.globalAlpha = 0.35 + 0.65 * dpt;
    const s = 1.2 + 2.6 * dpt; x.fillRect(q[0] - s / 2, q[1] - s / 2, s, s);
  }
  x.globalAlpha = 1;
  x.save(); x.globalCompositeOperation = 'difference';
  word(x, 'KIRO', W / 2, H / 2, U(900, 230), 230, { col: WHITE, track: 10, scale: 1 + 0.06 * pulse });
  x.restore();
  x.font = MONO(18); x.fillStyle = LAV; x.textAlign = 'center';
  x.fillText(m < 0.5 ? 'POINTS 1100  /  SPHERE' : 'POINTS 1100  /  TORUS', W / 2, H / 2 + 270); x.textAlign = 'left';
  return { fg: WHITE, label: 'SCENE 05 — CLOUD' };
}

// build-up: accelerating cuts
const BUILD = [[12, 13, 0], [13, 14, 1], [14, 14.5, 2], [14.5, 15, 3], [15, 15.25, 4], [15.25, 15.5, 5], [15.5, 15.75, 6], [15.75, 16, 7]];
function sBuild(x, t) {
  const cut = BUILD.find(c => t >= B(c[0]) && t < B(c[1])) || BUILD[BUILD.length - 1];
  const v = cut[2], lt = t - B(cut[0]), dur = B(cut[1]) - B(cut[0]);
  let fg = WHITE, bgc = INK;
  if (v === 0) {
    bg(x, INK);
    const off = 26 + 50 * (1 - oE(lt / 0.4));
    for (const [top, dx] of [[true, -off], [false, off]]) {
      x.save(); x.beginPath(); top ? x.rect(0, 0, W, H / 2 + 4) : x.rect(0, H / 2 + 4, W, H); x.clip();
      word(x, 'DISORDER', W / 2 + dx, H / 2, U(900, 190), 190, { col: WHITE, track: 4 }); x.restore();
    }
    x.fillStyle = BLUE; x.fillRect(0, H / 2 + 1, W * oE(lt / 0.3), 6);
    x.font = MONO(18); x.fillStyle = LAV; x.fillText('01 / dis—order', W / 2 - 520, H / 2 - 150);
  } else if (v === 1) {
    bgc = PAPER; bg(x, PAPER); wedge(x); fg = BLUE;
    mark(x, W * 0.24, H / 2, 105, t, BLUE, oE(lt / 0.35));
    x.save(); x.beginPath(); x.rect(W * 0.33, 0, W, H); x.clip();
    word(x, 'endless', W * 0.33 + (1 - oE(lt / 0.45)) * -500, H / 2, '800 230px "Syne"', 200, { align: 'left', col: BLUE });
    x.restore();
    x.font = MONO(18); x.fillStyle = BLUE; x.fillText('02 / kiro—loop', W * 0.335, H / 2 + 150);
  } else if (v >= 2 && v <= 5) {
    const bgs = [BLUE, INK, PAPER, BLUE], fgs = [WHITE, WHITE, BLUE, WHITE];
    bgc = bgs[v - 2]; fg = fgs[v - 2]; bg(x, bgc);
    const s = lerp(1.12, 1, oE(lt / dur));
    if (v === 5) mark(x, W / 2, H / 2, 430 * s, t, fg, 1, { spin: lt * 2 });
    else word(x, LETTERS[v - 2], W / 2, H / 2 + 20, U(900, 1050), 1050, { col: fg, scale: s });
    x.font = MONO(22); x.fillStyle = fg; x.fillText(`${LETTERS[v - 2]}  /  0${v - 1}`, 80, 120);
  } else if (v === 6) {
    bg(x, INK); word(x, 'KIRO', W / 2, H / 2, U(900, 260), 260, { col: WHITE, track: 8, scale: 1 + 0.12 * oC(lt / dur) });
  } else {
    bg(x, INK);
    const font = U(900, 260); const { ws, total } = layout(x, 'KIRO', font, 8);
    const ox = W / 2 - total / 2 + ws[0] + ws[1] + ws[2] + 24 + ws[3] * 0.11;
    const z = Math.exp(Math.log(60) * Math.pow(lt / dur, 2.2));
    x.save(); x.translate(ox, H / 2); x.scale(z, z); x.translate(-ox, -H / 2);
    word(x, 'KIRO', W / 2, H / 2, font, 260, { col: WHITE, track: 8 }); x.restore();
  }
  // global loading bar
  const p = pr(t, B(12), B(16));
  const bc = (bgc === PAPER) ? BLUE : WHITE;
  if (v !== 7) {
    x.fillStyle = bc; x.globalAlpha = 0.25; x.fillRect(80, H - 120, W - 160, 3); x.globalAlpha = 1; x.fillRect(80, H - 120, (W - 160) * p, 3);
    x.font = MONO(16); x.fillText(`LOADING KIRO  ${String(Math.floor(p * 100)).padStart(3, '0')}%`, 80, H - 140);
  }
  return { fg: bc, label: 'SCENE 06 — RISE' };
}

const SHARDS = Array.from({ length: 90 }, (_, i) => ({ a: hash(i) * 6.283, sp: 500 + hash(i + 99) * 2000, sz: 18 + hash(i + 7) * 80, rs: (hash(i + 3) - 0.5) * 10, c: [WHITE, BLUE, LAV][i % 3], k: i % 3 === 0 ? 17 : 16 }));
function sImpact(x, t) {
  bg(x, INK);
  const lt = t - B(16), b = t < B(17) ? 0 : 1;
  x.save(); x.strokeStyle = WHITE; x.lineWidth = 2; x.globalAlpha = 0.3;
  for (let i = 0; i < 90; i++) {
    const a = hash(i * 3.3) * 6.283, r1 = ((hash(i) * 1400 + lt * 2800) % 1400) + 90;
    x.beginPath(); x.moveTo(W / 2 + Math.cos(a) * r1, H / 2 + Math.sin(a) * r1); x.lineTo(W / 2 + Math.cos(a) * (r1 + 140), H / 2 + Math.sin(a) * (r1 + 140)); x.stroke();
  }
  x.restore();
  for (const k of [16, 17]) if (t >= B(k)) {
    const u = pr(t, B(k), B(k) + 0.6); if (u >= 1) continue;
    x.strokeStyle = k === 16 ? WHITE : LAV; x.globalAlpha = 1 - u; x.lineWidth = 2 + 10 * (1 - u);
    x.beginPath(); x.arc(W / 2, H / 2, 80 + oE(u) * 1300, 0, 7); x.stroke(); x.globalAlpha = 1;
  }
  for (const s of SHARDS) {
    if (t < B(s.k)) continue; const l = t - B(s.k), d = s.sp * l * (1 - 0.3 * l) + 60;
    x.save(); x.globalAlpha = clamp(1 - l * 0.9); x.translate(W / 2 + Math.cos(s.a) * d, H / 2 + Math.sin(s.a) * d); x.rotate(s.rs * l + s.a);
    x.fillStyle = s.c; x.beginPath(); x.moveTo(0, -s.sz); x.lineTo(s.sz * 0.3, s.sz * 0.6); x.lineTo(-s.sz * 0.25, s.sz * 0.2); x.closePath(); x.fill(); x.restore();
  }
  const sc = 1 + 0.22 * dec(t, B(16 + b), 10);
  if (b === 0) word(x, 'KIRO', W / 2, H / 2, U(900, 420), 420, { col: WHITE, track: 10, scale: sc });
  else {
    word(x, 'KIRO', W / 2 + 18, H / 2 + 18, U(900, 420), 420, { col: BLUE, track: 10, scale: sc });
    word(x, 'KIRO', W / 2, H / 2, U(900, 420), 420, { col: WHITE, track: 10, scale: sc, stroke: true, lw: 5 });
  }
  return { fg: WHITE, label: 'SCENE 07 — IMPACT' };
}

function sTunnel(x, t) {
  bg(x, INK);
  const lt = t - B(18);
  const rg = x.createRadialGradient(W / 2, H / 2, 0, W / 2, H / 2, 700);
  rg.addColorStop(0, 'rgba(38,38,230,0.55)'); rg.addColorStop(1, 'rgba(7,7,12,0)'); x.fillStyle = rg; x.fillRect(0, 0, W, H);
  const steps = lt / BP, fb = Math.floor(steps);
  const travel = lt * 1400 + (fb + oE(clamp((steps - fb) * 2.5))) * 320;
  const N = 14, sp = 260, f = 800, R = 520;
  x.save(); x.translate(W / 2, H / 2); x.rotate(lt * 0.35); x.translate(-W / 2, -H / 2);
  const rings = [];
  for (let i = 0; i < N; i++) { const z = (((i * sp - travel) % (N * sp)) + N * sp) % (N * sp) + 70; rings.push({ i, z }); }
  rings.sort((a, b) => b.z - a.z);
  for (const { i, z } of rings) {
    const r = f * R / z; if (r > 1500) continue;
    const a = clamp((N * sp - z) / (N * sp * 0.6)) * clamp((1500 - r) / 400);
    const col = i % 2 ? WHITE : LAV;
    x.strokeStyle = col; x.globalAlpha = a; x.lineWidth = Math.max(1, f * 5 / z);
    x.beginPath(); x.arc(W / 2, H / 2, r, 0, 7); x.stroke();
    if (f * 40 / z > 5) ctext(x, 'KIRO • ', W / 2, H / 2, r * 0.9, (i % 2 ? 1 : -1) * lt * 0.9 + i * 0.4, f * 40 / z, col, a);
  }
  x.globalAlpha = 1; x.restore();
  mark(x, W / 2, H / 2, 70 + 45 * beatPulse(t, 7), t, WHITE, 1, { disc: INK });
  return { fg: WHITE, label: 'SCENE 08 — TUNNEL' };
}

function sMirror(x, t) {
  const lt = t - B(20), b = t < B(21) ? 0 : 1;
  const A = b ? INK : PAPER, Bc = b ? PAPER : INK, ca = b ? WHITE : BLUE, cb = b ? BLUE : WHITE;
  const slide = (1 - oE(pr(t, B(20 + b), B(20 + b) + 0.35))) * 120;
  const content = (col) => {
    rosette(x, W / 2, H / 2, 12, 5, 8, 430, lt * 0.6, 1, col, 1.3, 0.85);
    word(x, 'KIRO', W * 0.255, H / 2 + slide, U(900, 190), 190, { col, track: 10 });
    x.font = MONO(18); x.fillStyle = col; x.fillText('infinite  /  extension', W * 0.1, H / 2 + 190 - slide);
    for (let i = 0; i < 6; i++) x.fillRect(W * 0.1 + i * 20, H / 2 - 190, 7, 7);
  };
  x.save(); x.beginPath(); x.rect(0, 0, W / 2, H); x.clip(); bg(x, A); content(ca); x.restore();
  x.save(); x.beginPath(); x.rect(W / 2, 0, W / 2, H); x.clip(); x.translate(W, 0); x.scale(-1, 1); bg(x, Bc); content(cb); x.restore();
  x.fillStyle = LAV; x.fillRect(W / 2 - 1, 0, 2, H * oE(pr(lt, 0, 0.3)));
  return { fg: LAV, label: 'SCENE 09 — MIRROR' };
}

const WALL_FONTS = [U(900, 104), '400 118px "Anton"', '800 104px "Syne"', '400 100px "Major Mono Display"', U(200, 104), '400 112px "Archivo Black"'];
function sWall(x, t) {
  const lt = t - B(22);
  const inv = t >= B(23) && Math.floor((t - B(23)) / (BP / 4)) % 2 === 1;
  const bgc = inv ? WHITE : INK, col = inv ? INK : WHITE;
  bg(x, bgc);
  const rowH = 122, hlRow = 1 + (Math.floor(lt / (BP / 2)) % 7);
  for (let j = 0; j < 9; j++) {
    const y = H / 2 + (j - 4) * rowH, dir = j % 2 ? 1 : -1, font = WALL_FONTS[j % WALL_FONTS.length];
    const txt = j % 3 === 0 ? 'KIRO  SIGNAL  ' : j % 3 === 1 ? 'KIRO  FORM  ' : 'KIRO  NOISE  ';
    x.font = font; const unit = x.measureText(txt).width;
    const off = dir * lt * (900 + hash(j) * 1300) + hash(j + 5) * unit;
    let px = ((off % unit) + unit) % unit - unit;
    if (j === hlRow) { x.fillStyle = BLUE; x.fillRect(0, y - rowH / 2 + 4, W, rowH - 8); }
    x.fillStyle = j === hlRow ? WHITE : col; x.globalAlpha = j === hlRow ? 1 : 0.85;
    for (; px < W; px += unit) x.fillText(txt, px, y + 40);
    x.globalAlpha = 1;
  }
  return { fg: inv ? INK : WHITE, label: 'SCENE 10 — WALL' };
}

const RSETS = [[8, 3, 5], [11, 4, 7], [9, 2, 6], [13, 5, 8]];
function sBloom(x, t) {
  bg(x, INK);
  const lt = t - B(24), bi = clamp(Math.floor(lt / BP), 0, 3), bt = B(24 + bi);
  const [R, r, d] = RSETS[bi], p = oE(pr(t, bt, bt + 0.4)), pop = 1 + 0.08 * dec(t, bt, 8);
  const layers = [[BLUE, 500, lt * 0.5, 2.2], [LAV, 420, -lt * 0.7, 1.4], [WHITE, 340, lt * 0.9, 1.1]];
  gx.setTransform(1, 0, 0, 1, 0, 0); gx.fillStyle = '#000'; gx.fillRect(0, 0, W / 2, H / 2);
  for (const [c, s, rot, lw] of layers) rosette(gx, W / 4, H / 4, R, r, d, s * pop / 2, rot, p, c, lw, 1);
  x.save(); x.globalCompositeOperation = 'lighter'; x.filter = 'blur(14px)'; x.drawImage(G, 0, 0, W, H); x.filter = 'none'; x.restore();
  for (const [c, s, rot, lw] of layers) rosette(x, W / 2, H / 2, R, r, d, s * pop, rot, p, c, lw, 1);
  for (let i = 0; i < 140; i++) {
    const rr = 200 + hash(i) * 520, a = hash(i + 50) * 6.283 + lt * (0.3 + hash(i + 9)) * (i % 2 ? 1 : -1);
    x.fillStyle = i % 4 ? WHITE : LAV; x.globalAlpha = 0.6; x.fillRect(W / 2 + Math.cos(a) * rr, H / 2 + Math.sin(a) * rr * 0.92, 3, 3);
  }
  x.globalAlpha = 1;
  mark(x, W / 2, H / 2, 150 * pop, t, WHITE, 1, { disc: INK });
  x.font = MONO(18); x.fillStyle = LAV; x.fillText(`ROSETTE  R${R} r${r} d${d}`, 110, H - 110);
  return { fg: WHITE, label: 'SCENE 11 — BLOOM' };
}

const MONTAGE = [[sBoot, B(3) + 0.4], [sLight, B(5) + 0.2], [sMarquee, B(7) + 0.1], [sGrid, B(9)], [sSphere, B(11) + 0.3], [sImpact, B(16) + 0.05], [sTunnel, B(19)], [sBloom, B(25) + 0.3]];
function sMontage(x, t) {
  const i = clamp(Math.floor((t - B(26)) / (BP / 2)), 0, 7);
  const [fn, rep] = MONTAGE[i];
  const r = fn(x, rep + (t - B(26) - i * BP / 2));
  return { fg: r.fg, label: 'SCENE 12 — RECALL' };
}

function sOutro(x, t) {
  const lt = t - B(28);
  if (t >= 16.02) {
    bg(x, INK);
    const a = 1 - pr(t, 16.15, 16.5);
    x.globalAlpha = a; mark(x, W / 2, H / 2 - 30, 34, t, WHITE, 1);
    x.font = MONO(20); x.fillStyle = WHITE; x.textAlign = 'center'; x.fillText('K I R O', W / 2, H / 2 + 50); x.textAlign = 'left'; x.globalAlpha = 1;
    return { fg: WHITE, label: 'END', nohud: true };
  }
  bg(x, PAPER); wedge(x); grid(x, 60, LAV, 0.25);
  const mx = W * 0.3;
  rosette(x, mx, H / 2, 8, 3, 5, 330, lt * 0.15, oC(pr(t, B(28), B(30))), BLUE, 1, 0.3);
  mark(x, mx, H / 2, 165, t, BLUE, pr(t, B(28), B(29) + 0.1), { disc: PAPER });
  const track = lerp(4, 26, oC(pr(t, B(28), 16)));
  const pos = word(x, 'KIRO', W * 0.43, H / 2 - 10, U(900, 240), 240, { align: 'left', col: BLUE, track, reveal: i => oE(pr(t, B(28) + 0.12 + i * 0.1, B(28) + 0.5 + i * 0.1)) });
  const ww = pos[3].x + pos[3].w - pos[0].x;
  x.fillStyle = BLUE; x.fillRect(W * 0.43, H / 2 + 135, ww * oE(pr(t, B(29), B(29) + 0.5)), 3);
  const s = 'VISUAL SIGNAL  —  2026', n = Math.floor(pr(t, B(29) + 0.1, B(29) + 0.6) * s.length);
  x.font = MONO(22); x.fillText(s.slice(0, n), W * 0.43, H / 2 + 175);
  return { fg: BLUE, label: 'SCENE 13 — KIRO' };
}

const SCENES = [[0, B(4), sBoot], [B(4), B(6), sLight], [B(6), B(8), sMarquee], [B(8), B(10), sGrid], [B(10), B(12), sSphere], [B(12), B(16), sBuild],
  [B(16), B(18), sImpact], [B(18), B(20), sTunnel], [B(20), B(22), sMirror], [B(22), B(24), sWall], [B(24), B(26), sBloom], [B(26), B(28), sMontage], [B(28), 99, sOutro]];

// ---------- hits for post fx ----------
const HITS = [];
for (let k = 0; k < 32; k++) HITS.push([B(k), k >= 16 && k < 28 ? 1 : k >= 12 && k < 16 ? 0.6 : 0.35]);
for (const h of [14.5, 15.25, 15.5, 15.75]) HITS.push([B(h), 0.65]);
for (let i = 1; i < 8; i += 2) HITS.push([B(26) + i * BP / 2, 0.9]);
HITS.push([15.9, 0.8]);
const hitAmt = t => HITS.reduce((m, [ht, s]) => Math.max(m, s * dec(t, ht, 13)), 0);

function frame(t, fi) {
  sx.setTransform(1, 0, 0, 1, 0, 0); sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over'; sx.filter = 'none';
  const sc = SCENES.find(s => t >= s[0] && t < s[1]);
  sx.save(); const r = sc[2](sx, t); sx.restore();
  sx.globalAlpha = 1; sx.globalCompositeOperation = 'source-over';
  // flashes
  const fl = Math.max(dec(t, B(16), 9), t >= B(15.75) && t < B(16) ? Math.pow(pr(t, B(15.75), B(16)), 4) : 0);
  if (fl > 0.01) { sx.fillStyle = WHITE; sx.globalAlpha = fl; sx.fillRect(0, 0, W, H); sx.globalAlpha = 1; }
  if (!r.nohud) hud(sx, t, r.fg, r.label);

  const h = hitAmt(t);
  const inDrop = t >= B(16) && t < B(28);
  const shake = inDrop ? h : h * 0.3;
  const ox = (hash(fi * 1.7) - 0.5) * 34 * shake, oy = (hash(fi * 2.3 + 5) - 0.5) * 34 * shake;
  const zs = 1 + 0.035 * shake + (inDrop ? 0.012 : 0);
  const d = 1.5 + h * (inDrop ? 16 : 8);
  const place = (ctx, src, dx) => { ctx.save(); ctx.translate(W / 2 + ox + dx, H / 2 + oy); ctx.scale(zs, zs); ctx.drawImage(src, -W / 2, -H / 2); ctx.restore(); };
  // chromatic split
  t1.globalCompositeOperation = 'source-over'; t1.drawImage(S, 0, 0); t1.globalCompositeOperation = 'multiply'; t1.fillStyle = '#ff0000'; t1.fillRect(0, 0, W, H);
  t2.globalCompositeOperation = 'source-over'; t2.drawImage(S, 0, 0); t2.globalCompositeOperation = 'multiply'; t2.fillStyle = '#00ffff'; t2.fillRect(0, 0, W, H);
  cx.globalCompositeOperation = 'source-over'; cx.fillStyle = '#000'; cx.fillRect(0, 0, W, H);
  place(cx, T2, -d); cx.globalCompositeOperation = 'lighter'; place(cx, T1, d); cx.globalCompositeOperation = 'source-over';
  // glitch slices
  if (h > 0.3) {
    t1.globalCompositeOperation = 'source-over'; t1.drawImage(C, 0, 0);
    const n = Math.floor(3 + h * 6);
    for (let i = 0; i < n; i++) {
      const y = hash(fi * 7.1 + i * 3.3) * H, hh = 6 + hash(fi + i * 9.7) * 70, dx = (hash(fi * 3.7 + i) - 0.5) * 220 * h;
      cx.drawImage(T1, 0, y, W, hh, dx, y, W, hh);
      if (hash(i * 5 + fi) > 0.7) { cx.globalCompositeOperation = 'difference'; cx.fillStyle = WHITE; cx.globalAlpha = 0.9; cx.fillRect(dx * 0.5, y, W, hh * 0.3); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over'; }
    }
  }
  // grain + vignette
  cx.globalCompositeOperation = 'overlay'; cx.globalAlpha = 0.09; cx.drawImage(grains[fi % 4], 0, 0, W, H); cx.globalAlpha = 1; cx.globalCompositeOperation = 'source-over';
  const vg = cx.createRadialGradient(W / 2, H / 2, H * 0.45, W / 2, H / 2, H * 1.05);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.38)'); cx.fillStyle = vg; cx.fillRect(0, 0, W, H);
}

// ---------- main ----------
const mode = process.argv[2] || 'video';
if (mode === 'sheet') {
  const times = process.argv[3].split(',').map(Number), cols = 4, tw = 480, th = 270;
  const sheet = createCanvas(tw * cols, th * Math.ceil(times.length / cols)), shx = sheet.getContext('2d');
  times.forEach((tt, i) => { frame(tt, Math.round(tt * 60)); shx.drawImage(C, (i % cols) * tw, Math.floor(i / cols) * th, tw, th); shx.fillStyle = '#f0f'; shx.font = MONO(14); shx.fillText(tt.toFixed(2), (i % cols) * tw + 6, Math.floor(i / cols) * th + 16); });
  fs.writeFileSync(process.argv[4], sheet.toBuffer('image/jpeg', 88));
} else if (mode === 'still') {
  frame(Number(process.argv[3]), 1); fs.writeFileSync(process.argv[4], C.toBuffer('image/jpeg', 92));
} else {
  const FPS = Number(process.argv[3] || 60), out = process.argv[4], N = Math.ceil(DUR * FPS);
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', String(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  (async () => {
    const t0 = Date.now();
    for (let fi = 0; fi < N; fi++) {
      frame(fi / FPS, fi);
      const buf = C.data();
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (fi % 60 === 0) console.log(`frame ${fi}/${N}  ${((Date.now() - t0) / 1000).toFixed(1)}s`);
    }
    ff.stdin.end();
  })();
}
