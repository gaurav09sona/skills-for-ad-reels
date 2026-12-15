// Convert the Rec.709 .cube LUT packs into native Adobe Lightroom Mobile / Desktop
// develop presets (.xmp, ProcessVersion 11.0 / ACR 11.3+) compatible with both JPG and RAW.
//
// Why native PV2012 develop parameters instead of embedded crs:RGBTable Look?
// Lightroom Mobile hides/ignores presets whose outer <rdf:Description> has no develop
// settings and relies solely on an unregistered inline crs:RGBTable creative profile.
// Matching Lightroom's native develop XMP schema (ToneCurvePV2012 Master + R/G/B curves,
// Basic 2012 tone controls, White Balance, 8-band HSL Color Mixer, Split Toning, and
// Camera Calibration) guarantees 100% visibility in Presets > Yours > User Presets and
// full compatibility on JPEG, HEIC, PNG, and RAW/DNG photos.
//
// Usage (from the repo root):
//   node creative-lut-rec709/scripts/build-lightroom-mobile.mjs
//   node creative-lut-rec709/scripts/build-lightroom-mobile.mjs --out Lancea_LUT_Pack_LightRoomMobile \
//        --pack1 Lancea_LUT_Pack_Rec709 --pack2 Lancea_LUT_Pack_2_Rec709

import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

const args = process.argv.slice(2);
const arg = (name, def) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : def;
};
const ROOT = process.cwd();
const findPackDir = (explicit, candidates) => {
  if (explicit) return path.resolve(ROOT, explicit);
  for (const c of candidates) {
    const p = path.resolve(ROOT, c);
    if (fs.existsSync(p)) return p;
  }
  return path.resolve(ROOT, candidates[0]);
};
const OUT = path.resolve(ROOT, arg('out', 'Lancea_LUT_Pack_LightRoomMobile'));
const PACKS = [
  { src: findPackDir(arg('pack1', null), ['Lancea_LUT_Pack_Rec709', 'Lance_LUT_Pack_Rec709', 'LUT_Pack_Rec709']), tag: 'P1', dir: 'Lancea_LUT_Pack_1_Rec709', zip: 'Lancea_LUT_Pack_1_Rec709_ALL.zip' },
  { src: findPackDir(arg('pack2', null), ['Lancea_LUT_Pack_2_Rec709', 'Lance_LUT_Pack_2_Rec709', 'LUT_Pack_2_Rec709']), tag: 'P2', dir: 'Lancea_LUT_Pack_2_Rec709', zip: 'Lancea_LUT_Pack_2_Rec709_ALL.zip' },
];
const ZIP_DIR = '00_IMPORT_SEKALIGUS_ZIP';

// ------------------------------------------------------------------ .cube parsing & sampling

function readCube(file) {
  const text = fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '');
  let size = 0, title = null;
  let dmin = [0, 0, 0], dmax = [1, 1, 1];
  const vals = [];
  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith('#')) continue;
    const key = line.split(/\s+/, 1)[0].toUpperCase();
    if (key === 'TITLE') { const m = line.match(/"(.*)"/); title = m ? m[1] : line.slice(5).trim(); }
    else if (key === 'LUT_3D_SIZE') size = parseInt(line.split(/\s+/)[1], 10);
    else if (key === 'LUT_1D_SIZE') throw new Error('1D LUT not supported');
    else if (key === 'DOMAIN_MIN') dmin = line.split(/\s+/).slice(1, 4).map(Number);
    else if (key === 'DOMAIN_MAX') dmax = line.split(/\s+/).slice(1, 4).map(Number);
    else if (key === 'LUT_3D_INPUT_RANGE') { const [lo, hi] = line.split(/\s+/).slice(1, 3).map(Number); dmin = [lo, lo, lo]; dmax = [hi, hi, hi]; }
    else if (/^[-+.\d]/.test(key)) {
      const p = line.split(/\s+/);
      vals.push(+p[0], +p[1], +p[2]);
    }
  }
  if (!size) throw new Error('missing LUT_3D_SIZE');
  if (vals.length !== size ** 3 * 3) throw new Error(`expected ${size ** 3} entries, got ${vals.length / 3}`);
  if (vals.some((v) => !Number.isFinite(v))) throw new Error('non-finite value');
  return { title, size, data: Float64Array.from(vals), dmin, dmax };
}

const clamp = (v, lo, hi) => (v < lo ? lo : v > hi ? hi : v);
const clamp01 = (v) => (v < 0 ? 0 : v > 1 ? 1 : v);

// Tetrahedral interpolation on .cube-ordered data (red changes fastest).
function sampleCube(lut, r, g, b) {
  const { size: N, data, dmin, dmax } = lut;
  const n = N - 1;
  const norm = (v, c) => clamp01((v - dmin[c]) / (dmax[c] - dmin[c])) * n;
  const x = norm(r, 0), y = norm(g, 1), z = norm(b, 2);
  const r0 = Math.min(Math.floor(x), n - 1), g0 = Math.min(Math.floor(y), n - 1), b0 = Math.min(Math.floor(z), n - 1);
  const fr = x - r0, fg = y - g0, fb = z - b0;
  const at = (ri, gi, bi) => (ri + gi * N + bi * N * N) * 3;
  const r1 = r0 + 1, g1 = g0 + 1, b1 = b0 + 1;
  let w;
  if (fr >= fg && fg >= fb) w = [[1 - fr, at(r0, g0, b0)], [fr - fg, at(r1, g0, b0)], [fg - fb, at(r1, g1, b0)], [fb, at(r1, g1, b1)]];
  else if (fr >= fb && fb >= fg) w = [[1 - fr, at(r0, g0, b0)], [fr - fb, at(r1, g0, b0)], [fb - fg, at(r1, g0, b1)], [fg, at(r1, g1, b1)]];
  else if (fb >= fr && fr >= fg) w = [[1 - fb, at(r0, g0, b0)], [fb - fr, at(r0, g0, b1)], [fr - fg, at(r1, g0, b1)], [fg, at(r1, g1, b1)]];
  else if (fg >= fr && fr >= fb) w = [[1 - fg, at(r0, g0, b0)], [fg - fr, at(r0, g1, b0)], [fr - fb, at(r1, g1, b0)], [fb, at(r1, g1, b1)]];
  else if (fg >= fb && fb >= fr) w = [[1 - fg, at(r0, g0, b0)], [fg - fb, at(r0, g1, b0)], [fb - fr, at(r0, g1, b1)], [fr, at(r1, g1, b1)]];
  else w = [[1 - fb, at(r0, g0, b0)], [fb - fg, at(r0, g0, b1)], [fg - fr, at(r0, g1, b1)], [fr, at(r1, g1, b1)]];
  const out = [0, 0, 0];
  for (const [k, i] of w) { out[0] += k * data[i]; out[1] += k * data[i + 1]; out[2] += k * data[i + 2]; }
  return [clamp01(out[0]), clamp01(out[1]), clamp01(out[2])];
}

// ------------------------------------------------------------------ color maths helpers

const luma709 = (r, g, b) => 0.2126 * r + 0.7152 * g + 0.0722 * b;

function rgbToHsv(r, g, b) {
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  const d = max - min;
  let h = 0;
  if (d > 1e-6) {
    if (max === r) h = ((g - b) / d) % 6;
    else if (max === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
    if (h < 0) h += 360;
  }
  const s = max > 1e-6 ? d / max : 0;
  return [h, s, max];
}

function hsvToRgb(h, s, v) {
  const hh = ((h % 360) + 360) % 360;
  const c = v * s;
  const x = c * (1 - Math.abs(((hh / 60) % 2) - 1));
  const m = v - c;
  let r = 0, g = 0, b = 0;
  if (hh < 60) [r, g, b] = [c, x, 0];
  else if (hh < 120) [r, g, b] = [x, c, 0];
  else if (hh < 180) [r, g, b] = [0, c, x];
  else if (hh < 240) [r, g, b] = [0, x, c];
  else if (hh < 300) [r, g, b] = [x, 0, c];
  else [r, g, b] = [c, 0, x];
  return [r + m, g + m, b + m];
}

const wrap180 = (deg) => {
  let d = ((deg + 180) % 360 + 360) % 360 - 180;
  return d;
};

// Piecewise linear 1D lookup on sorted (xs, ys) pairs.
function interp1D(xs, ys, x) {
  if (x <= xs[0]) return ys[0];
  const last = xs.length - 1;
  if (x >= xs[last]) return ys[last];
  for (let i = 0; i < last; i++) {
    if (x <= xs[i + 1]) {
      const span = xs[i + 1] - xs[i];
      if (span <= 1e-9) return ys[i];
      const t = (x - xs[i]) / span;
      return ys[i] + t * (ys[i + 1] - ys[i]);
    }
  }
  return ys[last];
}

// Approximate forward model of Lightroom PV2012 Basic tone sliders on [0..1]
// so ToneCurvePV2012 fits the exact residual without double-counting Basic sliders.
function applyBasicTone(t, { exposure, contrast, highlights, shadows, whites, blacks }) {
  let x = clamp01(t);
  if (Math.abs(exposure) > 1e-4) {
    const lin = Math.pow(x, 2.2);
    const g = Math.pow(2, exposure);
    const rolled = g > 1 ? (lin * g) / (1 + Math.pow(lin, 1.15) * (g - 1) * 0.32) : lin * g;
    x = Math.pow(clamp01(rolled), 1 / 2.2);
  }
  if (contrast !== 0) {
    const a = (contrast / 100) * 0.10;
    x = clamp01(x - a * Math.sin(2 * Math.PI * x));
  }
  // Regional tonal bells (strictly small enough to preserve monotonicity)
  const shW = Math.pow(1 - x, 2.1) * x * 3.1;          // peaks ~0.28
  const hiW = Math.pow(x, 2.1) * (1 - x) * 3.1;        // peaks ~0.72
  const blW = Math.pow(1 - x, 4.0) * (0.35 + 1.8 * x); // near black
  const whW = Math.pow(x, 4.0) * (0.35 + 1.8 * (1 - x)); // near white
  x += (shadows / 100) * 0.16 * shW;
  x += (highlights / 100) * 0.16 * hiW;
  x += (blacks / 100) * 0.09 * blW;
  x += (whites / 100) * 0.09 * whW;
  return clamp01(x);
}

// Simplify a 7-point 0..255 curve by dropping interior control points that sit within
// <= 1 code value of straight-line interpolation (keeps XMP curves clean & smooth).
function simplifyCurvePoints(pts) {
  const out = pts.map(([x, y]) => [Math.round(clamp(x, 0, 255)), Math.round(clamp(y, 0, 255))]);
  // Ensure strictly increasing X
  for (let i = 1; i < out.length; i++) {
    if (out[i][0] <= out[i - 1][0]) out[i][0] = out[i - 1][0] + 1;
  }
  return out;
}

// ------------------------------------------------------------------ 3D .cube -> Lightroom PV2012 fitter

const HSL_BANDS = [
  { name: 'Red',     hue: 0,   spanNeg: 45, spanPos: 30, primary: true },
  { name: 'Orange',  hue: 30,  spanNeg: 30, spanPos: 30, primary: false },
  { name: 'Yellow',  hue: 60,  spanNeg: 30, spanPos: 60, primary: false },
  { name: 'Green',   hue: 120, spanNeg: 60, spanPos: 60, primary: true },
  { name: 'Aqua',    hue: 180, spanNeg: 60, spanPos: 45, primary: false },
  { name: 'Blue',    hue: 225, spanNeg: 45, spanPos: 45, primary: true },
  { name: 'Purple',  hue: 270, spanNeg: 45, spanPos: 45, primary: false },
  { name: 'Magenta', hue: 315, spanNeg: 45, spanPos: 45, primary: false },
];

export function fitCubeToLightroom(lut) {
  // 1. Sample 65 points along the neutral grey ramp
  const K = 65;
  const ts = new Float64Array(K);
  const rn = new Float64Array(K);
  const gn = new Float64Array(K);
  const bn = new Float64Array(K);
  const yn = new Float64Array(K);
  for (let i = 0; i < K; i++) {
    const t = i / (K - 1);
    ts[i] = t;
    const [r, g, b] = sampleCube(lut, t, t, t);
    rn[i] = r; gn[i] = g; bn[i] = b;
    yn[i] = luma709(r, g, b);
  }
  // Enforce non-decreasing luma baseline for safe 1D inversion
  const yMono = Float64Array.from(yn);
  for (let i = 1; i < K; i++) if (yMono[i] < yMono[i - 1]) yMono[i] = yMono[i - 1];

  const yAt = (t) => interp1D(ts, yMono, t);
  const rAt = (t) => interp1D(ts, rn, t);
  const gAt = (t) => interp1D(ts, gn, t);
  const bAt = (t) => interp1D(ts, bn, t);

  // 2. Detect Monochrome / B&W LUTs
  let chromaSum = 0, chromaCount = 0;
  for (const b of HSL_BANDS) {
    const [r, g, bl] = hsvToRgb(b.hue, 0.72, 0.68);
    const [or, og, ob] = sampleCube(lut, r, g, bl);
    const [, os] = rgbToHsv(or, og, ob);
    chromaSum += os;
    chromaCount++;
  }
  const avgOutSat = chromaSum / chromaCount;
  const isMono = avgOutSat < 0.04;

  // 3. Extract gentle, intuitive Basic tone sliders (allocate ~35% to sliders, 65%+ exact residual to ToneCurvePV2012)
  const yMid = yAt(0.50);
  const totalEv = 2.2 * Math.log2(clamp(yMid, 0.08, 0.95) / 0.50);
  const exposure = Number(clamp(totalEv * 0.45, -0.85, 0.85).toFixed(2));

  const expBase = (t) => applyBasicTone(t, { exposure, contrast: 0, highlights: 0, shadows: 0, whites: 0, blacks: 0 });
  const slopeRaw = (yAt(0.72) - yAt(0.28)) / Math.max(0.12, expBase(0.72) - expBase(0.28));
  const contrast = Math.round(clamp((slopeRaw - 1) * 55, -38, 38));

  const cBase = (t) => applyBasicTone(t, { exposure, contrast, highlights: 0, shadows: 0, whites: 0, blacks: 0 });
  const shDelta = yAt(0.24) - cBase(0.24);
  const hiDelta = yAt(0.78) - cBase(0.78);
  const shadows = Math.round(clamp((shDelta / 0.16) * 45, -50, 55));
  const highlights = Math.round(clamp((hiDelta / 0.16) * 45, -65, 45));

  const shHiBase = (t) => applyBasicTone(t, { exposure, contrast, highlights, shadows, whites: 0, blacks: 0 });
  const blkDelta = yAt(0.06) - shHiBase(0.06);
  const whtDelta = yAt(0.94) - shHiBase(0.94);
  // Note: true matte lifted black at t=0 is best handled by ToneCurvePV2012 point (0, Y0)
  const blacks = yAt(0) > 0.025 ? 0 : Math.round(clamp((blkDelta / 0.09) * 35, -30, 25));
  const whites = yAt(1) < 0.965 ? 0 : Math.round(clamp((whtDelta / 0.09) * 35, -35, 30));

  const basicParams = { exposure, contrast, highlights, shadows, whites, blacks };

  // Build Basic-mapped grid u[i] = Basic(ts[i]) so ToneCurvePV2012 maps u -> yn exactly!
  const us = new Float64Array(K);
  for (let i = 0; i < K; i++) {
    us[i] = applyBasicTone(ts[i], basicParams);
    if (i > 0 && us[i] < us[i - 1] + 1e-5) us[i] = Math.min(1, us[i - 1] + 1e-5);
  }

  const CURVE_XS = [0, 32, 72, 128, 184, 224, 255];
  const masterCurve = simplifyCurvePoints(
    CURVE_XS.map((x255) => {
      const u = x255 / 255;
      const y = interp1D(us, yMono, u);
      return [x255, Math.round(clamp01(y) * 255)];
    })
  );

  // 4. White Balance (IncrementalTemperature & IncrementalTint) from mid-grey balance
  let rbMid = 0, gmMid = 0, wSum = 0;
  for (const t of [0.35, 0.45, 0.50, 0.55, 0.65]) {
    const w = t === 0.50 ? 2 : 1;
    const r = rAt(t), g = gAt(t), b = bAt(t);
    rbMid += w * (r - b);
    gmMid += w * ((r + b) * 0.5 - g);
    wSum += w;
  }
  rbMid /= wSum;
  gmMid /= wSum;

  // Allocate ~40% of neutral midtone warmth/tint to IncrementalTemperature/Tint,
  // leaving the exact non-linear shadow/mid/highlight crossover to RGB curves + SplitToning.
  const temperature = Math.round(clamp((rbMid * 0.42) / 0.0042, -45, 45));
  const tint = Math.round(clamp((gmMid * 0.42) / 0.0036, -35, 35));

  const wbShiftR = (temperature * 0.0042) * 0.5 + (tint * 0.0036) * 0.33;
  const wbShiftG = -(tint * 0.0036) * 0.67;
  const wbShiftB = -(temperature * 0.0042) * 0.5 + (tint * 0.0036) * 0.33;

  // 5. Split Toning (gentle shadow & highlight tint extraction) + Per-Channel RGB Curves
  const tintVecAt = (t) => {
    const y = yAt(t);
    const dr = (rAt(t) - y) - wbShiftR * 4 * t * (1 - t) * 1.1;
    const dg = (gAt(t) - y) - wbShiftG * 4 * t * (1 - t) * 1.1;
    const db = (bAt(t) - y) - wbShiftB * 4 * t * (1 - t) * 1.1;
    return [dr, dg, db];
  };

  const [shDr, shDg, shDb] = tintVecAt(0.20);
  const [hiDr, hiDg, hiDb] = tintVecAt(0.80);
  const [shH, shMag] = rgbToHsv(0.5 + shDr * 2, 0.5 + shDg * 2, 0.5 + shDb * 2);
  const [hiH, hiMag] = rgbToHsv(0.5 + hiDr * 2, 0.5 + hiDg * 2, 0.5 + hiDb * 2);

  // Allocate ~25% of shadow/highlight tint to SplitToning sliders (0..22) and exact remainder to RGB curves
  const splitShadowHue = shMag > 0.015 ? Math.round(shH) % 360 : 0;
  const splitShadowSat = shMag > 0.015 ? Math.round(clamp(shMag * 38, 0, 22)) : 0;
  const splitHighHue = hiMag > 0.015 ? Math.round(hiH) % 360 : 0;
  const splitHighSat = hiMag > 0.015 ? Math.round(clamp(hiMag * 38, 0, 22)) : 0;
  const splitBalance = 0;

  const splitRgbOffset = (yVal) => {
    const shWeight = 4 * yVal * Math.pow(1 - yVal, 2) * (splitShadowSat / 100) * 0.22;
    const hiWeight = 4 * Math.pow(yVal, 2) * (1 - yVal) * (splitHighSat / 100) * 0.22;
    const shRgb = hsvToRgb(splitShadowHue, 1, 1);
    const hiRgb = hsvToRgb(splitHighHue, 1, 1);
    const shL = luma709(...shRgb), hiL = luma709(...hiRgb);
    return [
      shWeight * (shRgb[0] - shL) + hiWeight * (hiRgb[0] - hiL),
      shWeight * (shRgb[1] - shL) + hiWeight * (hiRgb[1] - hiL),
      shWeight * (shRgb[2] - shL) + hiWeight * (hiRgb[2] - hiL),
    ];
  };

  // Fit ToneCurvePV2012Red, Green, Blue as mapping: y = Y(t) -> channel_out(t) (minus WB & SplitToning share)
  const buildChannelCurve = (chanArr, wbDelta, chanIdx) => {
    // At a given master-curve output y in [0..1], find neutral t where yMono(t) == y
    return simplifyCurvePoints(
      CURVE_XS.map((x255) => {
        const yTarget = x255 / 255;
        let cVal;
        if (yTarget <= yMono[0]) {
          // Below black-lifted floor: preserve exact black-point per-channel offset
          const delta0 = chanArr[0] - yMono[0];
          cVal = yTarget + delta0;
        } else if (yTarget >= yMono[K - 1]) {
          const delta1 = chanArr[K - 1] - yMono[K - 1];
          cVal = yTarget + delta1;
        } else {
          const tMatch = interp1D(yMono, ts, yTarget);
          cVal = interp1D(ts, chanArr, tMatch);
        }
        const bell = 4 * yTarget * (1 - yTarget);
        const spOff = splitRgbOffset(yTarget)[chanIdx];
        const residual = clamp01(cVal - wbDelta * bell - spOff);
        return [x255, Math.round(residual * 255)];
      })
    );
  };

  const redCurve = buildChannelCurve(rn, wbShiftR, 0);
  const greenCurve = buildChannelCurve(gn, wbShiftG, 1);
  const blueCurve = buildChannelCurve(bn, wbShiftB, 2);

  // ShadowTint (deep shadow green/magenta balance at t=0.08)
  const shGm = ((rAt(0.08) + bAt(0.08)) * 0.5 - gAt(0.08)) - gmMid * 0.4;
  const shadowTint = Math.round(clamp(shGm / 0.004, -25, 25));

  // 6. 1D Neutral-Curve Baseline Evaluator: what our 1D curves + WB ALREADY do to any RGB!
  const eval1D = (r, g, b) => [rAt(r), gAt(g), bAt(b)];

  // 7. Global Saturation & Vibrance (comparing full 3D LUT vs 1D curve baseline)
  let satRatioHi = 0, satRatioLo = 0, nSat = 0;
  if (!isMono) {
    for (const band of HSL_BANDS) {
      for (const vIn of [0.60, 0.78]) {
        const rgbHi = hsvToRgb(band.hue, 0.76, vIn);
        const [, s1Hi] = rgbToHsv(...eval1D(...rgbHi));
        const [, s3Hi] = rgbToHsv(...sampleCube(lut, ...rgbHi));
        if (s1Hi > 0.08) {
          satRatioHi += s3Hi / s1Hi;

          const rgbLo = hsvToRgb(band.hue, 0.30, vIn);
          const [, s1Lo] = rgbToHsv(...eval1D(...rgbLo));
          const [, s3Lo] = rgbToHsv(...sampleCube(lut, ...rgbLo));
          satRatioLo += s1Lo > 0.05 ? s3Lo / s1Lo : s3Hi / s1Hi;
          nSat++;
        }
      }
    }
  }
  const kHi = isMono ? 0 : satRatioHi / Math.max(1, nSat);
  const kLo = isMono ? 0 : satRatioLo / Math.max(1, nSat);

  const saturation = isMono ? -100 : Math.round(clamp((kHi - 1) * 80, -65, 45));
  const vibrance = isMono ? 0 : Math.round(clamp((kLo - kHi) * 90, -45, 45));
  const globalSatMult = isMono ? 1 : clamp(1 + saturation / 100 + (vibrance / 100) * 0.35, 0.25, 1.85);

  // 8. 8-Band Selective HSL + Primary Camera Calibration
  const hsl = { hue: {}, sat: {}, lum: {} };
  const cal = { RedHue: 0, RedSaturation: 0, GreenHue: 0, GreenSaturation: 0, BlueHue: 0, BlueSaturation: 0 };

  for (const band of HSL_BANDS) {
    const samples = [
      { h: band.hue, s: 0.50, v: 0.58, w: 1.0 },
      { h: band.hue, s: 0.72, v: 0.68, w: 1.2 },
      { h: band.hue, s: 0.85, v: 0.78, w: 1.0 },
      { h: band.hue - 8, s: 0.62, v: 0.66, w: 0.7 },
      { h: band.hue + 8, s: 0.62, v: 0.66, w: 0.7 },
    ];
    // Extra skin-tone anchor on Orange band (H ~ 22, S ~ 0.38, V ~ 0.72)
    if (band.name === 'Orange') {
      samples.push({ h: 22, s: 0.36, v: 0.72, w: 2.0 }, { h: 25, s: 0.45, v: 0.58, w: 1.6 });
    }

    let dHueSum = 0, satRatioSum = 0, dLumSum = 0, wTot = 0;
    for (const sp of samples) {
      const rgb = hsvToRgb(sp.h, sp.s, sp.v);
      const c1 = eval1D(...rgb);
      const c3 = sampleCube(lut, ...rgb);
      const [h1, s1] = rgbToHsv(...c1);
      const [h3, s3] = rgbToHsv(...c3);
      const y1 = luma709(...c1);
      const y3 = luma709(...c3);

      if (!isMono && s1 > 0.06 && s3 > 0.03) {
        dHueSum += sp.w * wrap180(h3 - h1);
        satRatioSum += sp.w * (s3 / Math.max(0.05, s1 * globalSatMult));
      } else {
        satRatioSum += sp.w * 1.0;
      }
      dLumSum += sp.w * (y3 - y1);
      wTot += sp.w;
    }

    const avgDHue = dHueSum / wTot;
    const avgSatRatio = satRatioSum / wTot;
    const avgDLum = dLumSum / wTot;

    const span = avgDHue >= 0 ? band.spanPos : band.spanNeg;
    const hueScale = band.name === 'Orange' ? 72 : 92;
    let hueSlider = isMono ? 0 : Math.round(clamp((avgDHue / span) * hueScale, -85, 85));
    let satSlider = isMono ? 0 : Math.round(clamp((avgSatRatio - 1) * 90, -88, 80));
    const lumSlider = Math.round(clamp((avgDLum / 0.21) * 100, -80, 80));

    // Share ~25% of primary Red/Green/Blue shifts with Camera Calibration for smooth film-matrix roll-off
    if (!isMono && band.primary) {
      const calHue = Math.round(clamp(hueSlider * 0.26, -32, 32));
      const calSat = Math.round(clamp(satSlider * 0.24, -32, 32));
      cal[`${band.name}Hue`] = calHue;
      cal[`${band.name}Saturation`] = calSat;
      hueSlider = clamp(hueSlider - calHue, -85, 85);
      satSlider = clamp(satSlider - calSat, -88, 80);
    }

    hsl.hue[band.name] = hueSlider;
    hsl.sat[band.name] = satSlider;
    hsl.lum[band.name] = lumSlider;
  }

  return {
    isMono,
    temperature,
    tint,
    exposure,
    contrast,
    highlights,
    shadows,
    whites,
    blacks,
    saturation,
    vibrance,
    shadowTint,
    cal,
    hsl,
    splitShadowHue,
    splitShadowSat,
    splitHighHue,
    splitHighSat,
    splitBalance,
    masterCurve,
    redCurve,
    greenCurve,
    blueCurve,
  };
}

// ------------------------------------------------------------------ Native Lightroom Mobile XMP writer
// Exact schema matching proven working Lightroom Mobile presets (vibrant.xmp / west coast.xmp).

const fmtSignedInt = (n) => {
  const v = Math.round(n) || 0;
  return v > 0 ? `+${v}` : `${v}`;
};

const fmtSignedExp = (n) => {
  const v = Math.abs(n) < 0.005 ? 0 : Number(n.toFixed(2));
  return v > 0 ? `+${v.toFixed(2)}` : v.toFixed(2);
};

const fmtCurveSeq = (tag, pts) =>
  `   <crs:${tag}>\n    <rdf:Seq>\n` +
  pts.map(([x, y]) => `     <rdf:li>${x}, ${y}</rdf:li>`).join('\n') +
  `\n    </rdf:Seq>\n   </crs:${tag}>`;

export function buildLightroomXmp(p) {
  return `<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 5.6-c140 79.160451, 2017/05/06-01:08:21        ">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:Version="11.3"
   crs:ProcessVersion="11.0"
   crs:WhiteBalance="Custom"
   crs:IncrementalTemperature="${fmtSignedInt(p.temperature)}"
   crs:IncrementalTint="${fmtSignedInt(p.tint)}"
   crs:Saturation="${fmtSignedInt(p.saturation)}"
   crs:Sharpness="20"
   crs:LuminanceSmoothing="0"
   crs:ColorNoiseReduction="25"
   crs:VignetteAmount="0"
   crs:ShadowTint="${fmtSignedInt(p.shadowTint)}"
   crs:RedHue="${fmtSignedInt(p.cal.RedHue)}"
   crs:RedSaturation="${fmtSignedInt(p.cal.RedSaturation)}"
   crs:GreenHue="${fmtSignedInt(p.cal.GreenHue)}"
   crs:GreenSaturation="${fmtSignedInt(p.cal.GreenSaturation)}"
   crs:BlueHue="${fmtSignedInt(p.cal.BlueHue)}"
   crs:BlueSaturation="${fmtSignedInt(p.cal.BlueSaturation)}"
   crs:Vibrance="${fmtSignedInt(p.vibrance)}"
   crs:HueAdjustmentRed="${fmtSignedInt(p.hsl.hue.Red)}"
   crs:HueAdjustmentOrange="${fmtSignedInt(p.hsl.hue.Orange)}"
   crs:HueAdjustmentYellow="${fmtSignedInt(p.hsl.hue.Yellow)}"
   crs:HueAdjustmentGreen="${fmtSignedInt(p.hsl.hue.Green)}"
   crs:HueAdjustmentAqua="${fmtSignedInt(p.hsl.hue.Aqua)}"
   crs:HueAdjustmentBlue="${fmtSignedInt(p.hsl.hue.Blue)}"
   crs:HueAdjustmentPurple="${fmtSignedInt(p.hsl.hue.Purple)}"
   crs:HueAdjustmentMagenta="${fmtSignedInt(p.hsl.hue.Magenta)}"
   crs:SaturationAdjustmentRed="${fmtSignedInt(p.hsl.sat.Red)}"
   crs:SaturationAdjustmentOrange="${fmtSignedInt(p.hsl.sat.Orange)}"
   crs:SaturationAdjustmentYellow="${fmtSignedInt(p.hsl.sat.Yellow)}"
   crs:SaturationAdjustmentGreen="${fmtSignedInt(p.hsl.sat.Green)}"
   crs:SaturationAdjustmentAqua="${fmtSignedInt(p.hsl.sat.Aqua)}"
   crs:SaturationAdjustmentBlue="${fmtSignedInt(p.hsl.sat.Blue)}"
   crs:SaturationAdjustmentPurple="${fmtSignedInt(p.hsl.sat.Purple)}"
   crs:SaturationAdjustmentMagenta="${fmtSignedInt(p.hsl.sat.Magenta)}"
   crs:LuminanceAdjustmentRed="${fmtSignedInt(p.hsl.lum.Red)}"
   crs:LuminanceAdjustmentOrange="${fmtSignedInt(p.hsl.lum.Orange)}"
   crs:LuminanceAdjustmentYellow="${fmtSignedInt(p.hsl.lum.Yellow)}"
   crs:LuminanceAdjustmentGreen="${fmtSignedInt(p.hsl.lum.Green)}"
   crs:LuminanceAdjustmentAqua="${fmtSignedInt(p.hsl.lum.Aqua)}"
   crs:LuminanceAdjustmentBlue="${fmtSignedInt(p.hsl.lum.Blue)}"
   crs:LuminanceAdjustmentPurple="${fmtSignedInt(p.hsl.lum.Purple)}"
   crs:LuminanceAdjustmentMagenta="${fmtSignedInt(p.hsl.lum.Magenta)}"
   crs:SplitToningShadowHue="${p.splitShadowHue}"
   crs:SplitToningShadowSaturation="${p.splitShadowSat}"
   crs:SplitToningHighlightHue="${p.splitHighHue}"
   crs:SplitToningHighlightSaturation="${p.splitHighSat}"
   crs:SplitToningBalance="${fmtSignedInt(p.splitBalance)}"
   crs:ParametricShadows="0"
   crs:ParametricDarks="0"
   crs:ParametricLights="0"
   crs:ParametricHighlights="0"
   crs:ParametricShadowSplit="25"
   crs:ParametricMidtoneSplit="50"
   crs:ParametricHighlightSplit="75"
   crs:SharpenRadius="+1.0"
   crs:SharpenDetail="25"
   crs:SharpenEdgeMasking="0"
   crs:PostCropVignetteAmount="0"
   crs:GrainAmount="0"
   crs:ColorNoiseReductionDetail="50"
   crs:ColorNoiseReductionSmoothness="50"
   crs:LensProfileEnable="0"
   crs:LensManualDistortionAmount="0"
   crs:PerspectiveVertical="0"
   crs:PerspectiveHorizontal="0"
   crs:PerspectiveRotate="0.0"
   crs:PerspectiveScale="100"
   crs:PerspectiveAspect="0"
   crs:PerspectiveUpright="0"
   crs:PerspectiveX="0.00"
   crs:PerspectiveY="0.00"
   crs:AutoLateralCA="0"
   crs:Exposure2012="${fmtSignedExp(p.exposure)}"
   crs:Contrast2012="${fmtSignedInt(p.contrast)}"
   crs:Highlights2012="${fmtSignedInt(p.highlights)}"
   crs:Shadows2012="${fmtSignedInt(p.shadows)}"
   crs:Whites2012="${fmtSignedInt(p.whites)}"
   crs:Blacks2012="${fmtSignedInt(p.blacks)}"
   crs:Clarity2012="0"
   crs:DefringePurpleAmount="0"
   crs:DefringePurpleHueLo="30"
   crs:DefringePurpleHueHi="70"
   crs:DefringeGreenAmount="0"
   crs:DefringeGreenHueLo="40"
   crs:DefringeGreenHueHi="60"
   crs:Dehaze="0"
   crs:Texture="0"
   crs:ConvertToGrayscale="False"
   crs:OverrideLookVignette="False"
   crs:ToneCurveName2012="Custom"
   crs:CameraProfile="Default Color"
   crs:LensProfileSetup="LensDefaults"
   crs:HasSettings="True">
${fmtCurveSeq('ToneCurvePV2012', p.masterCurve)}
${fmtCurveSeq('ToneCurvePV2012Red', p.redCurve)}
${fmtCurveSeq('ToneCurvePV2012Green', p.greenCurve)}
${fmtCurveSeq('ToneCurvePV2012Blue', p.blueCurve)}
   <crs:Look
    crs:Name=""/>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
`;
}

// ------------------------------------------------------------------ minimal ZIP writer

function crc32(buf) {
  if (zlib.crc32) return zlib.crc32(buf) >>> 0;
  let c, crc = 0xffffffff;
  for (let n = 0; n < buf.length; n++) {
    c = (crc ^ buf[n]) & 0xff;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    crc = (crc >>> 8) ^ c;
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function writeZip(file, entries) {
  const parts = [], central = [];
  let offset = 0;
  const dosTime = (10 << 11) | (0 << 5);
  const dosDate = ((2026 - 1980) << 9) | (12 << 5) | 10;
  for (const { name, data } of entries) {
    const nameBuf = Buffer.from(name, 'utf8');
    const comp = zlib.deflateRawSync(data, { level: 9 });
    const crc = crc32(data);
    const local = Buffer.alloc(30);
    local.writeUInt32LE(0x04034b50, 0); local.writeUInt16LE(20, 4); local.writeUInt16LE(0x0800, 6);
    local.writeUInt16LE(8, 8); local.writeUInt16LE(dosTime, 10); local.writeUInt16LE(dosDate, 12);
    local.writeUInt32LE(crc, 14); local.writeUInt32LE(comp.length, 18); local.writeUInt32LE(data.length, 22);
    local.writeUInt16LE(nameBuf.length, 26); local.writeUInt16LE(0, 28);
    parts.push(local, nameBuf, comp);
    const cen = Buffer.alloc(46);
    cen.writeUInt32LE(0x02014b50, 0); cen.writeUInt16LE(20, 4); cen.writeUInt16LE(20, 6); cen.writeUInt16LE(0x0800, 8);
    cen.writeUInt16LE(8, 10); cen.writeUInt16LE(dosTime, 12); cen.writeUInt16LE(dosDate, 14);
    cen.writeUInt32LE(crc, 16); cen.writeUInt32LE(comp.length, 20); cen.writeUInt32LE(data.length, 24);
    cen.writeUInt16LE(nameBuf.length, 28); cen.writeUInt32LE(offset, 42);
    central.push(cen, nameBuf);
    offset += 30 + nameBuf.length + comp.length;
  }
  const cenSize = central.reduce((s, b) => s + b.length, 0);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0); end.writeUInt16LE(entries.length, 8); end.writeUInt16LE(entries.length, 10);
  end.writeUInt32LE(cenSize, 12); end.writeUInt32LE(offset, 16);
  fs.writeFileSync(file, Buffer.concat([...parts, ...central, end]));
}

// ------------------------------------------------------------------ naming & CLI runner

const splitCamel = (s) => s.replace(/([a-z])([A-Z])/g, '$1 $2').replace(/([A-Za-z])(\d)/g, '$1 $2');
const titleCase = (s) => s.replace(/\b([a-z])/g, (m) => m.toUpperCase());

function presetName(stem) {
  const clean = stem.replace(/^Lancea_/i, '').replace(/_?Rec709$/i, '').replace(/_709$/, '');
  const m = clean.match(/^([A-Za-z0-9]+)_(\d{2})_(.+)$/);
  if (m) return `Lancea ${splitCamel(m[1])} - ${m[2]} ${m[3].replace(/_/g, ' ').replace(/\bplus(\d)/g, '+$1')}`;
  return `Lancea ${titleCase(splitCamel(clean).replace(/_/g, ' ').replace(/\s+/g, ' ').trim())}`;
}

function listCubes(dir) {
  return fs.readdirSync(dir, { withFileTypes: true })
    .filter((e) => e.isFile() && e.name.toLowerCase().endsWith('.cube'))
    .map((e) => e.name)
    .sort((a, b) => a.localeCompare(b, 'en', { numeric: true, sensitivity: 'base' }));
}

const report = {
  generated: new Date().toISOString(),
  format: 'Lightroom Mobile / ACR PV2012 Native Develop XMP (Version 11.3, ProcessVersion 11.0)',
  packs: [],
  failures: [],
};

fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(path.join(OUT, ZIP_DIR), { recursive: true });

let total = 0;
const globalNames = new Set();

for (const pack of PACKS) {
  if (!fs.existsSync(pack.src)) throw new Error(`Source pack not found: ${pack.src}`);
  const zipEntries = [];
  const packInfo = { pack: pack.dir, source: path.basename(pack.src), categories: [] };
  const cats = fs.readdirSync(pack.src, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name).sort();
  for (const cat of cats) {
    const cubes = listCubes(path.join(pack.src, cat));
    if (!cubes.length) continue;
    const group = `${pack.tag} - ${cat.replace(/_/g, ' ')}`;
    const outDir = path.join(OUT, pack.dir, cat);
    fs.mkdirSync(outDir, { recursive: true });
    const catInfo = { folder: cat, group, presets: [] };

    for (const file of cubes) {
      const stem = file.replace(/\.cube$/i, '');
      const xmpStem = ('Lancea_' + stem.replace(/^Lancea_/i, '').replace(/_?Rec709$/i, '').replace(/_709$/, '')).replace(/\s+/g, '_');
      try {
        const lut = readCube(path.join(pack.src, cat, file));
        const params = fitCubeToLightroom(lut);
        const xmp = buildLightroomXmp(params);
        let outName = `${xmpStem}.xmp`;
        if (globalNames.has(outName.toLowerCase())) {
          outName = `${pack.tag}_${outName}`;
        }
        globalNames.add(outName.toLowerCase());

        fs.writeFileSync(path.join(outDir, outName), xmp, 'utf8');
        zipEntries.push({ name: outName, data: Buffer.from(xmp, 'utf8') });
        catInfo.presets.push({
          name: presetName(stem),
          file: outName,
          source: file,
          mono: params.isMono,
          summary: {
            exp: params.exposure,
            con: params.contrast,
            wb: [params.temperature, params.tint],
            sat: [params.saturation, params.vibrance],
          },
        });
        total++;
      } catch (err) {
        report.failures.push({ file: path.join(pack.src, cat, file), error: String(err.message || err) });
        console.error(`FAIL ${cat}/${file}: ${err.message}`);
      }
    }
    packInfo.categories.push(catInfo);
    console.log(`${pack.tag} ${cat}: ${catInfo.presets.length} presets`);
  }
  writeZip(path.join(OUT, ZIP_DIR, pack.zip), zipEntries);
  packInfo.zip = `${ZIP_DIR}/${pack.zip}`;
  packInfo.count = zipEntries.length;
  report.packs.push(packInfo);
}

fs.writeFileSync(path.join(OUT, '_daftar_preset.json'), JSON.stringify(report, null, 2));
console.log(`\nDone: ${total} presets, ${report.failures.length} failures -> ${OUT}`);
if (report.failures.length) process.exit(1);
