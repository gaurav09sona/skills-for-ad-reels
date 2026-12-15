// Creative look LUT engine. Input and output are display-referred Rec.709/sRGB (0..1),
// i.e. the signal that comes out of a CST set to Rec.709 / Gamma 2.4 (or sRGB).
// Tone ops that model light (exposure, white balance) run in linear light (BT.1886, gamma 2.4).
// Hue and saturation ops run in HSV / luma-chroma space where perceptual behaviour is wanted.

export const LR = 0.2126, LG = 0.7152, LB = 0.0722;
const GAMMA = 2.4;

const clamp = (x, a = 0, b = 1) => (x < a ? a : x > b ? b : x);
const lerp = (a, b, t) => a + (b - a) * t;
const luma = (c) => LR * c[0] + LG * c[1] + LB * c[2];
const smooth = (e0, e1, x) => {
  const t = clamp((x - e0) / (e1 - e0));
  return t * t * (3 - 2 * t);
};
const toLin = (x) => Math.pow(clamp(x), GAMMA);
const toDisp = (x) => Math.pow(clamp(x), 1 / GAMMA);
const clamp3 = (c) => [clamp(c[0]), clamp(c[1]), clamp(c[2])];

// Monotone cubic (Fritsch-Carlson) spline through control points, like a Resolve custom curve.
export function makeCurve(points) {
  const p = [...points].sort((a, b) => a[0] - b[0]);
  if (p[0][0] > 0) p.unshift([0, p[0][1] - p[0][0] * ((p[1][1] - p[0][1]) / (p[1][0] - p[0][0]))]);
  if (p[p.length - 1][0] < 1) p.push([1, 1]);
  const n = p.length, xs = p.map((q) => q[0]), ys = p.map((q) => q[1]);
  const d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0];
  m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = 0; m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
    if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  return (x) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0;
    while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] +
      (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}

// Scale a curve toward identity: k=0 is neutral, k=1 as authored.
const scalePts = (pts, k) => pts.map(([x, y]) => [x, x + (y - x) * k]);

// Power-based S-curve, continuous slope (1+a) at the pivot, keeps 0->0 and 1->1.
function sCurve(x, a, pivot) {
  const e = Math.max(0.2, 1 + a);
  if (x <= pivot) return pivot * Math.pow(clamp(x / pivot), e);
  return 1 - (1 - pivot) * Math.pow(clamp((1 - x) / (1 - pivot)), e);
}

function rgb2hsv([r, g, b]) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0;
  if (d > 1e-9) {
    if (mx === r) h = ((g - b) / d) % 6;
    else if (mx === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
    if (h < 0) h += 360;
  }
  return [h, mx > 0 ? d / mx : 0, mx];
}

function hsv2rgb(h, s, v) {
  h = ((h % 360) + 360) % 360;
  const c = v * s, x = c * (1 - Math.abs(((h / 60) % 2) - 1)), m = v - c;
  let r, g, b;
  if (h < 60) [r, g, b] = [c, x, 0];
  else if (h < 120) [r, g, b] = [x, c, 0];
  else if (h < 180) [r, g, b] = [0, c, x];
  else if (h < 240) [r, g, b] = [0, x, c];
  else if (h < 300) [r, g, b] = [x, 0, c];
  else [r, g, b] = [c, 0, x];
  return [r + m, g + m, b + m];
}

// Zero-luma chroma vector for a hue, used for split toning.
function hueVector(h) {
  const c = hsv2rgb(h, 1, 1), y = luma(c);
  return [c[0] - y, c[1] - y, c[2] - y];
}

// Lightroom-style HSL bands. Neighbouring bands cross-fade so weights always sum to 1.
const BANDS = [
  ['red', 0], ['orange', 30], ['yellow', 60], ['green', 120],
  ['aqua', 180], ['blue', 225], ['purple', 270], ['magenta', 315],
];

function bandWeights(h) {
  for (let i = 0; i < BANDS.length; i++) {
    const a = BANDS[i][1], b = i === BANDS.length - 1 ? 360 : BANDS[i + 1][1];
    if (h >= a && h < b) {
      const t = smooth(0, 1, (h - a) / (b - a));
      return [[BANDS[i][0], 1 - t], [BANDS[(i + 1) % BANDS.length][0], t]];
    }
  }
  return [['red', 1]];
}

// Op implementations: (rgb, params, k) -> rgb. k scales the op from neutral (0) to authored (1).
const OPS = {
  // Exposure in linear light. Positive stops use a shoulder so white stays at 1.0 instead of clipping.
  exposure(c, { stops = 0 }, k) {
    const g = Math.pow(2, stops * k);
    return c.map((v) => {
      const l = toLin(v) * g;
      return toDisp(g > 1 ? l / (1 + toLin(v) * (g - 1)) : l);
    });
  },

  // White balance in linear light. temp>0 warmer, tint>0 more magenta. Gains normalised on luma,
  // channels above unity gain get a shoulder so bright whites keep detail.
  wb(c, { temp = 0, tint = 0 }, k) {
    let gr = 1 + 0.12 * temp * k, gg = 1 - 0.08 * tint * k, gb = 1 - 0.12 * temp * k;
    const n = LR * gr + LG * gg + LB * gb;
    const gains = [gr / n, gg / n, gb / n];
    return c.map((v, i) => {
      const l = toLin(v), g = gains[i];
      return toDisp(g > 1 ? (l * g) / (1 + l * (g - 1)) : l * g);
    });
  },

  // ASC CDL: out = (in * slope + offset) ^ power, then saturation around Rec.709 luma.
  cdl(c, { slope = [1, 1, 1], offset = [0, 0, 0], power = [1, 1, 1], sat = 1 }, k) {
    let o = c.map((v, i) => {
      const s = lerp(1, slope[i], k), of = offset[i] * k, p = lerp(1, power[i], k);
      return Math.pow(clamp(v * s + of), p);
    });
    const y = luma(o), sk = lerp(1, sat, k);
    return o.map((v) => y + (v - y) * sk);
  },

  // Resolve-style lift / gamma / gain per channel. lift and gain are offsets from neutral.
  lgg(c, { lift = [0, 0, 0], gamma = [0, 0, 0], gain = [0, 0, 0] }, k) {
    return c.map((v, i) => {
      const li = lift[i] * k, ga = 1 + gamma[i] * k, gn = 1 + gain[i] * k;
      const x = clamp(v * gn + li * (1 - v));
      return Math.pow(x, 1 / Math.max(0.1, ga));
    });
  },

  // Per-channel custom curves. m is applied to all channels first, then r / g / b.
  curve(c, p, k) {
    const f = p._fn || (p._fn = {});
    const key = String(k);
    if (!f[key]) {
      f[key] = {};
      for (const ch of ['m', 'r', 'g', 'b']) if (p[ch]) f[key][ch] = makeCurve(scalePts(p[ch], k));
    }
    const fn = f[key];
    let o = fn.m ? c.map(fn.m) : c;
    return [fn.r ? fn.r(o[0]) : o[0], fn.g ? fn.g(o[1]) : o[1], fn.b ? fn.b(o[2]) : o[2]];
  },

  // Curve on luma only. Chroma (c - Y) is kept, so hue and saturation do not drift.
  lumaCurve(c, p, k) {
    const f = p._fn || (p._fn = {});
    const key = String(k);
    if (!f[key]) f[key] = makeCurve(scalePts(p.pts, k));
    const y = luma(c), y2 = f[key](y);
    return c.map((v) => v + (y2 - y));
  },

  // S-curve contrast. mode 'rgb' is per channel (filmic, adds saturation), 'luma' keeps chroma.
  contrast(c, { amount = 0, pivot = 0.45, mode = 'rgb' }, k) {
    const a = amount * k;
    if (mode === 'luma') {
      const y = luma(c), y2 = sCurve(y, a, pivot);
      return c.map((v) => v + (y2 - y));
    }
    return c.map((v) => sCurve(v, a, pivot));
  },

  // Matte: lifts blacks and pulls down whites with a soft knee, mids untouched.
  matte(c, { black = 0, white = 0, soft = 0.35 }, k) {
    const bl = black * k, wh = white * k;
    return c.map((v) => v + bl * (1 - smooth(0, soft, v)) - wh * smooth(1 - soft, 1, v));
  },

  // Split toning with zero-luma tint vectors. Shadow tint fades out toward pure black
  // so blacks stay near neutral, highlight tint fades in from the upper mids.
  splitTone(c, { sh = null, hi = null, mid = null }, k) {
    const y = luma(c);
    let o = [...c];
    if (sh) {
      const w = (1 - smooth(0.05, 0.55, y)) * (0.35 + 0.65 * smooth(0, 0.1, y));
      const v = hueVector(sh.hue);
      o = o.map((x, i) => x + v[i] * sh.sat * w * k);
    }
    if (mid) {
      const w = smooth(0.1, 0.4, y) * (1 - smooth(0.55, 0.85, y));
      const v = hueVector(mid.hue);
      o = o.map((x, i) => x + v[i] * mid.sat * w * k);
    }
    if (hi) {
      const w = smooth(0.35, 0.9, y);
      const v = hueVector(hi.hue);
      o = o.map((x, i) => x + v[i] * hi.sat * w * k);
    }
    return o;
  },

  // Lightroom-style HSL: per band hue shift (deg), saturation (-1..+1), luminance (-1..+1).
  // Greys and near-black pixels are protected so neutral areas never pick up colour.
  hsl(c, bands, k) {
    const [h, s, v] = rgb2hsv(c);
    const prot = smooth(0.02, 0.2, s) * smooth(0, 0.08, v);
    if (prot <= 0) return c;
    let dh = 0, ds = 0, dl = 0;
    for (const [name, w] of bandWeights(h)) {
      const b = bands[name];
      if (!b) continue;
      dh += (b.h || 0) * w;
      ds += (b.s || 0) * w;
      dl += (b.l || 0) * w;
    }
    dh *= k * prot; ds *= k * prot; dl *= k * prot;
    const y0 = luma(c);
    let o = hsv2rgb(h + dh, clamp(s * (1 + ds)), v);
    const y1 = luma(o);
    o = o.map((x) => x + (y0 - y1));
    return o.map((x) => x * (1 + 0.5 * dl));
  },

  // Saturation around Rec.709 luma. vibrance boosts low-saturation colours more,
  // shadowSat / highSat change saturation only in the shadows / highlights.
  sat(c, { amount = 1, vibrance = 0, shadowSat = 0, highSat = 0 }, k) {
    const y = luma(c);
    const mx = Math.max(...c), mn = Math.min(...c), s = mx - mn;
    let f = lerp(1, amount, k);
    f *= 1 + vibrance * k * (1 - smooth(0, 0.6, s));
    f *= 1 + shadowSat * k * Math.pow(1 - smooth(0, 0.5, y), 2);
    f *= 1 + highSat * k * smooth(0.5, 1, y);
    return c.map((v) => y + (v - y) * Math.max(0, f));
  },

  // 3x3 channel mixer, rows are output R, G, B. k blends toward identity.
  mixer(c, { m }, k) {
    const I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
    const r = I.map((row, i) => row.map((v, j) => lerp(v, m[i][j], k)));
    return r.map((row) => row[0] * c[0] + row[1] * c[1] + row[2] * c[2]);
  },
};

export const OP_NAMES = Object.keys(OPS);

export function applyOps(rgb, ops, k = 1) {
  let c = rgb;
  for (const op of ops) {
    const fn = OPS[op.op];
    if (!fn) throw new Error(`Unknown op: ${op.op}`);
    c = clamp3(fn(c, op, k * (op.k ?? 1)));
  }
  return c;
}

// Build .cube text. Order: red changes fastest, then green, then blue (Resolve/Adobe spec).
export function buildCube({ title, ops, k = 1, size = 33, comments = [] }) {
  const lines = [`TITLE "${title}"`];
  for (const cm of comments) lines.push(`# ${cm}`);
  lines.push(`LUT_3D_SIZE ${size}`, 'DOMAIN_MIN 0.0 0.0 0.0', 'DOMAIN_MAX 1.0 1.0 1.0', '');
  const n = size - 1;
  for (let b = 0; b < size; b++)
    for (let g = 0; g < size; g++)
      for (let r = 0; r < size; r++) {
        const o = applyOps([r / n, g / n, b / n], ops, k);
        lines.push(`${o[0].toFixed(6)} ${o[1].toFixed(6)} ${o[2].toFixed(6)}`);
      }
  return lines.join('\n') + '\n';
}

// Parse a .cube file back into a sampler (trilinear), used for previews and validation.
export function parseCube(text) {
  let size = 0;
  const data = [];
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#') || line.startsWith('TITLE') || line.startsWith('DOMAIN')) continue;
    if (line.startsWith('LUT_3D_SIZE')) { size = parseInt(line.split(/\s+/)[1], 10); continue; }
    const v = line.split(/\s+/).map(Number);
    if (v.length === 3) data.push(v);
  }
  if (data.length !== size ** 3) throw new Error(`Expected ${size ** 3} entries, got ${data.length}`);
  const n = size - 1;
  const at = (r, g, b) => data[r + g * size + b * size * size];
  const sample = (rgb) => {
    const p = rgb.map((v) => clamp(v) * n);
    const i0 = p.map((v) => Math.min(n - 1, Math.floor(v)));
    const f = p.map((v, i) => v - i0[i]);
    const out = [0, 0, 0];
    for (let dr = 0; dr < 2; dr++)
      for (let dg = 0; dg < 2; dg++)
        for (let db = 0; db < 2; db++) {
          const w = (dr ? f[0] : 1 - f[0]) * (dg ? f[1] : 1 - f[1]) * (db ? f[2] : 1 - f[2]);
          const v = at(i0[0] + dr, i0[1] + dg, i0[2] + db);
          out[0] += v[0] * w; out[1] += v[1] * w; out[2] += v[2] * w;
        }
    return out;
  };
  return { size, data, sample };
}
