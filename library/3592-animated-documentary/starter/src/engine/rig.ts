// Characters in the "comedy history cartoon" finish (our own designs). The look:
// - white capsule heads, hard two-tone cel shadow (cool grey-blue) on the side away from the light + a soft gradient over it
// - thick dark-brown outline that swells on the shadow side and thins on the lit side
// - hair / beards / hats as dark masses with a cel shadow band, strand clumps and one light highlight band along the curve
// - small dark oval eyes or curved lid lines, thin curved brows, angular open mouths (teeth + tongue)
// - a warm rim on edges facing the key light, a soft cast shadow from the hat brim / hair onto the face
// Design canvas 600 x 1000 (soles at y = 975).
import { Pen, mix, shade } from "./pen";

export type P2 = [number, number];
export const HINK = "#1d1114";
const SKIN = "#fbfaf6", SKIN_SH = "#b8bfcf", MOUTH = "#3a1a1c", TONGUE = "#d9707a", TEETH = "#ece8e2";

export type HExpr = "neutral" | "smug" | "grin" | "happy" | "shock" | "angry" | "yell" | "worried" | "panic" | "content" | "stern" | "pout" | "laugh" | "sad" | "sneaky";
export type HOutfit = {
  jacket: string; pants: string; shoes: string; shirt?: string; tie?: string;
  hat?: "fedora" | "cap" | "none"; hatCol?: string; band?: string; hair?: string; hairStyle?: "slick" | "bald" | "tufts" | "short" | "swept" | "long" | "swoop" | "mop" | "curly" | "spiky" | "bun" | "buzz" | "ponytail" | "afro" | "combover" | "quiff";
  stache?: "pencil" | "walrus"; stacheCol?: string; glasses?: boolean; medals?: boolean; buttons?: string; belt?: string;
  build?: "lanky" | "stout" | "normal" | "slim"; headset?: boolean;
  collar?: "v" | "crew"; glassesStyle?: "round" | "rect"; frameCol?: string; leather?: boolean; lashes?: boolean; shades?: boolean; earrings?: string; lips?: string;
  /** tieLong: open jacket with a long tie hanging past the belt; pin: small flag lapel pin */
  tieLong?: boolean; pin?: boolean;
  /** v2 face : a skin tone switches on white eyes + expressive upper lids, nose, blush, bolder brows */
  skin?: string; cheeks?: string; nose?: "button" | "long" | "none" | "big" | "pointy";
  /** v2 silhouette: head shape, eye size, ears, belly, broad shoulders, leg-length multiplier (1 = default) */
  /** btn12: double-breasted coat with 12 buttons (2 x 6); crack 0 shiny tin .. 1 crumbled to dust */
  btn12?: boolean; crack?: number;
  headShape?: "capsule" | "round" | "pear" | "long" | "wide" | "square" | "tiny"; eyeK?: number; ears?: boolean; belly?: boolean; broad?: boolean; legs?: number;
};
export type HOpts = {
  expr?: HExpr; look?: number; blink?: number; talk?: number;
  l?: P2; r?: P2; prop?: "newspaper" | "papers" | "none";
  mode?: "stand" | "stroll" | "sit"; phase?: number; lean?: number; bounce?: number; shake?: number;
  /** canvas angle the key light comes FROM; rim = warm rim colour strength 0..1; key = light colour */
  light?: number; rim?: number; key?: string; seed?: number; bandage?: boolean; hideArm?: "l" | "r";
  /** articulated limbs (optional): knee/foot offsets per leg (x is mirrored: + = outward), elbow offsets per arm */
  legL?: { knee: P2; foot: P2 }; legR?: { knee: P2; foot: P2 }; elbowL?: P2; elbowR?: P2;
  /** draw props in the hands (called after the arms, with the lean rotation still active) */
  onHands?: (p: Pen, l: P2, r: P2) => void;
  /** tall proportions: longer thinner legs, upper body scaled .82 onto the raised hips, slimmer limbs */
  tall?: boolean;
  /** draw headgear on the crown (cx, crown y, head half-width), inside the body transforms */
  onHead?: (p: Pen, cx: number, top: number, hw: number) => void;
};

const rad = (d: number) => (d * Math.PI) / 180;
export const ell = (cx: number, cy: number, rx: number, ry: number, n = 40, a0 = 0, a1 = 360): P2[] => {
  const o: P2[] = []; for (let i = 0; i <= n; i++) { const a = rad(a0 + ((a1 - a0) * i) / n); o.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]); } return o;
};
const capsule = (cx: number, cy: number, rx: number, ry: number, e = 2.6, chin = 0.92, n = 72): P2[] => {
  const o: P2[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
    o.push([cx + Math.sign(c) * Math.abs(c) ** (2 / e) * rx * (s > 0 ? 1 - (1 - chin) * s : 1), cy + Math.sign(s) * Math.abs(s) ** (2 / e) * ry]);
  }
  return o;
};
export const shift = (pts: P2[], dx: number, dy: number): P2[] => pts.map(([x, y]) => [x + dx, y + dy]);
/** smooth closed curve through points (Catmull-Rom) */
export const smoothC = (pts: P2[], n = 6): P2[] => {
  const o: P2[] = [], N = pts.length;
  for (let i = 0; i < N; i++) {
    const p0 = pts[(i - 1 + N) % N], p1 = pts[i], p2 = pts[(i + 1) % N], p3 = pts[(i + 2) % N];
    for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t;
      o.push([0.5 * (2 * p1[0] + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3),
        0.5 * (2 * p1[1] + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)]); }
  }
  return o;
};
export const cent = (pts: P2[]): P2 => { let x = 0, y = 0; for (const p of pts) { x += p[0]; y += p[1]; } return [x / pts.length, y / pts.length]; };
export const ext = (pts: P2[]) => { let a = Infinity, b = -Infinity, c = Infinity, d = -Infinity; for (const [x, y] of pts) { a = Math.min(a, x); b = Math.max(b, x); c = Math.min(c, y); d = Math.max(d, y); } return Math.max(b - a, d - c) / 2; };

/** fill with hard cel shadow on the far side + soft gradient + warm rim on the lit edge, then a thick-thin ink outline */
export type Ctx = { light: number; rim: number; key: string };
export const cel = (p: Pen, pts: P2[], base: string, C: Ctx, o: { sh?: string; band?: number; ol?: number; hi?: string; hiK?: number; noRim?: boolean } = {}) => {
  const R = ext(pts), lx = Math.cos(C.light), ly = Math.sin(C.light), sh = o.sh ?? mix(shade(base, 0.68), "#3a4f9a", 0.14);
  const d = R * (o.band ?? 0.42), g = p.g;
  p.clip(pts, () => {
    p.path(pts, true); g.fillStyle = sh; g.fill();                      // shadow everywhere ...
    p.path(shift(pts, lx * d, ly * d), true); g.fillStyle = base; g.fill(); // ... then the lit shape pushed toward the light
    const [cx, cy] = cent(pts), gx = cx + lx * R * 0.6, gy = cy + ly * R * 0.6;
    const gr = g.createRadialGradient(gx, gy, R * 0.1, gx, gy, R * 2.0);
    gr.addColorStop(0, "rgba(255,250,235,0.18)"); gr.addColorStop(0.55, "rgba(255,255,255,0)"); gr.addColorStop(1, "rgba(20,24,60,0.22)");
    p.path(pts, true); g.fillStyle = gr; g.fill();
    if (o.hi) { g.globalAlpha = o.hiK ?? 0.55; p.path(shift(pts, lx * R * 0.12, ly * R * 0.12), true); g.lineWidth = R * 0.12; g.strokeStyle = o.hi; g.stroke(); g.globalAlpha = 1; }
    if (C.rim > 0 && !o.noRim) { g.globalAlpha = 0.85 * C.rim; p.path(pts, true); g.lineWidth = R * 0.16; g.strokeStyle = C.key; g.save(); p.path(shift(pts, -lx * R * 0.09, -ly * R * 0.09), true); g.clip("evenodd"); g.restore(); g.globalAlpha = 1;
      // rim = the band between the shape and itself pushed AWAY from the light
      g.save(); p.path(pts, true); g.clip(); g.beginPath(); const a = pts.map((q) => p.P(q[0], q[1])), b = shift(pts, -lx * R * 0.08, -ly * R * 0.08).map((q) => p.P(q[0], q[1]));
      a.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath(); b.reverse().forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y))); g.closePath();
      g.fillStyle = C.key; g.globalAlpha = 0.75 * C.rim; g.fill("evenodd"); g.globalAlpha = 1; g.restore(); }
  });
  p.inkRing(pts, o.ol ?? 14, C.light + Math.PI, 0.55, HINK);
};
/** sweeping tapered stroke (hair strands, folds, brows) */
export const sweep = (p: Pen, pts: P2[], w0: number, w1: number, col: string) => {
  const g = p.g; g.lineCap = "round";
  for (let i = 1; i < pts.length; i++) { const t = i / (pts.length - 1); g.lineWidth = w0 + (w1 - w0) * t; g.strokeStyle = col; g.beginPath(); const a = p.P(...pts[i - 1]), b = p.P(...pts[i]); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
};
export const curve3 = (a: P2, c: P2, b: P2, n = 10): P2[] => { const o: P2[] = []; for (let i = 0; i <= n; i++) { const t = i / n; o.push([(1 - t) ** 2 * a[0] + 2 * (1 - t) * t * c[0] + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * c[1] + t * t * b[1]]); } return o; };
/** one smooth bent limb along a polyline: ink, cool shadow, lit colour pushed toward the light (cel), soft rim */
export const limb = (p: Pen, pts: P2[], w: number, col: string, C: Ctx) => {
  const lx = Math.cos(C.light), ly = Math.sin(C.light), sm = smoothOpen(pts);
  p.stroke(sm, w + 22, HINK);
  p.stroke(sm, w, mix(shade(col, 0.66), "#3a4f9a", 0.12));
  p.stroke(sm.map(([x, y]) => [x + lx * w * 0.16, y + ly * w * 0.16] as P2), w * 0.66, col);
  if (C.rim > 0) { p.g.globalAlpha = 0.5 * C.rim; p.stroke(sm.map(([x, y]) => [x + lx * w * 0.36, y + ly * w * 0.36] as P2), w * 0.14, C.key); p.g.globalAlpha = 1; }
};
export const smoothOpen = (pts: P2[]): P2[] => { if (pts.length < 3) return pts; const o: P2[] = [pts[0]]; for (let i = 1; i < pts.length - 1; i++) { const [a, b, c] = [pts[i - 1], pts[i], pts[i + 1]]; for (let k = 1; k <= 6; k++) { const t = k / 7; o.push([(1 - t) ** 2 * (a[0] + b[0]) / 2 + 2 * (1 - t) * t * b[0] + t * t * (b[0] + c[0]) / 2, (1 - t) ** 2 * (a[1] + b[1]) / 2 + 2 * (1 - t) * t * b[1] + t * t * (b[1] + c[1]) / 2]); } } o.push(pts[pts.length - 1]); return o; };
const mitten = (p: Pen, c: P2, C: Ctx, r = 32) => cel(p, smoothC([[c[0] - r, c[1] - r * 0.3], [c[0] - r * 0.4, c[1] - r * 0.95], [c[0] + r * 0.6, c[1] - r * 0.85], [c[0] + r, c[1] - r * 0.1], [c[0] + r * 0.6, c[1] + r * 0.8], [c[0] - r * 0.5, c[1] + r * 0.85]]), SKIN, C, { sh: SKIN_SH, ol: 11, band: 0.5 });

/** v2 eye: white sclera, pupil, and an upper lid whose drop + slant carries the expression (the "smug lids" read) */
const eyeV2 = (p: Pen, x: number, y: number, side: number, s: number, e: HExpr, blink: number, lk: number, o: HOutfit) => {
  const INK = HINK, skin = o.skin!, wide = e === "shock" || e === "panic";
  const rx = (wide ? 30 : 25) * s, ry = (wide ? 35 : 29) * s, cy = y - 8 * s;
  // lid drop 0..1 and slant (+ = inner corner down: angry; - = inner corner up: worried)
  let drop = { neutral: 0.3, smug: 0.58, grin: 0.4, happy: 0.5, shock: 0, angry: 0.4, yell: 0.25, worried: 0.22, panic: 0, content: 0.62, stern: 0.5, pout: 0.5, laugh: 0.95, sad: 0.42, sneaky: 0.66 }[e] ?? 0.3;
  const slant = e === "angry" || e === "yell" ? 0.7 : e === "stern" ? 0.45 : e === "worried" || e === "panic" || e === "sad" ? -0.6 : e === "smug" ? 0.15 : e === "sneaky" ? 0.3 : 0;
  drop = Math.max(drop, Math.min(1, blink));
  if (drop > 0.92) { if (e === "laugh") sweep(p, curve3([x - rx, cy + 8 * s], [x, cy - 14 * s], [x + rx, cy + 8 * s]), 9 * s, 7 * s, INK); else sweep(p, curve3([x - rx, cy + 4 * s], [x, cy + 12 * s], [x + rx, cy + 4 * s]), 8 * s, 6 * s, INK); return; }
  const sc = ell(x, cy, rx, ry, 32);
  p.poly(sc, "#ffffff", 0);
  const px = x + lk * 0.9 + (wide ? 0 : side * -1.5 * s), py = cy + (e === "smug" || e === "content" ? 6 : 3) * s;
  p.clip(sc, () => {
    const sneak = e === "sneaky" ? side * 9 * s : 0; p.dot(px + sneak, py, (wide ? 7 : e === "angry" || e === "yell" ? 10 : 13) * s, INK); p.dot(px + 4 * s, py - 5 * s, 3.6 * s, "#ffffff");
    // upper lid (skin), its edge slanted per expression; lower lid for smug/content
    const top = cy - ry - 4 * s, edge = cy - ry + 2 * ry * drop, inner = -side, dIn = slant * ry * 0.9;
    const yIn = edge + dIn, yOut = edge - dIn * 0.4, xIn = x + inner * rx, xOut = x - inner * rx;
    const L: P2[] = [[xOut - inner * 4 * s, top], [xIn + inner * 4 * s, top], [xIn + inner * 4 * s, yIn], ...curve3([xIn, yIn], [x, (yIn + yOut) / 2 - 3 * s], [xOut, yOut], 8), [xOut - inner * 4 * s, top]];
    if (drop > 0.02 || slant !== 0) p.poly(L, mix(skin, "#000000", 0.06), 0);
    if (e === "smug" || e === "content" || e === "happy" || e === "grin") p.poly([[x - rx - 4 * s, cy + ry + 4 * s], [x + rx + 4 * s, cy + ry + 4 * s], ...curve3([x + rx, cy + ry * 0.55], [x, cy + ry * 0.25], [x - rx, cy + ry * 0.55], 8)], skin, 0);
  });
  p.poly(sc, null, 6 * s);
  // the lid line itself: thick, the main expression carrier
  const inner = -side, yIn = cy - ry + 2 * ry * drop + slant * ry * 0.9, yOut = cy - ry + 2 * ry * drop - slant * ry * 0.36;
  if (drop > 0.02 || slant !== 0) sweep(p, curve3([x + inner * (rx + 3 * s), yIn], [x, (yIn + yOut) / 2 - 4 * s], [x - inner * (rx + 6 * s), yOut - 2 * s]), 9 * s, 7 * s, INK);
  else sweep(p, curve3([x - rx - 2 * s, cy - ry * 0.2], [x, cy - ry - 7 * s], [x + rx + 2 * s, cy - ry * 0.2]), 8 * s, 6 * s, INK);
  void o;
};
/** v2 mouths: big readable shapes per expression + extras (sweat drop, anger vein, tears) */
const mouthV2 = (p: Pen, mx: number, my: number, s: number, e: HExpr, talk: number, o: HOutfit) => {
  const INK = HINK, ol = 8 * s, inside = (pts: P2[], tongue = true, top = true, bot = false) => { p.poly(pts, MOUTH, 0); p.clip(pts, () => {
    const [x0, y0, x1, y1] = pts.reduce((a, [x, y]) => [Math.min(a[0], x), Math.min(a[1], y), Math.max(a[2], x), Math.max(a[3], y)], [1e9, 1e9, -1e9, -1e9]);
    if (tongue) p.ell((x0 + x1) / 2 + 6 * s, y1 - 2 * s, (x1 - x0) * 0.32, (y1 - y0) * 0.36, TONGUE, 0);
    if (top) p.poly([[x0 - 4, y0 - 4], [x1 + 4, y0 - 4], [x1 + 4, y0 + Math.min(16 * s, (y1 - y0) * 0.3)], [x0 - 4, y0 + Math.min(16 * s, (y1 - y0) * 0.3)]], TEETH, 0);
    if (bot) p.poly([[x0 - 4, y1 - Math.min(14 * s, (y1 - y0) * 0.26)], [x1 + 4, y1 - Math.min(14 * s, (y1 - y0) * 0.26)], [x1 + 4, y1 + 4], [x0 - 4, y1 + 4]], TEETH, 0); });
    p.g.lineJoin = "round"; p.path(pts, true); p.g.lineWidth = ol; p.g.strokeStyle = INK; p.g.stroke(); };
  const t = Math.max(talk, 0);
  if (e === "grin" || e === "happy" || e === "laugh") { const w = (e === "laugh" ? 50 : 42) * s, h = (e === "laugh" ? 50 : 34 + 10 * t) * s;
    inside([[mx - w, my - 10 * s], ...curve3([mx - w, my - 10 * s], [mx, my - 18 * s], [mx + w, my - 12 * s], 8), ...curve3([mx + w, my - 12 * s], [mx + w * 0.6, my + h], [mx - w * 0.7, my + h * 0.9], 10)], true, true, e === "laugh");
    for (const sd of [-1, 1]) sweep(p, curve3([mx + sd * (w + 2 * s), my - 26 * s], [mx + sd * (w + 12 * s), my - 12 * s], [mx + sd * (w + 4 * s), my + 2 * s]), 6 * s, 3 * s, INK); }
  else if (e === "shock" || e === "panic") { const w = (e === "panic" ? 30 : 22) * s, h = (e === "panic" ? 46 : 38) * s; inside(ell(mx, my + h * 0.4, w, h, 24), true, e === "panic", false); }
  else if (e === "yell") { const w = 48 * s, h = 50 * s; inside([[mx - w, my - 14 * s], [mx + w, my - 20 * s], [mx + w * 0.75, my + h], [mx - w * 0.7, my + h * 0.95]], true, true, true); }
  else if (e === "angry") { const w = 40 * s, h = (24 + 10 * t) * s, pts: P2[] = [[mx - w, my - 4 * s], [mx + w, my - 6 * s], [mx + w * 0.92, my + h], [mx - w * 0.92, my + h]];
    p.poly(pts, TEETH, ol); for (const k of [-0.5, 0, 0.5]) p.stroke([[mx + w * k, my - 4 * s], [mx + w * k, my + h]], 4 * s, INK); p.stroke([[mx - w, my + h * 0.5], [mx + w, my + h * 0.45]], 4 * s, INK); }
  else if (t > 0.15) inside([[mx - 26 * s, my - 6 * s], [mx + 28 * s, my - 8 * s], [mx + 20 * s, my + (10 + 26 * t) * s], [mx - 18 * s, my + (10 + 24 * t) * s]], true, true, false);
  else if (e === "smug" || e === "sneaky") { sweep(p, curve3([mx - 30 * s, my + 6 * s], [mx + 8 * s, my + 12 * s], [mx + 36 * s, my - 14 * s]), 9 * s, 6 * s, o.lips ?? INK); sweep(p, curve3([mx + 32 * s, my - 22 * s], [mx + 42 * s, my - 14 * s], [mx + 38 * s, my - 4 * s]), 5 * s, 2 * s, INK); }
  else if (e === "content") sweep(p, curve3([mx - 34 * s, my - 4 * s], [mx, my + 18 * s], [mx + 34 * s, my - 6 * s]), 9 * s, 8 * s, o.lips ?? INK);
  else if (e === "sad" || e === "worried") { sweep(p, curve3([mx - 30 * s, my + 16 * s], [mx, my - 8 * s], [mx + 30 * s, my + 16 * s]), 9 * s, 7 * s, INK); if (e === "worried") sweep(p, curve3([mx - 30 * s, my + 16 * s], [mx - 14 * s, my + 10 * s], [mx, my + 14 * s]), 1, 1, INK); }
  else if (e === "stern") sweep(p, curve3([mx - 30 * s, my + 8 * s], [mx, my + 2 * s], [mx + 30 * s, my + 10 * s]), 9 * s, 8 * s, INK);
  else if (e === "pout") { p.ell(mx, my + 2 * s, 17 * s, 12 * s, "#e2b4b0", 7 * s); p.ell(mx, my + 2 * s, 6 * s, 4 * s, MOUTH, 0); }
  else sweep(p, curve3([mx - 20 * s, my + 2 * s], [mx, my + 8 * s], [mx + 20 * s, my]), 8 * s, 7 * s, o.lips ?? INK);
  // extras
  if (e === "worried" || e === "panic" || e === "sad") { const dx = mx + 112 * s, dy = my - 150 * s; p.poly(smoothC([[dx, dy - 26 * s], [dx + 14 * s, dy + 4 * s], [dx, dy + 16 * s], [dx - 14 * s, dy + 4 * s]], 4), "#bfe6ff", 5 * s); }
  if (e === "angry" || e === "yell") { const vx = mx + 70 * s, vy = my - 196 * s; for (const [a, b] of [[[-1, -1], [-0.3, -0.3]], [[1, -1], [0.3, -0.3]], [[-1, 1], [-0.3, 0.3]], [[1, 1], [0.3, 0.3]]] as [P2, P2][]) sweep(p, curve3([vx + a[0] * 18 * s, vy + a[1] * 18 * s], [vx + b[0] * 4 * s, vy + b[1] * 18 * s], [vx + b[0] * 18 * s, vy + b[1] * 4 * s]), 7 * s, 5 * s, "#d8343a"); }
  if (e === "sad") for (const sd of [-1, 1]) sweep(p, [[mx + sd * 46 * s, my - 48 * s], [mx + sd * 50 * s, my - 10 * s], [mx + sd * 46 * s, my + 20 * s]], 8 * s, 4 * s, "rgba(140,200,255,0.85)");
};
// ---------------- faces ----------------
const face = (p: Pen, cx: number, cy: number, s: number, o: HOutfit, op: HOpts) => {
  const e = op.expr ?? "neutral", lk = (op.look ?? 0) * 16 * s, blink = op.blink ?? 0, talk = op.talk ?? 0;
  const ex = 46 * s, ey = cy + 20 * s, by = cy - 26 * s, INK = HINK;
  for (const side of [-1, 1]) {
    const x = cx + side * ex + lk, y = ey;
    const v2 = !!o.skin && !o.shades;
    if (v2) eyeV2(p, x, y, side, s * (o.eyeK ?? 1), e, blink, lk, o);
    else if (o.shades) { p.poly(smoothC([[x - 34 * s, y - 20 * s], [x + 34 * s, y - 22 * s], [x + 30 * s, y + 14 * s], [x, y + 22 * s], [x - 30 * s, y + 14 * s]], 4), "#16151c", 7 * s);
      sweep(p, [[x - 20 * s, y - 10 * s], [x - 4 * s, y - 14 * s]], 6 * s, 3 * s, "rgba(255,255,255,0.55)"); }
    else if (blink > 0.6 || e === "content" || e === "happy") p.arc(x, y + 4 * s, 19 * s, 12 * s, 200, 340, 8 * s, INK);
    else if (e === "shock" || e === "panic") { p.ell(x, y - 6 * s, 20 * s, 25 * s, "#ffffff", 7 * s); p.dot(x + lk * 0.3, y - 4 * s, 8 * s, INK); }
    else if (e === "smug" || e === "pout") { p.ell(x, y + 2 * s, 12 * s, 9 * s, INK, 0); p.stroke([[x - 20 * s, y - 6 * s], [x + 20 * s, y - 4 * s]], 8 * s, INK); }
    else if (e === "grin") p.arc(x, y + 6 * s, 18 * s, 12 * s, 200, 340, 8 * s, INK);
    else if (e === "angry" || e === "yell" || e === "stern") { p.ell(x, y + 2 * s, 11 * s, 9 * s, INK, 0); }
    else p.ell(x, y, 11 * s, 13 * s, INK, 0); // neutral / worried: small dark oval
    if (o.lashes && !o.shades) { const ly0 = e === "shock" || e === "panic" ? y - 26 * s : y - 8 * s; sweep(p, [[x + side * 12 * s, ly0], [x + side * 26 * s, ly0 - 12 * s]], 6 * s, 2 * s, INK); sweep(p, [[x + side * 16 * s, ly0 + 6 * s], [x + side * 30 * s, ly0 - 2 * s]], 5 * s, 2 * s, INK); }
    // brows: thin tapered curves
    const tilt = e === "angry" || e === "yell" || e === "stern" ? 0.42 : e === "worried" || e === "panic" ? -0.38 : e === "shock" ? -0.1 : e === "smug" ? 0.15 : e === "pout" ? 0.3 : 0;
    const yb = (v2 ? by - 16 * s : by) - (e === "shock" || e === "panic" ? 20 * s : 0) + (e === "angry" || e === "yell" ? 8 * s : 0);
    const tk = v2 ? (e === "sad" ? -0.55 : e === "laugh" ? -0.1 : e === "sneaky" ? 0.3 : tilt) * 1.6 : tilt;
    const inner: P2 = [x - side * 22 * s, yb + tk * 18 * s], outer: P2 = [x + side * 24 * s, yb - tk * 18 * s];
    if (!(o.hat === "cap" && yb < cy - 40 * s)) sweep(p, curve3(inner, [x, yb - 9 * s], outer), (v2 ? 15 : 10) * s, (v2 ? 8 : 5) * s, o.hair && v2 ? mix(o.hair, HINK, 0.5) : INK);
    if (o.glasses && o.glassesStyle === "rect") { const fc = o.frameCol ?? "#2a2630", fw = 34 * s, fh = 25 * s, fy = y - 2 * s;
      p.g.save(); p.g.globalAlpha = 0.16; p.poly(smoothC([[x - fw, fy - fh], [x + fw, fy - fh], [x + fw, fy + fh], [x - fw, fy + fh]], 3), "#cfe4ff", 0); p.g.restore();
      p.path(smoothC([[x - fw, fy - fh], [x + fw, fy - fh], [x + fw, fy + fh], [x - fw, fy + fh]], 3), true); p.g.lineWidth = 7 * s; p.g.strokeStyle = fc; p.g.stroke();
      sweep(p, [[x - fw * 0.6, fy - fh * 0.55], [x - fw * 0.15, fy - fh * 0.75]], 5 * s, 2 * s, "rgba(255,255,255,0.7)");
      p.stroke([[x + side * fw, fy - fh * 0.4], [x + side * (fw + 26 * s), fy - fh * 0.6]], 6 * s, fc); }
    else if (o.glasses) p.ell(x, y, 30 * s, 27 * s, null, 6 * s);
  }
  if (o.skin) { // nose + blush
    if (o.cheeks !== "none") for (const sd of [-1, 1]) { const g = p.g, [qx, qy] = p.P(cx + sd * 78 * s + lk * 0.5, ey + 40 * s), gr = g.createRadialGradient(qx, qy, 1, qx, qy, 34 * s);
      gr.addColorStop(0, o.cheeks ?? "rgba(240,120,120,0.55)"); gr.addColorStop(1, "rgba(240,120,120,0)"); g.fillStyle = gr; g.beginPath(); g.ellipse(qx, qy, 36 * s, 24 * s, 0, 0, Math.PI * 2); g.fill(); }
    const nx = cx + lk * 0.75, ny = ey + 30 * s;
    if (o.nose === "big") { const nb = ell(nx + 4 * s, ny + 4 * s, 26 * s, 22 * s, 24); p.poly(nb, mix(o.skin, "#c0605a", 0.22), 7 * s); sweep(p, [[nx - 4 * s, ny - 4 * s], [nx + 6 * s, ny - 8 * s]], 6 * s, 3 * s, "rgba(255,255,255,0.6)"); }
    else if (o.nose === "pointy") p.poly([[nx - 6 * s, ny - 30 * s], [nx + 38 * s, ny + 10 * s], [nx - 6 * s, ny + 14 * s]], o.skin, 7 * s);
    else if (o.nose === "long") sweep(p, curve3([nx + 2 * s, ny - 26 * s], [nx + 26 * s, ny + 10 * s], [nx - 6 * s, ny + 12 * s]), 7 * s, 6 * s, HINK);
    else if (o.nose !== "none") sweep(p, curve3([nx + 8 * s, ny - 6 * s], [nx + 20 * s, ny + 10 * s], [nx - 4 * s, ny + 12 * s]), 7 * s, 6 * s, HINK);
  }
  if (o.shades) p.stroke([[cx - ex + 30 * s + lk, ey - 14 * s], [cx + ex - 30 * s + lk, ey - 14 * s]], 6 * s, "#16151c");
  if (o.glasses && o.glassesStyle === "rect") p.stroke(curve3([cx - ex + 34 * s + lk, ey - 10 * s], [cx + lk, ey - 18 * s], [cx + ex - 34 * s + lk, ey - 10 * s], 6), 6 * s, o.frameCol ?? "#2a2630");
  else if (o.glasses) p.stroke([[cx - ex + 30 * s + lk, ey - 6 * s], [cx + ex - 30 * s + lk, ey - 6 * s]], 6 * s, INK);
  // mouth: angular open shapes with teeth + tongue, or curves
  const mx = cx + lk * 0.6, my = cy + (o.stache === "walrus" ? 86 : 74) * s;
  const open = e === "yell" || e === "panic" || e === "shock" ? 1 : talk;
  if (o.skin) mouthV2(p, mx, my + (o.stache === "walrus" ? 22 : 0) * s, s, e, talk, o);
  else if (open > 0.15) {
    const big = e === "yell" || e === "panic", w = (big ? 44 : 26 + 6 * open) * s, h = (big ? 46 : 12 + 24 * open) * s;
    const pts: P2[] = [[mx - w, my - h * 0.4], [mx + w * 1.05, my - h * 0.5], [mx + w * 0.7, my + h * 0.6], [mx - w * 0.55, my + h * 0.55]];
    p.poly(pts, MOUTH, 0); p.clip(pts, () => { p.ell(mx + 4 * s, my + h * 0.65, w * 0.75, h * 0.42, TONGUE, 0); if (h > 18 * s) p.poly([[mx - w, my - h * 0.4], [mx + w * 1.05, my - h * 0.5], [mx + w, my - h * 0.18], [mx - w, my - h * 0.12]], TEETH, 0); });
    p.g.lineJoin = "round"; p.path(pts, true); p.g.lineWidth = 8 * s; p.g.strokeStyle = HINK; p.g.stroke();
  } else if (e === "grin" || e === "happy" || e === "content") {
    const w = 34 * s, pts: P2[] = [[mx - w, my - 6 * s], [mx + w, my - 8 * s], ...ell(mx, my - 6 * s, w, 22 * s, 16, 0, 180).reverse()];
    p.poly(pts, MOUTH, 0); p.clip(pts, () => p.ell(mx, my + 14 * s, w * 0.6, 10 * s, TONGUE, 0)); p.path(pts, true); p.g.lineWidth = 8 * s; p.g.strokeStyle = HINK; p.g.stroke();
  } else if (e === "pout") { p.ell(mx, my + 2 * s, 17 * s, 12 * s, "#e2b4b0", 7 * s); p.ell(mx, my + 2 * s, 6 * s, 4 * s, MOUTH, 0); } // pursed lips
  else if (e === "smug") sweep(p, curve3([mx - 24 * s, my + 2 * s], [mx + 6 * s, my + 6 * s], [mx + 28 * s, my - 10 * s]), 8 * s, 6 * s, o.lips ?? HINK);
  else if (e === "angry" || e === "stern" || e === "worried") sweep(p, curve3([mx - 20 * s, my + 8 * s], [mx, my - 4 * s], [mx + 20 * s, my + 8 * s]), 8 * s, 7 * s, HINK);
  else sweep(p, [[mx - 14 * s, my], [mx + 14 * s, my - 1 * s]], 8 * s, 7 * s, o.lips ?? HINK);
  // moustaches
  const C: Ctx = { light: op.light ?? rad(-120), rim: op.rim ?? 0.4, key: op.key ?? "#ffd9a0" };
  if (o.stache === "pencil") sweep(p, [[mx - 30 * s, my - 16 * s], [mx - 8 * s, my - 22 * s], [mx + 8 * s, my - 22 * s], [mx + 30 * s, my - 16 * s]], 7 * s, 5 * s, o.stacheCol ?? HINK);
  if (o.stache === "walrus") {
    const c = o.stacheCol ?? "#d6d6d8", up = e === "shock" ? -22 * s : 0;
    const pts = smoothC([[mx, my - 30 * s], [mx + 56 * s, my - 30 * s + up], [mx + 92 * s, my - 2 * s + up * 1.5], [mx + 80 * s, my + 22 * s + up], [mx + 40 * s, my + 8 * s], [mx, my + 6 * s], [mx - 40 * s, my + 8 * s], [mx - 80 * s, my + 22 * s + up], [mx - 92 * s, my - 2 * s + up * 1.5], [mx - 56 * s, my - 30 * s + up]], 5);
    cel(p, pts, c, C, { sh: "#9ea2b2", ol: 9 * s, band: 0.3 });
    for (const sd of [-1, 1]) for (let k = 0; k < 3; k++) sweep(p, curve3([mx + sd * (14 + k * 16) * s, my - 20 * s], [mx + sd * (30 + k * 20) * s, my - 8 * s], [mx + sd * (40 + k * 18) * s, my + 6 * s + up * 0.4]), 4 * s, 2 * s, "#8a8e9c");
  }
};

const V2HAIR = ["mop", "curly", "spiky", "bun", "buzz", "ponytail", "afro", "combover", "quiff"];
/** v2 hairstyles. back=true: the parts behind the head (afro mass, bun, ponytail); back=false: the front over the head */
const hairV2 = (p: Pen, o: HOutfit, cx: number, top: number, hw: number, C: Ctx, back: boolean) => {
  const st = o.hairStyle ?? "short", c = o.hair ?? "#3a2a22", X = (k: number) => cx + hw * k;
  if (!V2HAIR.includes(st)) return;
  const cap = (dip = 70, lift = 18) => smoothC([[X(-1.03), top + 120], [X(-1.0), top + 20], [X(-0.6), top - lift], [X(0), top - lift - 10], [X(0.6), top - lift], [X(1.0), top + 20], [X(1.03), top + 120], [X(0.86), top + dip], [X(0.3), top + dip - 14], [X(-0.3), top + dip - 10], [X(-0.86), top + dip]], 6);
  if (back) {
    if (st === "afro") { const pts: P2[] = []; for (let i = 0; i < 26; i++) { const a = (i / 26) * Math.PI * 2, r = 1 + 0.07 * Math.sin(i * 2.3); pts.push([cx + Math.cos(a) * hw * 1.36 * r, top + 90 + Math.sin(a) * hw * 1.22 * r]); } hairMass(p, smoothC(pts, 4), c, C, []);
      for (let i = 0; i < 18; i++) { const a = i * 2.4, rr = 0.5 + (i % 5) * 0.2; p.arc(cx + Math.cos(a) * hw * rr, top + 60 + Math.sin(a) * hw * rr * 0.9, 16, 12, 200, 340, 4, mix(shade(c, 0.6), "#000", 0.1)); } }
    if (st === "bun") { cel(p, ell(cx, top - 44, hw * 0.46, hw * 0.4, 24), c, C, { sh: shade(c, 0.6), band: 0.3, ol: 11, hi: mix(c, "#fff4dc", 0.4), hiK: 0.6 }); sweep(p, curve3([X(-0.3), top - 50], [cx, top - 74], [X(0.3), top - 40]), 6, 2, shade(c, 0.6)); }
    if (st === "ponytail") hairMass(p, smoothC([[X(0.7), top + 40], [X(1.25), top + 60], [X(1.55), top + 180], [X(1.4), top + 330], [X(1.15), top + 240], [X(0.95), top + 120]], 5), c, C, [[[X(1.1), top + 80], [X(1.4), top + 180], [X(1.3), top + 300]]]);
    return;
  }
  if (st === "buzz") { p.g.globalAlpha = 0.85; hairMass(p, cap(46, 6), c, C, []); p.g.globalAlpha = 1; return; }
  if (st === "mop") { const pts = smoothC([[X(-1.1), top + 170], [X(-1.12), top + 40], [X(-0.7), top - 30], [X(0), top - 44], [X(0.7), top - 30], [X(1.12), top + 40], [X(1.1), top + 170], [X(0.95), top + 120], [X(0.78), top + 140], [X(0.6), top + 104], [X(0.36), top + 132], [X(0.12), top + 100], [X(-0.12), top + 130], [X(-0.36), top + 100], [X(-0.6), top + 128], [X(-0.8), top + 104], [X(-0.96), top + 140]], 5);
    hairMass(p, pts, c, C, [[[X(-0.6), top + 100], [X(-0.5), top + 20], [X(-0.2), top - 20]], [[X(0.1), top + 96], [X(0.15), top + 20], [X(0.4), top - 24]], [[X(0.7), top + 110], [X(0.7), top + 40], [X(0.9), top]]]); return; }
  if (st === "curly" || st === "afro") { hairMass(p, cap(62, 22), c, C, []); for (let i = 0; i < 9; i++) { const k = -0.95 + i * 0.237, yy = top + 30 + Math.abs(k) ** 2 * 40 + (i % 2) * 10; cel(p, ell(X(k), yy, hw * 0.22, hw * 0.2, 16), c, C, { sh: shade(c, 0.6), band: 0.3, ol: 9, hi: mix(c, "#fff4dc", 0.35), hiK: 0.5 }); } return; }
  if (st === "spiky") { const pts: P2[] = [[X(-1.03), top + 110], [X(-1.02), top + 30]]; const tips: [number, number][] = [[-0.85, -40], [-0.42, -78], [0.05, -92], [0.5, -80], [0.92, -46]];
    tips.forEach(([k, h], i) => { pts.push([X(k - 0.2), top + 4 - (i === 0 ? 0 : 10)], [X(k + 0.08), top + h]); }); pts.push([X(1.02), top + 30], [X(1.03), top + 110], [X(0.6), top + 64], [X(-0.6), top + 64]);
    hairMass(p, smoothC(pts, 2), c, C, [[[X(-0.4), top + 50], [X(-0.4), top - 10], [X(-0.35), top - 60]], [[X(0.3), top + 50], [X(0.25), top - 10], [X(0.45), top - 64]]]); return; }
  if (st === "combover") { hairMass(p, smoothC([[X(-1.03), top + 120], [X(-1.0), top + 50], [X(-0.6), top + 10], [X(0.2), top - 4], [X(0.95), top + 30], [X(1.04), top + 110], [X(0.9), top + 70], [X(0.3), top + 36], [X(-0.5), top + 56], [X(-0.9), top + 86]], 5), c, C, [[[X(-0.8), top + 50], [X(0), top + 6], [X(0.9), top + 50]], [[X(-0.7), top + 70], [X(0.1), top + 26], [X(0.8), top + 70]]]); return; }
  if (st === "quiff") { hairMass(p, smoothC([[X(-1.03), top + 120], [X(-1.0), top + 20], [X(-0.6), top - 20], [X(-0.1), top - 70], [X(0.5), top - 96], [X(1.0), top - 70], [X(1.1), top - 20], [X(1.03), top + 120], [X(0.86), top + 70], [X(0.2), top + 40], [X(-0.86), top + 66]], 6), c, C, [[[X(-0.5), top + 40], [X(0.1), top - 40], [X(0.8), top - 70]], [[X(0), top + 40], [X(0.5), top - 30], [X(1.0), top - 40]]]); return; }
  // bun / ponytail front: a sleek pulled-back cap
  hairMass(p, cap(58, 14), c, C, [[[X(-0.8), top + 50], [X(-0.2), top - 6], [X(0.7), top + 10]], [[X(-0.6), top + 60], [X(0.2), top + 10], [X(0.9), top + 40]]]);
};
// ---------------- hair / hats ----------------
const hairMass = (p: Pen, pts: P2[], col: string, C: Ctx, strands: [P2, P2, P2][]) => {
  cel(p, pts, col, C, { sh: mix(shade(col, 0.55), "#1a1830", 0.2), band: 0.32, hi: mix(col, "#fff4dc", 0.45), hiK: 0.6 });
  p.clip(pts, () => strands.forEach(([a, c, b]) => sweep(p, curve3(a, c, b), 7, 2, mix(shade(col, 0.55), "#000000", 0.1))));
  p.inkRing(pts, 13, C.light + Math.PI, 0.55, HINK);
};
const hair = (p: Pen, o: HOutfit, cx: number, top: number, hw: number, C: Ctx) => {
  const st = o.hairStyle ?? "short", c = o.hair ?? "#3a2a22";
  if (st === "bald" || st === "swept" || st === "long" || st === "swoop" || V2HAIR.includes(st)) return;
  if (st === "tufts") { for (const s of [-1, 1]) hairMass(p, smoothC([[cx + s * hw * 0.9, top + 110], [cx + s * hw * 1.18, top + 120], [cx + s * hw * 1.24, top + 170], [cx + s * hw * 1.08, top + 214], [cx + s * hw * 0.92, top + 190]], 5), c, C, [[[cx + s * hw * 0.98, top + 130], [cx + s * hw * 1.14, top + 160], [cx + s * hw * 1.0, top + 200]]]); return; }
  if (st === "slick") {
    const pts = smoothC([[cx - hw * 1.02, top + 120], [cx - hw * 0.96, top + 30], [cx - hw * 0.4, top - 8], [cx + hw * 0.4, top - 4], [cx + hw * 0.98, top + 40], [cx + hw * 1.02, top + 116], [cx + hw * 0.7, top + 64], [cx + hw * 0.1, top + 76], [cx - hw * 0.6, top + 92]], 6);
    hairMass(p, pts, c, C, [[[cx - hw * 0.8, top + 50], [cx - hw * 0.2, top + 10], [cx + hw * 0.6, top + 30]], [[cx - hw * 0.7, top + 80], [cx, top + 40], [cx + hw * 0.8, top + 70]], [[cx - hw * 0.3, top + 20], [cx + hw * 0.3, top + 6], [cx + hw * 0.9, top + 60]]]);
    return;
  }
  hairMass(p, smoothC([[cx - hw * 1.04, top + 100], [cx - hw * 0.9, top + 10], [cx, top - 14], [cx + hw * 0.9, top + 10], [cx + hw * 1.04, top + 100], [cx, top + 70]], 6), c, C, [[[cx - hw * 0.6, top + 40], [cx, top + 4], [cx + hw * 0.6, top + 40]]]);
};
/** swept-back volume (drawn over the head) */
const hairSwept = (p: Pen, o: HOutfit, cx: number, top: number, hw: number, C: Ctx) => {
  const c = o.hair ?? "#8a8894";
  // close-cropped sides that hug the head, a big swept-back wave on top that swoops to his left
  const pts = smoothC([[cx - hw * 0.99, top + 150], [cx - hw * 1.03, top + 70], [cx - hw * 0.96, top + 0], [cx - hw * 0.78, top - 46], [cx - hw * 0.4, top - 84], [cx + hw * 0.08, top - 104],
    [cx + hw * 0.5, top - 96], [cx + hw * 0.86, top - 62], [cx + hw * 1.0, top - 6], [cx + hw * 1.03, top + 70], [cx + hw * 0.99, top + 150],
    [cx + hw * 0.93, top + 104], [cx + hw * 0.84, top + 56], [cx + hw * 0.5, top + 30], [cx + hw * 0.1, top + 22], [cx - hw * 0.34, top + 26], [cx - hw * 0.76, top + 50], [cx - hw * 0.93, top + 104]], 7);
  hairMass(p, pts, c, C, [[[cx - hw * 0.5, top + 30], [cx - hw * 0.62, top - 20], [cx - hw * 0.3, top - 70]], [[cx + hw * 0.05, top + 22], [cx - hw * 0.12, top - 40], [cx + hw * 0.2, top - 90]],
    [[cx + hw * 0.55, top + 34], [cx + hw * 0.4, top - 20], [cx + hw * 0.7, top - 64]]]);
  p.clip(pts, () => { const g = p.g;
    const gr = g.createLinearGradient(...p.P(cx, top - 100), ...p.P(cx, top + 40)); gr.addColorStop(0, "rgba(28,26,38,0.42)"); gr.addColorStop(1, "rgba(28,26,38,0)"); g.fillStyle = gr; p.path(pts, true); g.fill();
    g.globalAlpha = 0.6; for (const sd of [-1, 1]) sweep(p, curve3([cx + sd * hw * 0.97, top + 140], [cx + sd * hw * 1.0, top + 60], [cx + sd * hw * 0.86, top - 4]), 20, 10, "#d6d4de"); // silver sides
    g.globalAlpha = 0.5; sweep(p, curve3([cx - hw * 0.24, top + 20], [cx - hw * 0.36, top - 34], [cx - hw * 0.12, top - 86]), 12, 3, "#ecebf2"); g.globalAlpha = 1; });
};
/** voluminous swept-over blond hair: side wings flaring over the ears, a big wave on top, a fringe that swoops forward and curls down over the forehead */
const hairSwoop = (p: Pen, o: HOutfit, cx: number, top: number, hw: number, C: Ctx) => {
  const c = o.hair ?? "#e6b84c", X = (k: number) => cx + hw * k;
  // back/top mass with swept-back side wings
  const pts = smoothC([[X(-1.0), top + 160], [X(-1.15), top + 96], [X(-1.13), top + 20], [X(-0.9), top - 52], [X(-0.5), top - 98], [X(0), top - 114], [X(0.5), top - 106], [X(0.95), top - 72],
    [X(1.1), top - 20], [X(1.08), top + 60], [X(1.03), top + 160], [X(0.94), top + 110], [X(0.82), top + 50], [X(0.3), top + 52], [X(-0.4), top + 82], [X(-0.86), top + 102], [X(-0.95), top + 130]], 7);
  hairMass(p, pts, c, C, [[[X(-1.04), top + 140], [X(-1.12), top + 60], [X(-0.86), top - 30]], [[X(-0.7), top + 40], [X(-0.6), top - 60], [X(0.1), top - 96]], [[X(0.98), top + 140], [X(1.06), top + 60], [X(0.9), top - 40]]]);
  // the famous front roll: a thick wave across the forehead, rising left -> right into a curl that overhangs the right side
  const roll = smoothC([[X(-0.98), top + 70], [X(-0.5), top + 8], [X(0.2), top - 42], [X(0.8), top - 66], [X(1.22), top - 58], [X(1.44), top - 20], [X(1.42), top + 32], [X(1.27), top + 54],
    [X(1.17), top + 30], [X(0.9), top + 36], [X(0.4), top + 52], [X(-0.2), top + 78], [X(-0.7), top + 106], [X(-0.97), top + 118]], 6);
  hairMass(p, roll, c, C, [[[X(-0.8), top + 84], [X(0), top + 10], [X(1.0), top - 20]], [[X(-0.4), top + 80], [X(0.4), top + 30], [X(1.2), top + 6]], [[X(0.2), top - 20], [X(0.9), top - 50], [X(1.36), top - 6]]]);
  p.clip(roll, () => { const g = p.g;
    g.globalAlpha = 0.55; sweep(p, curve3([X(-0.7), top + 50], [X(0.2), top - 34], [X(1.3), top - 30]), 20, 6, "#fff2c4"); // glossy crest of the wave
    g.globalAlpha = 1; });
  p.clip(pts, () => { p.g.globalAlpha = 0.35; sweep(p, curve3([X(-0.6), top - 50], [X(-0.1), top - 96], [X(0.6), top - 90]), 16, 4, "#fff6d8"); p.g.globalAlpha = 1; });
};
/** long hair: the back mass falls to the shoulders (drawn behind the head) */
const hairLongBack = (p: Pen, o: HOutfit, cx: number, top: number, hw: number, C: Ctx) => {
  const c = o.hair ?? "#17141a";
  const pts = smoothC([[cx - hw * 1.06, top + 40], [cx - hw * 0.7, top - 26], [cx, top - 38], [cx + hw * 0.7, top - 26], [cx + hw * 1.06, top + 40], [cx + hw * 1.2, top + 250],
    [cx + hw * 1.32, top + 420], [cx + hw * 1.0, top + 452], [cx + hw * 0.6, top + 430], [cx - hw * 0.6, top + 430], [cx - hw * 1.0, top + 452], [cx - hw * 1.32, top + 420], [cx - hw * 1.2, top + 250]], 6);
  hairMass(p, pts, c, C, [[[cx - hw * 1.1, top + 120], [cx - hw * 1.24, top + 300], [cx - hw * 1.1, top + 430]], [[cx + hw * 1.1, top + 120], [cx + hw * 1.24, top + 300], [cx + hw * 1.1, top + 430]],
    [[cx - hw * 0.95, top + 200], [cx - hw * 1.05, top + 330], [cx - hw * 0.85, top + 440]], [[cx + hw * 0.95, top + 200], [cx + hw * 1.05, top + 330], [cx + hw * 0.85, top + 440]]]);
};
/** long hair: side-parted fringe + face-framing locks (drawn over the head) */
const hairLongFront = (p: Pen, o: HOutfit, cx: number, top: number, hw: number, C: Ctx) => {
  const c = o.hair ?? "#17141a";
  const pts = smoothC([[cx - hw * 1.06, top + 250], [cx - hw * 1.04, top + 40], [cx - hw * 0.55, top - 16], [cx + hw * 0.4, top - 12], [cx + hw * 1.02, top + 50], [cx + hw * 1.08, top + 270],
    [cx + hw * 0.9, top + 200], [cx + hw * 0.82, top + 100], [cx + hw * 0.35, top + 74], [cx - hw * 0.25, top + 118], [cx - hw * 0.8, top + 128], [cx - hw * 0.9, top + 210]], 6);
  hairMass(p, pts, c, C, [[[cx - hw * 0.9, top + 110], [cx - hw * 0.5, top + 20], [cx + hw * 0.2, top + 10]], [[cx - hw * 0.4, top + 100], [cx + hw * 0.1, top + 30], [cx + hw * 0.7, top + 40]],
    [[cx + hw * 0.95, top + 90], [cx + hw * 1.0, top + 170], [cx + hw * 0.97, top + 250]], [[cx - hw * 0.97, top + 140], [cx - hw * 0.98, top + 200], [cx - hw * 0.97, top + 240]]]);
};
const hatOn = (p: Pen, o: HOutfit, cx: number, top: number, hw: number, C: Ctx) => {
  if (o.hat === "fedora") {
    const c = o.hatCol ?? "#6a4a32";
    cel(p, smoothC([[cx - hw * 1.58, top + 64], [cx - hw * 1.2, top + 38], [cx, top + 30], [cx + hw * 1.2, top + 38], [cx + hw * 1.58, top + 60], [cx + hw * 1.1, top + 84], [cx, top + 90], [cx - hw * 1.1, top + 86]], 6), shade(c, 0.9), C, { band: 0.25 });
    const crown = smoothC([[cx - hw * 0.94, top + 60], [cx - hw * 0.9, top - 10], [cx - hw * 0.62, top - 52], [cx - hw * 0.15, top - 40], [cx, top - 28], [cx + hw * 0.15, top - 40], [cx + hw * 0.62, top - 52], [cx + hw * 0.9, top - 10], [cx + hw * 0.94, top + 60]], 6);
    cel(p, crown, c, C, { band: 0.35, hi: mix(c, "#fff0d8", 0.5), hiK: 0.5 });
    const bandPts: P2[] = [[cx - hw * 0.93, top + 22], [cx + hw * 0.93, top + 22], [cx + hw * 0.94, top + 54], [cx - hw * 0.94, top + 54]];
    p.poly(bandPts, o.band ?? "#2a1c16", 0); p.inkRing(bandPts, 8, C.light + Math.PI, 0.4, HINK);
    sweep(p, curve3([cx - hw * 0.1, top - 30], [cx, top - 6], [cx + hw * 0.1, top - 30]), 6, 4, shade(c, 0.6)); // crease
  } else if (o.hat === "cap") {
    const c = o.hatCol ?? "#5a6438";
    cel(p, smoothC([[cx - hw * 1.12, top + 52], [cx - hw * 1.25, top - 4], [cx - hw * 0.5, top - 42], [cx + hw * 0.5, top - 42], [cx + hw * 1.25, top - 4], [cx + hw * 1.12, top + 52]], 6), c, C, { band: 0.3, hi: mix(c, "#f4f0d0", 0.45) });
    const bnd: P2[] = [[cx - hw * 1.12, top + 40], [cx + hw * 1.12, top + 40], [cx + hw * 1.1, top + 66], [cx - hw * 1.1, top + 66]];
    cel(p, bnd, shade(c, 0.62), C, { band: 0.2, noRim: true, ol: 9 });
    cel(p, smoothC([[cx - hw * 1.18, top + 66], [cx + hw * 1.18, top + 66], [cx + hw * 0.9, top + 92], [cx, top + 98], [cx - hw * 0.9, top + 92]], 5), "#2a2622", C, { band: 0.2, hi: "#6a6660", hiK: 0.7, ol: 10 });
    cel(p, ell(cx, top + 14, 22, 21, 24), "#e8c45a", C, { band: 0.3, hi: "#fff6c0", ol: 7 });
  }
};
/** soft shadow the brim / hair throws onto the face (multiply band under the hat) */
const brimShadow = (p: Pen, head: P2[], cx: number, y: number, hw: number) => {
  p.clip(head, () => { const g = p.g, gr = g.createLinearGradient(0, p.P(cx, y)[1], 0, p.P(cx, y + 60)[1]); gr.addColorStop(0, "rgba(60,64,100,0.45)"); gr.addColorStop(1, "rgba(60,64,100,0)");
    g.fillStyle = gr; p.path([[cx - hw * 1.3, y - 10], [cx + hw * 1.3, y - 10], [cx + hw * 1.3, y + 60], [cx - hw * 1.3, y + 60]], true); g.fill(); });
};

// ---------------- body ----------------
/** headgear + hand props may use raw canvas calls: run them under the same lean rotation the Pen applies (Pen rotation off meanwhile, so Pen-drawn props are not rotated twice) */
const withLean = (p: Pen, draw: () => void) => { const g = p.g, r = p.rot; g.save();
  if (r) { g.translate(r[1] + (r[3] ?? 0), r[2] + (r[4] ?? 0)); g.rotate(r[0]); g.translate(-r[1], -r[2]); }
  p.rot = null; draw(); p.rot = r; g.restore(); };
export const drawHisto = (p: Pen, o: HOutfit, op: HOpts) => {
  const C: Ctx = { light: op.light ?? rad(-120), rim: op.rim ?? 0.45, key: op.key ?? "#ffd9a0" };
  const b = o.build ?? "normal", lean = op.lean ?? 0, ph = op.phase ?? 0, mode = op.mode ?? "stand";
  const bob = mode === "stroll" ? Math.abs(Math.sin(ph * Math.PI * 2)) * 10 : 0, bounce = (op.bounce ?? 0) * 14, shk = op.shake ?? 0;
  const W2 = b === "stout" ? 150 : b === "lanky" ? 118 : b === "slim" ? 108 : 132;
  const sole = 975, hipY = b === "stout" ? 760 : 750, shY = b === "lanky" ? 470 : 492;
  const cx = 300 + shk * Math.sin(ph * 40) * 6, yo = -bob - bounce;
  const LL = op.tall ? 115 * (o.legs ?? 1) : 0, TK = op.tall ? 0.82 : 1, LW = op.tall ? 0.7 : 1;
  // ---- legs ----
  const legW = b === "stout" ? 74 : b === "slim" ? 52 : 64, gap = b === "stout" ? 52 : b === "slim" ? 34 : 44, swing = mode === "stroll" ? Math.sin(ph * Math.PI * 2) * 34 : 0;
  for (const s of [-1, 1]) {
    const LG = s < 0 ? op.legL : op.legR;
    const hip: P2 = [cx + s * gap * TK, hipY + yo - LL], ft: P2 = LG ? [cx + s * gap * TK + s * LG.foot[0], sole - 28 + LG.foot[1]] : [cx + s * gap * TK + swing * s, sole - 28 - (mode === "stroll" ? Math.max(0, Math.sin(ph * Math.PI * 2 * s)) * 16 : 0)];
    const knee: P2 = LG ? [(hip[0] + ft[0]) / 2 + s * LG.knee[0], (hip[1] + ft[1]) / 2 + LG.knee[1]] : [(hip[0] + ft[0]) / 2, (hip[1] + ft[1]) / 2];
    limb(p, [hip, knee, ft], legW * LW, o.pants, C);
    cel(p, smoothC([[ft[0] - 40 + s * 8, ft[1] + 6], [ft[0] + s * 8, ft[1] - 6], [ft[0] + 46 + s * 10, ft[1] + 10], [ft[0] + 44 + s * 10, ft[1] + 34], [ft[0] - 40 + s * 8, ft[1] + 34]], 4), o.shoes, C, { band: 0.3, hi: "#8a8070", ol: 11 });
  }
  // ---- torso ----
  if (op.tall) { p.g.save(); p.g.translate(cx, hipY + yo - LL); p.g.scale(TK, TK); p.g.translate(-cx, -(hipY + yo)); }
  p.rot = [rad(lean), cx, hipY + yo];
  const ty0 = shY + yo, ty1 = hipY + 36 + yo;
  if (o.hairStyle === "long") { const hw0 = b === "slim" ? 126 : 136, hh0 = b === "slim" ? 186 : 196; hairLongBack(p, o, cx, ty0 + 28 - 2 * hh0, hw0, C); }
  const SHK = o.broad ? 1.32 : 1, MID = o.belly ? 1.3 : b === "stout" ? 1.0 : 0.9, LOW = o.belly ? 1.12 : 0.82, WST = o.broad && !o.belly ? 0.8 : 1;
  const torso = smoothC([[cx - W2 * 0.8 * SHK, ty0 + 24], [cx - W2 * 0.55 * SHK, ty0 - 4], [cx, ty0 - 10], [cx + W2 * 0.55 * SHK, ty0 - 4], [cx + W2 * 0.8 * SHK, ty0 + 24],
    [cx + W2 * MID * WST, (ty0 + ty1) / 2 + (o.belly ? 30 : 0)], [cx + W2 * LOW * WST, ty1 - 6], [cx, ty1 + (o.belly ? 22 : 6)], [cx - W2 * LOW * WST, ty1 - 6], [cx - W2 * MID * WST, (ty0 + ty1) / 2 + (o.belly ? 30 : 0)]], 6);
  cel(p, torso, o.jacket, C, o.leather ? { band: 0.36, hi: "#a4a4b4", hiK: 0.55 } : { band: 0.36 });
  const shirt = o.shirt ?? "#f2efe6";
  p.clip(torso, () => {
    if (o.collar === "crew") {
      cel(p, [[cx - 54, ty0 - 14], [cx + 54, ty0 - 14], [cx + 42, ty1 + 10], [cx - 42, ty1 + 10]], shirt, C, { band: 0.3, ol: 8, noRim: true });
      sweep(p, curve3([cx - 46, ty0 - 6], [cx, ty0 + 34], [cx + 46, ty0 - 6]), 7, 7, mix(shirt, "#000000", 0.35));
      for (const sd of [-1, 1]) { // jacket fronts + big collar flaps
        cel(p, [[cx + sd * 50, ty0 - 16], [cx + sd * 118, ty0 - 4], [cx + sd * 104, ty0 + 76], [cx + sd * 46, ty0 + 132]], mix(o.jacket, "#ffffff", 0.06), C, o.leather ? { band: 0.3, ol: 8, hi: "#b4b4c4", hiK: 0.6 } : { band: 0.3, ol: 8 });
        if (o.leather) p.stroke([[cx + sd * 50, ty0 + 150], [cx + sd * 46, ty1 + 4]], 4, "#8a8a96");
      }
    } else cel(p, [[cx - 36, ty0 - 12], [cx + 36, ty0 - 12], [cx, ty0 + 92]], shirt, C, { band: 0.3, ol: 7, noRim: true });
    if (o.tieLong) { // open jacket: shirt strip to the belt, long tie past it, jacket edges either side
      cel(p, [[cx - 36, ty0 - 12], [cx + 36, ty0 - 12], [cx + 34, ty1 + 12], [cx - 34, ty1 + 12]], shirt, C, { band: 0.3, ol: 7, noRim: true });
      if (o.tie) { cel(p, [[cx - 15, ty0 + 2], [cx + 15, ty0 + 2], [cx + 11, ty0 + 30], [cx - 11, ty0 + 30]], shade(o.tie, 0.85), C, { band: 0.3, ol: 6, noRim: true });
        cel(p, [[cx - 10, ty0 + 30], [cx + 10, ty0 + 30], [cx + 25, ty1 - 30], [cx, ty1 + 4], [cx - 25, ty1 - 30]], o.tie, C, { band: 0.3, ol: 6, noRim: true }); }
      for (const sd of [-1, 1]) sweep(p, [[cx + sd * 36, ty0 - 8], [cx + sd * 30, ty0 + 70], [cx + sd * 32, ty0 + 140], [cx + sd * 36, ty1 + 10]], 7, 6, HINK);
    } else if (o.tie) cel(p, [[cx - 12, ty0 + 2], [cx + 12, ty0 + 2], [cx + 16, ty0 + 72], [cx, ty0 + 94], [cx - 16, ty0 + 72]], o.tie, C, { band: 0.3, ol: 6, noRim: true });
    if (o.pin) { const px = cx + 74, py = ty0 + 66; p.poly([[px - 13, py - 9], [px + 13, py - 9], [px + 13, py + 9], [px - 13, py + 9]], "#f4f0e8", 3); for (const k of [-6, 0, 6]) p.poly([[px - 13, py + k - 1.5], [px + 13, py + k - 1.5], [px + 13, py + k + 1.5], [px - 13, py + k + 1.5]], "#c0353a", 0); p.poly([[px - 13, py - 9], [px - 1, py - 9], [px - 1, py], [px - 13, py]], "#2f4a8a", 0); }
    if (o.collar !== "crew" && !o.tieLong) { sweep(p, [[cx - 36, ty0 - 8], [cx - 22, ty0 + 60], [cx - 8, ty0 + 130]], 7, 5, HINK); sweep(p, [[cx + 36, ty0 - 8], [cx + 22, ty0 + 60], [cx + 8, ty0 + 130]], 7, 5, HINK); }
    for (const s of [-1, 1]) sweep(p, curve3([cx + s * W2 * 0.6, ty0 + 150], [cx + s * W2 * 0.45, ty0 + 190], [cx + s * W2 * 0.62, ty0 + 230]), 6, 2, shade(o.jacket, 0.6)); // folds
    if (o.belt) cel(p, [[cx - W2, ty1 - 54], [cx + W2, ty1 - 54], [cx + W2, ty1 - 28], [cx - W2, ty1 - 28]], o.belt, C, { band: 0.2, ol: 7, noRim: true });
    // the head's soft shadow on the chest
    const g = p.g, gr = g.createRadialGradient(...p.P(cx, ty0 - 20), 10, ...p.P(cx, ty0 - 20), 150); gr.addColorStop(0, "rgba(40,40,80,0.35)"); gr.addColorStop(1, "rgba(40,40,80,0)"); g.fillStyle = gr; p.path(torso, true); g.fill();
  });
  if (o.buttons && o.btn12) { const k = o.crack ?? 0;
    for (const sd of [-1, 1]) for (let i = 0; i < 6; i++) { const bx = cx + sd * W2 * 0.36, by = ty0 + 46 + i * ((ty1 - ty0 - 96) / 5);
      if (k >= 0.95) { for (let j = 0; j < 3; j++) p.dot(bx + (j - 1) * 7, by + 8 + (j % 2) * 5, 3, "#9a9a9e"); continue; }
      const col = k < 0.3 ? o.buttons : mix(o.buttons, "#6e6e74", Math.min(1, (k - 0.2) * 2)); cel(p, ell(bx, by, 15, 15, 16), col, C, { band: 0.3, ol: 5, noRim: true });
      if (k < 0.3) p.dot(bx - 5, by - 5, 4, "#ffffff"); else p.dot(bx - 3, by - 3, 3, "rgba(255,255,255,0.35)");
      if (k >= 0.55) { p.stroke([[bx - 10, by - 6], [bx - 1, by + 2], [bx + 4, by - 9]], 3, HINK); p.stroke([[bx - 1, by + 2], [bx + 6, by + 11]], 3, HINK); } } }
  else if (o.buttons) for (const yy of [ty0 + 136, ty0 + 180, ty0 + 224]) cel(p, ell(cx + 18, yy, 9, 9, 12), o.buttons, C, { band: 0.3, ol: 4, noRim: true });
  if (o.medals) { const cs = ["#c0353a", "#2f5aa8", "#e8c45a", "#3a7a4a", "#e8e4d6", "#c0353a"]; cs.forEach((c, i) => { const x0 = cx - 104 + (i % 3) * 22, y0 = ty0 + 40 + Math.floor(i / 3) * 18; p.poly([[x0, y0], [x0 + 18, y0], [x0 + 18, y0 + 14], [x0, y0 + 14]], c, 3); }); }
  // ---- head ----
  const HS = o.headShape ?? "capsule", HSK = { capsule: [1, 1, 2.5, b === "stout" ? 1.0 : 0.9], round: [1.08, 0.86, 2.0, 1.0], pear: [1.0, 0.9, 2.2, 1.32], long: [0.82, 1.18, 2.6, 0.85], wide: [1.3, 0.8, 2.4, 0.95], square: [1.05, 0.92, 4.2, 1.0], tiny: [0.74, 0.7, 2.4, 0.92] }[HS] as number[];
  const hw = (b === "stout" ? 146 : b === "slim" ? 126 : 136) * HSK[0], hh = (b === "stout" ? 182 : b === "slim" ? 186 : 196) * HSK[1], hcy = ty0 - hh + 28;
  const head = capsule(cx, hcy, hw, hh, HSK[2], HSK[3]);
  if (o.ears && o.skin) for (const sd of [-1, 1]) cel(p, ell(cx + sd * hw * (HS === "pear" ? 1.0 : 0.97), hcy + hh * 0.12, 26, 34, 16), mix(o.skin, "#c0605a", 0.12), C, { band: 0.3, ol: 10, noRim: true });
  if (o.headset) sweep(p, ell(cx, hcy - 20, hw + 12, hh - 10, 30, 190, 350), 18, 18, "#2a2a2e");
  if ((o.hat !== "fedora" && o.hat !== "cap") || o.hairStyle === "tufts") hair(p, o, cx, hcy - hh, hw, C);
  hairV2(p, o, cx, hcy - hh, hw, C, true);
  cel(p, head, o.skin ?? SKIN, C, { sh: o.skin ? mix(shade(o.skin, 0.74), "#6a4a7a", 0.18) : SKIN_SH, band: 0.3, ol: 15 });
  if (o.hairStyle === "slick" && o.hat !== "fedora" && o.hat !== "cap") hair(p, o, cx, hcy - hh, hw, C);
  if (o.hairStyle === "swept") hairSwept(p, o, cx, hcy - hh, hw, C);
  if (o.hairStyle === "swoop") hairSwoop(p, o, cx, hcy - hh, hw, C);
  if (o.hat !== "fedora" && o.hat !== "cap") hairV2(p, o, cx, hcy - hh, hw, C, false);
  if (o.earrings) for (const sd of [-1, 1]) cel(p, ell(cx + sd * hw * 0.98, hcy + hh * 0.42, 11, 13, 12), o.earrings, C, { band: 0.3, hi: "#fff6c0", ol: 5, noRim: true });
  if (o.hairStyle === "slick" && o.hat === "fedora") hairMass(p, smoothC([[cx - hw * 0.99, hcy - hh * 0.5], [cx - hw * 0.96, hcy - hh * 0.86], [cx - hw * 0.5, hcy - hh * 0.8], [cx - hw * 0.7, hcy - hh * 0.62]], 4), o.hair ?? "#2a1e18", C, []);
  if (o.hat === "fedora" || o.hat === "cap") brimShadow(p, head, cx, hcy - hh + (o.hat === "cap" ? 92 : 86), hw);
  if (o.headset) for (const s of [-1, 1]) cel(p, ell(cx + s * (hw + 6), hcy + 10, 28, 42, 20), "#2e2e34", C, { band: 0.3, hi: "#6a6a72", ol: 9 });
  face(p, cx, hcy + hh * (o.skin ? 0.1 : 0.22), o.skin ? 1.12 * Math.min(1, HSK[0] * 1.05) : 1.05, o, { ...op, light: C.light, rim: C.rim, key: C.key });
  if (o.hairStyle === "long") hairLongFront(p, o, cx, hcy - hh, hw, C);
  if (op.bandage) p.clip(head, () => { cel(p, [[cx - hw - 20, hcy - hh * 0.42], [cx + hw + 20, hcy - hh * 0.5], [cx + hw + 20, hcy - hh * 0.22], [cx - hw - 20, hcy - hh * 0.14]], "#f6f3ea", C, { band: 0.25, ol: 8, noRim: true });
    for (const k of [-0.5, 0.1, 0.6]) sweep(p, [[cx + hw * k - 20, hcy - hh * 0.44], [cx + hw * k + 20, hcy - hh * 0.2]], 3, 3, "rgba(120,110,100,0.5)"); });
  hatOn(p, o, cx, hcy - hh, hw, C);
  if (op.onHead) withLean(p, () => op.onHead!(p, cx, hcy - hh, hw));
  p.rot = null;
  // ---- arms ----
  p.rot = [rad(lean), cx, hipY + yo];
  const swingA = mode === "stroll" ? Math.sin(ph * Math.PI * 2) * 30 : 0;
  const hands: P2[] = [[0, 0], [0, 0]];
  for (const s of [-1, 1]) {
    if (op.hideArm === (s < 0 ? "l" : "r")) continue; // drawn by the set instead (e.g. reaching onto a table in front)
    const sh0: P2 = [cx + s * W2 * 0.76 * (o.broad ? 1.3 : 1), ty0 + 30], t = s < 0 ? op.l : op.r;
    const hand: P2 = t ? [sh0[0] + s * t[0], sh0[1] + t[1]] : [sh0[0] + s * 26 - swingA * s, sh0[1] + 230];
    const EB = s < 0 ? op.elbowL : op.elbowR;
    const elbow: P2 = [(sh0[0] + hand[0]) / 2 + s * (22 + (EB ? EB[0] : 0)), (sh0[1] + hand[1]) / 2 + 14 + (EB ? EB[1] : 0)];
    hands[s < 0 ? 0 : 1] = hand;
    limb(p, [sh0, elbow, hand], (b === "slim" ? 48 : 56) * (op.tall ? 0.82 : 1), o.jacket, C);
    if (o.leather) { p.g.globalAlpha = 0.45; sweep(p, smoothOpen([sh0, elbow, hand]).map(([x, y]) => [x - s * 10, y] as P2), 6, 3, "#c4c4d4"); p.g.globalAlpha = 1; }
    cel(p, ell(hand[0], hand[1], 27, 22, 16), shade(shirt, 0.96), C, { band: 0.3, ol: 7, noRim: true });
    mitten(p, [hand[0], hand[1] + 16], C);
  }
  if (op.onHands) withLean(p, () => op.onHands!(p, hands[0], hands[1]));
  p.rot = null;
  if (op.tall) p.g.restore();
  if (op.prop === "newspaper") { const r = op.r ?? [60, 120], x = cx + W2 * 0.76 + r[0], y = ty0 + 30 + r[1];
    cel(p, [[x - 20, y - 150], [x + 150, y - 140], [x + 140, y + 60], [x - 30, y + 50]], "#efe9d8", C, { band: 0.15, ol: 10 });
    p.g.save(); p.g.translate(x + 60, y - 95); p.g.rotate(0.04); p.g.fillStyle = HINK; p.g.textAlign = "center"; p.g.font = "bold 34px 'Arial Black', Arial"; p.g.fillText("SPRUCE", 0, 0); p.g.fillText("GOOSE", 0, 36); p.g.restore();
    for (let i = 0; i < 4; i++) p.stroke([[x - 4, y - 10 + i * 18], [x + 120, y - 6 + i * 18]], 5, "#8a8478");
  }
};
