// hand-drawn boiling doodles (white marker)
import { rng } from './assets.js';
export function Doodler(g0) {
  let g = g0;
  let R = Math.random;
  const J = (v, a) => v + (R() - .5) * a;
  function line(pts, w = 5, col = '#fff', jit = 3, close = false) {
    g.strokeStyle = col; g.lineWidth = w; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
    pts.forEach(([x, y], i) => { const X = J(x, jit), Y = J(y, jit); i ? g.lineTo(X, Y) : g.moveTo(X, Y); }); if (close) g.closePath(); g.stroke();
  }
  function curve(fn, n, w, col, jit, close) { const p = []; for (let i = 0; i <= n; i++) p.push(fn(i / n)); line(p, w, col, jit, close); }
  const api = {
    seed(s) { R = rng(s); },
    use(c) { g = c; },
    line, curve,
    eye(x, y, s, blink = 0, col = '#fff', w = 5) {
      const op = (1 - blink);
      curve(t => [x + (t - .5) * 2 * s, y - Math.sin(t * Math.PI) * s * .55 * op], 18, w, col, 3);
      curve(t => [x + (t - .5) * 2 * s, y + Math.sin(t * Math.PI) * s * .5 * op], 18, w, col, 3);
      for (let i = 0; i < 9; i++) { const t = .08 + i * .105, ax = x + (t - .5) * 2 * s, ay = y - Math.sin(t * Math.PI) * s * .55 * op, an = -Math.PI / 2 + (t - .5) * 2.2; line([[ax, ay], [ax + Math.cos(an) * s * .38, ay + Math.sin(an) * s * .38]], w * .8, col, 2); }
      if (op > .25) { curve(t => [x + Math.cos(t * 6.283) * s * .33, y + Math.sin(t * 6.283) * s * .33 * Math.min(1, op * 1.2)], 20, w, col, 2, true); g.fillStyle = col; g.beginPath(); g.arc(J(x, 2), J(y, 2), s * .08, 0, 7); g.fill(); }
    },
    star(x, y, s, w = 5, col = '#fff') { const p = []; for (let i = 0; i <= 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? s * .42 : s; p.push([x + Math.cos(a) * r, y + Math.sin(a) * r]); } line(p, w, col, 3); },
    sparkle(x, y, s, w = 4, col = '#fff') { line([[x, y - s], [x, y + s]], w, col, 2); line([[x - s, y], [x + s, y]], w, col, 2); line([[x - s * .45, y - s * .45], [x + s * .45, y + s * .45]], w * .7, col, 2); line([[x + s * .45, y - s * .45], [x - s * .45, y + s * .45]], w * .7, col, 2); },
    sun(x, y, s, rot = 0, w = 5, col = '#fff') { curve(t => [x + Math.cos(t * 6.283) * s * .5, y + Math.sin(t * 6.283) * s * .5], 24, w, col, 3, true); for (let i = 0; i < 12; i++) { const a = rot + i / 12 * 6.283; line([[x + Math.cos(a) * s * .68, y + Math.sin(a) * s * .68], [x + Math.cos(a) * s * (i % 2 ? .9 : 1.05), y + Math.sin(a) * s * (i % 2 ? .9 : 1.05)]], w, col, 2); } line([[x - s * .18, y - s * .08], [x - s * .14, y - s * .02]], w, col, 1); line([[x + s * .14, y - s * .08], [x + s * .18, y - s * .02]], w, col, 1); curve(t => [x + (t - .5) * s * .4, y + s * .12 + Math.sin(t * Math.PI) * s * .12], 8, w, col, 2); },
    spiral(x, y, s, turns = 3, w = 5, col = '#fff') { curve(t => [x + Math.cos(t * turns * 6.283) * s * t, y + Math.sin(t * turns * 6.283) * s * t], 60, w, col, 3); },
    loop(x, y, rx, ry, w = 5, col = '#fff', k = 1.85) { curve(t => [x + Math.cos(t * 6.283 * k) * rx * (1 + t * .06), y + Math.sin(t * 6.283 * k) * ry * (1 - t * .05)], 70, w, col, 5); },
    arrow(x0, y0, x1, y1, w = 5, col = '#fff') { const mx = (x0 + x1) / 2 + (y1 - y0) * .2, my = (y0 + y1) / 2 - (x1 - x0) * .2; curve(t => [(1 - t) * (1 - t) * x0 + 2 * t * (1 - t) * mx + t * t * x1, (1 - t) * (1 - t) * y0 + 2 * t * (1 - t) * my + t * t * y1], 20, w, col, 3); const a = Math.atan2(y1 - my, x1 - mx), L = 26; line([[x1 + Math.cos(a + 2.6) * L, y1 + Math.sin(a + 2.6) * L], [x1, y1], [x1 + Math.cos(a - 2.6) * L, y1 + Math.sin(a - 2.6) * L]], w, col, 2); },
    zig(x, y, len, w = 5, col = '#fff') { const p = []; for (let i = 0; i <= 14; i++) p.push([x + i / 14 * len, y + (i % 2 ? -9 : 9)]); line(p, w, col, 3); },
    scissors(x, y, s, open, rot = 0, col = '#fff', w = 5) {
      g.save(); g.translate(x, y); g.rotate(rot);
      for (const sg of [-1, 1]) { g.save(); g.rotate(sg * open * .35); line([[0, 0], [s * 1.3, sg * s * .05]], w, col, 2); curve(t => [-s * .55 + Math.cos(t * 6.283) * s * .3, sg * s * .28 + Math.sin(t * 6.283) * s * .2], 16, w, col, 2, true); line([[0, 0], [-s * .3, sg * s * .2]], w, col, 2); g.restore(); }
      g.restore();
    },
    cloudLine(x, y, s, w = 5, col = '#fff') { const p = []; const bumps = [[-.8, 0, .35], [-.4, -.35, .45], [.15, -.45, .5], [.6, -.15, .4], [.85, .1, .25]]; curve(t => { const k = t * 5, i = Math.min(4, Math.floor(k)), f = k - i, [bx, by, br] = bumps[i]; const a = Math.PI + f * Math.PI; return [x + (bx + Math.cos(a) * br * .9) * s, y + (by + Math.sin(a) * br) * s]; }, 50, w, col, 3); line([[x - s * 1.15, y + s * .1], [x + s * 1.1, y + s * .1]], w, col, 3); },
    heartless() { },
    text(str, x, y, size, font = 'RockSalt', col = '#fff', rot = 0, align = 'center') { g.save(); g.translate(J(x, 2), J(y, 2)); g.rotate(rot + (R() - .5) * .03); g.font = `${size}px ${font}`; g.textAlign = align; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(str, 0, 0); g.restore(); },
    rain(W, H, n, t, col = 'rgba(255,255,255,0.8)') { const r = rng(99); g.strokeStyle = col; g.lineWidth = 2.5; g.lineCap = 'round'; g.beginPath(); for (let i = 0; i < n; i++) { const x = r() * W, sp = 300 + r() * 200, y = ((r() * H + t * sp) % (H + 40)) - 20; g.moveTo(x, y); g.lineTo(x - 4, y + 12); } g.stroke(); },
  };
  return api;
}
