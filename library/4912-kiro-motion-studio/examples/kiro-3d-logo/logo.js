// KIRO tribal logotype built from tapered "blades"
const BL = [
  // K
  { p: [[0.30, -0.24], [0.20, 0.30], [0.12, 0.74], [-0.04, 1.18]], w: 0.31, a: 0.9, b: 0.9 },
  { p: [[0.12, 0.70], [0.40, 0.52], [0.66, 0.30], [0.98, -0.32]], w: 0.25, a: 0.7, b: 1.2 },
  { p: [[0.20, 0.48], [0.44, 0.62], [0.58, 1.00], [1.04, 1.10]], w: 0.26, a: 0.7, b: 1.0 },
  { p: [[0.22, 0.12], [0.05, 0.02], [-0.10, -0.02], [-0.32, 0.08]], w: 0.12, a: 0.6, b: 1.4 },
  { p: [[0.54, 0.40], [0.64, 0.22], [0.70, 0.06], [0.68, -0.14]], w: 0.10, a: 0.6, b: 1.4 },
  { p: [[0.30, 0.86], [0.16, 0.96], [0.02, 1.02], [-0.18, 1.00]], w: 0.08, a: 0.6, b: 1.4 },
  // I
  { p: [[1.24, 0.10], [1.15, 0.48], [1.08, 0.82], [0.96, 1.18]], w: 0.28, a: 0.85, b: 0.9 },
  // R
  { p: [[1.70, -0.16], [1.61, 0.40], [1.54, 0.78], [1.40, 1.18]], w: 0.29, a: 0.85, b: 0.9 },
  { p: [[1.60, 0.08], [2.22, -0.20], [2.34, 0.50], [1.62, 0.60]], w: 0.27, a: 0.6, b: 0.6 },
  { p: [[1.70, 0.52], [1.94, 0.66], [2.02, 1.10], [2.60, 1.10]], w: 0.25, a: 0.7, b: 0.9 },
  { p: [[2.28, 1.10], [2.90, 1.12], [3.40, 1.02], [4.02, 0.76]], w: 0.14, a: 0.5, b: 1.3 },
  { p: [[1.92, 0.00], [2.04, -0.10], [2.16, -0.24], [2.26, -0.46]], w: 0.10, a: 0.6, b: 1.4 },
  // O
  { p: [[3.22, 0.02], [2.48, -0.10], [2.34, 1.10], [3.00, 1.05]], w: 0.31, a: 0.6, b: 0.6 },
  { p: [[2.78, 1.06], [3.54, 1.08], [3.58, -0.05], [3.00, -0.03]], w: 0.21, a: 0.6, b: 0.6 },
  { p: [[3.24, 0.14], [3.50, -0.06], [3.66, -0.26], [3.98, -0.46]], w: 0.18, a: 0.5, b: 1.3 },
  { p: [[3.38, 0.40], [3.64, 0.32], [3.82, 0.18], [4.08, -0.04]], w: 0.13, a: 0.5, b: 1.3 },
  { p: [[2.58, 0.90], [2.46, 1.00], [2.36, 1.10], [2.20, 1.30]], w: 0.10, a: 0.6, b: 1.4 },
];
const STAR = { c: [1.30, -0.16], r: 0.24 };
const SKEW = 0.28;
function bez(p, s) { const u = 1 - s; return [0, 1].map(k => u * u * u * p[0][k] + 3 * u * u * s * p[1][k] + 3 * u * s * s * p[2][k] + s * s * s * p[3][k]); }
function sk(q) { return [q[0] + SKEW * (0.5 - q[1]), q[1]]; }
function bladePoly(bl, n = 64) {
  const L = [], R = [], mx = Math.pow(bl.a / (bl.a + bl.b), bl.a) * Math.pow(bl.b / (bl.a + bl.b), bl.b);
  for (let i = 0; i <= n; i++) {
    const s = i / n, q = bez(bl.p, s), q2 = bez(bl.p, Math.min(1, s + 1e-3)), q1 = bez(bl.p, Math.max(0, s - 1e-3));
    let tx = q2[0] - q1[0], ty = q2[1] - q1[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l;
    const w = bl.w * Math.pow(s, bl.a) * Math.pow(1 - s, bl.b) / mx / 2;
    L.push(sk([q[0] - ty * w, q[1] + tx * w])); R.push(sk([q[0] + ty * w, q[1] - tx * w]));
  }
  return L.concat(R.reverse());
}
function starPoly(c, r, k = 4) { const P = []; for (let i = 0; i < k * 2; i++) { const a = -Math.PI / 2 + i * Math.PI / k, rr = i % 2 ? r * 0.16 : r * (i % 4 === 0 ? 1.25 : 0.7); P.push(sk([c[0] + Math.cos(a) * rr, c[1] + Math.sin(a) * rr])); } return P; }
function logoPolys() { return BL.map(b => bladePoly(b)).concat([starPoly(STAR.c, STAR.r)]); }
function bounds(polys) { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const P of polys) for (const [x, y] of P) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); } return { x0, y0, x1, y1 }; }
if (typeof module !== 'undefined') module.exports = { logoPolys, bounds, BL, STAR };
