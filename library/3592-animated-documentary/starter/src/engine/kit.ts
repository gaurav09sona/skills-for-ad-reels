// Drawing kit for code-built 2D sets in the comedy-history-cartoon look: dark-brown ink outlines, flat fills with one
// cel-shadow step + soft gradients, painted light (beams, glows, floor patches), ambient occlusion bands.
// World units = 1920 x 1080 frame at zoom 1; sets draw past the edges (overscan) so the camera can move.
import { Pen } from "./pen";
import { HINK, P2, cel, Ctx, smoothC, sweep, ell, curve3 } from "./rig";
export { cel, smoothC, sweep, ell, curve3, HINK };
export type { P2, Ctx };

export const hex = (c: string) => { const n = parseInt(c.slice(1), 16); return [(n >> 16) & 255, (n >> 8) & 255, n & 255]; };
export const rgba = (c: string, a: number) => { const [r, g, b] = hex(c); return `rgba(${r},${g},${b},${a})`; };
export const lerpC = (a: string, b: string, t: number) => { const A = hex(a), B = hex(b); return "#" + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, "0")).join(""); };
export const dark = (c: string, k: number) => lerpC(c, "#1a1420", k);
export const light = (c: string, k: number) => lerpC(c, "#fff6e4", k);

/** filled closed shape with a dark-brown ink outline */
export const shape = (p: Pen, pts: P2[], fill: string | CanvasGradient | null, ol = 6, col = HINK) => {
  const g = p.g; p.path(pts, true);
  if (fill) { g.fillStyle = fill; g.fill(); }
  if (ol > 0) { g.lineJoin = "round"; g.lineWidth = ol; g.strokeStyle = col; g.stroke(); }
};
export const rect = (x0: number, y0: number, x1: number, y1: number): P2[] => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
export const rrect = (x0: number, y0: number, x1: number, y1: number, r: number): P2[] => {
  const o: P2[] = [];
  for (const [cx, cy, a] of [[x1 - r, y0 + r, -90], [x1 - r, y1 - r, 0], [x0 + r, y1 - r, 90], [x0 + r, y0 + r, 180]] as [number, number, number][])
    for (let i = 0; i <= 6; i++) o.push([cx + r * Math.cos(((a + 15 * i) * Math.PI) / 180), cy + r * Math.sin(((a + 15 * i) * Math.PI) / 180)]);
  return o;
};
/** vertical / directional gradient fill */
export const lin = (p: Pen, x0: number, y0: number, x1: number, y1: number, stops: [number, string][]) => { const gr = p.g.createLinearGradient(x0, y0, x1, y1); stops.forEach(([t, c]) => gr.addColorStop(t, c)); return gr; };
export const rad = (p: Pen, x: number, y: number, r: number, stops: [number, string][]) => { const gr = p.g.createRadialGradient(x, y, 0, x, y, r); stops.forEach(([t, c]) => gr.addColorStop(t, c)); return gr; };
/** a box with a lit face + a darker side/bottom band (cel) and outline */
export const box = (p: Pen, x0: number, y0: number, x1: number, y1: number, col: string, ol = 6, shade = 0.28) => {
  shape(p, rect(x0, y0, x1, y1), lin(p, x0, y0, x1, y1, [[0, light(col, 0.08)], [0.6, col], [1, dark(col, shade)]]), ol);
};
/** soft multiply shadow (contact / ambient occlusion) */
export const soft = (p: Pen, pts: P2[], a = 0.45, col = "#2a1e30") => { const g = p.g; g.save(); g.globalCompositeOperation = "multiply"; g.filter = "blur(10px)"; p.path(pts, true); g.fillStyle = rgba(col, a); g.fill(); g.restore(); };
/** additive light: beam polygon fading along its length */
export const beam = (p: Pen, a: P2, b: P2, w0: number, w1: number, col: string, k: number) => {
  const g = p.g; g.save(); g.globalCompositeOperation = "screen";
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), nx = -dy / L, ny = dx / L;
  const gr = g.createLinearGradient(a[0], a[1], b[0], b[1]); gr.addColorStop(0, rgba(col, k)); gr.addColorStop(1, rgba(col, 0));
  g.filter = "blur(6px)"; p.path([[a[0] + nx * w0, a[1] + ny * w0], [b[0] + nx * w1, b[1] + ny * w1], [b[0] - nx * w1, b[1] - ny * w1], [a[0] - nx * w0, a[1] - ny * w0]], true); g.fillStyle = gr; g.fill(); g.restore();
};
export const glow = (p: Pen, x: number, y: number, r: number, col: string, k: number) => { const g = p.g; g.save(); g.globalCompositeOperation = "screen"; g.fillStyle = rad(p, x, y, r, [[0, rgba(col, k)], [0.3, rgba(col, k * 0.45)], [1, rgba(col, 0)]]); g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); };
/** a lit patch on a surface (window light on the floor / wall) */
export const patch = (p: Pen, pts: P2[], col: string, k: number) => { const g = p.g; g.save(); g.globalCompositeOperation = "screen"; g.filter = "blur(4px)"; p.path(pts, true); g.fillStyle = rgba(col, k); g.fill(); g.restore(); };
export const hh = (i: number, s = 0) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); };
/** drifting dust motes inside a region */
export const dust = (p: Pen, f: number, x0: number, y0: number, x1: number, y1: number, n: number, col = "#fff0d0") => {
  const g = p.g; g.save(); g.globalCompositeOperation = "screen";
  for (let i = 0; i < n; i++) { const x = x0 + ((hh(i, 1) * (x1 - x0) + f * 0.35 + Math.sin(f / 40 + i) * 20) % (x1 - x0)), y = y0 + ((hh(i, 2) * (y1 - y0) + f * 0.25) % (y1 - y0)), r = 1.5 + hh(i, 3) * 3;
    g.fillStyle = rgba(col, 0.35 + 0.45 * Math.abs(Math.sin(f / 11 + i))); g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
  g.restore();
};

/** bold in-world lettering with an ink outline (lives in the scene, moves with the camera) */
export const label = (p: Pen, x: number, y: number, text: string, size: number, fill = "#fff6e0", o: { rot?: number; align?: CanvasTextAlign; ink?: string; font?: string; lw?: number } = {}) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(((o.rot ?? 0) * Math.PI) / 180);
  g.font = `${o.font ?? '900'} ${size}px "Arial Black", "Helvetica Neue", Impact, sans-serif`; g.textAlign = o.align ?? "center"; g.textBaseline = "middle"; g.lineJoin = "round";
  note(g, text, size, o.align ?? "center");
  const lw = o.lw ?? size * 0.2; if (lw > 0) { g.lineWidth = lw; g.strokeStyle = o.ink ?? HINK; g.strokeText(text, 0, 0); }
  g.fillStyle = fill; g.fillText(text, 0, 0); g.restore();
};
/** plain serif print (newspapers, plaques) */
export const print = (p: Pen, x: number, y: number, text: string, size: number, col = "#2a221c", o: { align?: CanvasTextAlign; weight?: string; rot?: number } = {}) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(((o.rot ?? 0) * Math.PI) / 180); g.font = `${o.weight ?? "bold"} ${size}px Georgia, "Times New Roman", serif`; g.textAlign = o.align ?? "center"; g.textBaseline = "middle"; note(g, text, size, o.align ?? "center"); g.fillStyle = col; g.fillText(text, 0, 0); g.restore();
};
/** straight in-world arrow a -> b */
export const arrow = (p: Pen, a: P2, b: P2, w: number, col: string) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, nx = -uy, ny = ux, hl = Math.min(L * 0.6, w * 2.6), hw = w * 1.9;
  const m: P2 = [b[0] - ux * hl, b[1] - uy * hl];
  shape(p, [[a[0] + nx * w / 2, a[1] + ny * w / 2], [m[0] + nx * w / 2, m[1] + ny * w / 2], [m[0] + nx * hw, m[1] + ny * hw], b, [m[0] - nx * hw, m[1] - ny * hw], [m[0] - nx * w / 2, m[1] - ny * w / 2], [a[0] - nx * w / 2, a[1] - ny * w / 2]], col, Math.max(3, w * 0.3));
};
/** pop-in scale with overshoot: 0 before `at`, 1 after `at + d` */
export const pop = (f: number, at: number, d = 8) => { const u = (f - at) / d; if (u <= 0) return 0; if (u >= 1) return 1; const s = 2.4, t = u - 1; return 1 + (s + 1) * t * t * t + s * t * t; };
export const popAt = (p: Pen, x: number, y: number, k: number, fn: () => void) => { if (k <= 0.01) return; const g = p.g; g.save(); g.translate(x, y); g.scale(k, k); g.translate(-x, -y); fn(); g.restore(); };
export const sm = (x: number) => { const u = Math.max(0, Math.min(1, x)); return u * u * (3 - 2 * u); };
/** a band of rolling water: sine top edge, filled down to y + h */
export const waveBand = (p: Pen, y: number, h: number, amp: number, len: number, ph: number, fill: string | CanvasGradient, crest?: string, cw = 5) => {
  const top: P2[] = []; for (let x = -1600; x <= 3600; x += 40) top.push([x, y + Math.sin(x / len + ph) * amp + Math.sin(x / (len * 0.37) + ph * 1.7) * amp * 0.4]);
  shape(p, [...top, [3600, y + h], [-1600, y + h]], fill, 0); if (crest) sweep(p, top, cw, cw, crest);
};
/** full-view colour wash (grade a whole set: dim, tint, flash) */
export const wash = (p: Pen, col: string, a: number, mode: GlobalCompositeOperation = "source-over") => { if (a <= 0) return; const g = p.g; g.save(); g.globalCompositeOperation = mode; g.fillStyle = rgba(col, a); g.fillRect(-3000, -3000, 9000, 9000); g.restore(); };

// ---- hand-made lettering (text is painted, chalked, stamped or engraved ON things) ----
export const F = { sign: '"Londrina Solid"', chalk: '"Caveat Brush"', stamp: '"Special Elite"', paper: '"Inter"' };
/** audit: every piece of lettering drawn this frame, as a screen-space box (checked against frame edges, subtitles, figures) */
export const AUD: { t: string; b: [number, number, number, number] }[] = [];
const note = (g: CanvasRenderingContext2D, text: string, size: number, align: string) => { if (g.globalAlpha < 0.2) return; const m = g.getTransform(), w = g.measureText(text).width, x0 = align === "left" ? 0 : align === "right" ? -w : -w / 2, hs = size * 0.4;
  const q = [[x0, -hs], [x0 + w, -hs], [x0 + w, hs], [x0, hs]].map(([x, y]) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]);
  AUD.push({ t: text, b: [Math.min(...q.map((v) => v[0])), Math.min(...q.map((v) => v[1])), Math.max(...q.map((v) => v[0])), Math.max(...q.map((v) => v[1]))] }); };
/** width available to lettering drawn inside a board (set while a board draws its contents) */
let BW = 0;
export const hand = (p: Pen, x: number, y: number, text: string, size: number, col: string, o: { rot?: number; align?: CanvasTextAlign; font?: string; sh?: string | null; sp?: number; weight?: string; maxW?: number } = {}) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(o.rot ?? 0); g.font = `${o.weight ?? ""} ${size}px ${o.font ?? F.sign}, sans-serif`; g.textAlign = o.align ?? "center"; g.textBaseline = "middle";
  (g as unknown as { letterSpacing: string }).letterSpacing = `${o.sp ?? 0}px`;
  { const mw = Math.min(o.maxW ?? 1e9, BW > 0 ? BW : 1e9), tw = g.measureText(text).width; if (tw > mw) { size = (size * mw) / tw; g.font = `${o.weight ?? ""} ${size}px ${o.font ?? F.sign}, sans-serif`; } }
  note(g, text, size, o.align ?? "center");
  if (o.sh) { g.fillStyle = o.sh; g.fillText(text, size * 0.045, size * 0.065); } g.fillStyle = col; g.fillText(text, 0, 0); g.restore();
};
/** painted wooden signboard centred on (x, y); fn draws the lettering in board-local coordinates */
export const board = (p: Pen, x: number, y: number, w: number, h: number, o: { rot?: number; ropes?: number; posts?: number } = {}, fn?: () => void) => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(o.rot ?? 0);
  if (o.ropes) for (const s of [-1, 1]) { sweep(p, [[s * w * 0.36, -h / 2 + 6], [s * w * 0.36, -h / 2 - o.ropes]], 12, 12, HINK); sweep(p, [[s * w * 0.36, -h / 2 + 6], [s * w * 0.36, -h / 2 - o.ropes]], 6, 6, "#d2b078"); }
  if (o.posts) for (const s of [-1, 1]) box(p, s * w * 0.32 - 13, h / 2 - 12, s * w * 0.32 + 13, h / 2 + o.posts, "#6a4a2e", 6);
  soft(p, rect(-w / 2 + 12, -h / 2 + 16, w / 2 + 16, h / 2 + 20), 0.4);
  shape(p, rrect(-w / 2, -h / 2, w / 2, h / 2, 10), lin(p, 0, -h / 2, 0, h / 2, [[0, "#c99b62"], [1, "#8f653a"]]), 8);
  for (let k = 1; k < 3; k++) sweep(p, [[-w / 2 + 8, -h / 2 + (k * h) / 3], [w / 2 - 8, -h / 2 + (k * h) / 3 + 3]], 2.5, 2.5, rgba("#4a2e18", 0.45));
  for (const [a, b] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) shape(p, ell(a * (w / 2 - 20), b * (h / 2 - 18), 5, 5, 8), "#3a2a20", 0);
  const prev = BW; BW = w - 76; fn?.(); BW = prev; g.restore();
};
/** paper note with a strip of tape */
export const card = (p: Pen, x: number, y: number, w: number, h: number, rot: number, fn: () => void, col = "#f3ead0") => {
  const g = p.g; g.save(); g.translate(x, y); g.rotate(rot); soft(p, rect(-w / 2 + 8, -h / 2 + 10, w / 2 + 10, h / 2 + 14), 0.35); shape(p, rect(-w / 2, -h / 2, w / 2, h / 2), col, 5);
  shape(p, rect(-40, -h / 2 - 14, 40, -h / 2 + 12), rgba("#e6d69a", 0.85), 2, rgba(HINK, 0.4)); fn(); g.restore();
};
/** thin measured line with end ticks (a draughtsman's dimension line) */
export const dimline = (p: Pen, a: P2, b: P2, col: string, w = 6) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1, nx = (-dy / L) * 26, ny = (dx / L) * 26;
  for (const [c, k] of [[HINK, w + 7], [col, w]] as [string, number][]) { sweep(p, [a, b], k, k, c); sweep(p, [[a[0] - nx, a[1] - ny], [a[0] + nx, a[1] + ny]], k, k, c); sweep(p, [[b[0] - nx, b[1] - ny], [b[0] + nx, b[1] + ny]], k, k, c); }
};

/** per-shot switches for the sets (mode, quiet, event frames in shot-local time); the compositor fills it before each draw */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const CTX: Record<string, any> = {};
