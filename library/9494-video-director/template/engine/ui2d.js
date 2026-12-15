// ui2d.js — flat graphics drawn on the 2D canvas: backgrounds, terminal/code, cards.
// These double as "proof" props: real-looking UI sells the idea better than abstract shapes.
import { clamp, rng } from './core.js';

export function bg(g, W, H, inner, outer, cx = 0.5, cy = 0.5, r = 0.9) {
  const gr = g.createRadialGradient(W * cx, H * cy, 0, W * cx, H * cy, W * r);
  gr.addColorStop(0, inner); gr.addColorStop(1, outer);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
}

// Slow floating specks (dust in a light beam, bokeh, embers). Cheap atmosphere that keeps a
// held shot alive. o: { n, seed, color:'255,220,180', size, speed, alpha }
export function dust(g, W, H, t, o = {}) {
  const r = rng(o.seed || 9), n = o.n || 30;
  g.save(); g.globalCompositeOperation = o.blend || 'lighter';
  for (let i = 0; i < n; i++) {
    const bx = r() * W, by = r() * H, ph = r() * 6.28, sp = (0.3 + r()) * (o.speed || 1), sz = (0.4 + r() * r() * 3) * (o.size || 5), tw = 0.5 + 0.5 * Math.sin(t * sp * 1.7 + ph);
    const x = (bx + Math.sin(t * sp * 0.4 + ph) * 40 + t * sp * 14 + W * 10) % W, y = (by - t * sp * 9 + H * 10) % H;
    const gr = g.createRadialGradient(x, y, 0, x, y, sz * 3), col = o.color || '255,225,190';
    gr.addColorStop(0, `rgba(${col},${(o.alpha || 0.5) * tw})`); gr.addColorStop(1, `rgba(${col},0)`);
    g.fillStyle = gr; g.fillRect(x - sz * 3, y - sz * 3, sz * 6, sz * 6);
  }
  g.restore();
}

const KW = /^(const|let|var|return|function|export|import|from|await|async|if|else|for|new)$/;
function tokens(line) {
  const out = []; const re = /("[^"]*"|'[^']*'|\/\/.*$|[A-Za-z_$][\w$]*|\d+(?:\.\d+)?|\s+|.)/g; let m;
  while ((m = re.exec(line))) {
    const s = m[0], next = line[re.lastIndex];
    let c = '#c9cfe0';
    if (/^["']/.test(s)) c = '#a8d88c';
    else if (/^\/\//.test(s)) c = '#6b7089';
    else if (KW.test(s)) c = '#c792ea';
    else if (/^\d/.test(s)) c = '#f6a878';
    else if (/^[A-Za-z_$]/.test(s) && next === '(') c = '#82b1ff';
    else if (/^[A-Za-z_$]/.test(s) && line[m.index - 1] === '.') c = '#9cc4ff';
    else if (/^[{}()\[\];=>.,]$/.test(s)) c = '#8087a2';
    out.push([s, c]);
  }
  return out;
}

// Code that types itself. lines: ['const frame = (t) => {', ...]; t = seconds since typing began.
// o: { x, y, size, lineH, cps, numbers, highlight: lineIndex, highlightColor, font }
export function code(g, lines, t, o = {}) {
  const size = o.size || 44, lh = o.lineH || size * 1.55, cps = o.cps || 38;
  g.save(); g.font = `${size}px "Cascadia Mono", Consolas, monospace`; g.textBaseline = 'alphabetic';
  const cw = g.measureText('M').width;
  let budget = Math.max(0, Math.floor(t * cps)), cur = null;
  lines.forEach((line, i) => {
    const y = o.y + i * lh;
    if (o.highlight === i && budget >= line.length) { g.fillStyle = o.highlightColor || 'rgba(255,255,255,0.07)'; g.fillRect(o.x - size, y - size * 1.05, o.w || 1400, lh); }
    if (o.numbers !== false) { g.fillStyle = '#4a4f66'; g.fillText(String(i + 1), o.x - cw * 2.6, y); }
    let x = o.x, left = budget;
    if (left > 0 || i === 0) cur = [x, y];
    for (const [s, c] of tokens(line)) {
      if (left <= 0) break;
      const part = s.slice(0, left); g.fillStyle = c; g.fillText(part, x, y);
      x += cw * part.length; left -= part.length; cur = [x, y];
    }
    budget = Math.max(0, budget - line.length - 4);   // small pause at each line end
  });
  if (cur && o.cursor !== false && Math.floor(t * 3) % 2 === 0) { g.fillStyle = '#e8ebf5'; g.fillRect(cur[0] + 4, cur[1] - size * 0.82, cw * 0.6, size); }
  g.restore();
}

// Rounded card with a soft shadow; pass draw(g, w, h) to paint its face. rot in degrees.
export function card(g, { x, y, w, h, rot = 0, radius = 18, fill = '#fff', shadow = 0.35, scale = 1, s = 1 }, draw) {
  g.save(); g.translate(x + w / 2, y + h / 2); g.rotate(rot * Math.PI / 180); g.scale(scale, scale);
  g.shadowColor = `rgba(0,0,0,${shadow})`; g.shadowBlur = 40 * s; g.shadowOffsetY = 14 * s;
  g.fillStyle = fill; g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, radius); g.fill();
  g.shadowColor = 'transparent';
  if (draw) { g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, radius); g.clip(); g.translate(-w / 2, -h / 2); draw(g, w, h); }
  g.restore();
}

// Window chrome (three dots + title) for terminal / app mock-ups. Returns the content rect.
export function windowFrame(g, { x, y, w, h, title = '', fill = '#15161d', bar = '#1f2029', s = 1 }) {
  g.save(); g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 50 * s; g.shadowOffsetY = 18 * s;
  g.fillStyle = fill; g.beginPath(); g.roundRect(x, y, w, h, 16); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = bar; g.beginPath(); g.roundRect(x, y, w, 46, [16, 16, 0, 0]); g.fill();
  ['#ff5f57', '#febc2e', '#28c840'].forEach((c, i) => { g.fillStyle = c; g.beginPath(); g.arc(x + 28 + i * 24, y + 23, 7, 0, 7); g.fill(); });
  g.fillStyle = '#7d8299'; g.font = '18px "Cascadia Mono", Consolas, monospace'; g.textAlign = 'center'; g.fillText(title, x + w / 2, y + 29);
  g.restore();
  return { x: x + 30, y: y + 46 + 30, w: w - 60, h: h - 106 };
}
export { clamp };
