#!/usr/bin/env node
/**
 * paperize.mjs — bake a Vox paper/newsprint treatment into a PNG asset.
 * Same algorithm as remotion/components/PaperizedImage.tsx, but offline,
 * for heavy assets or reuse across scenes. No GenAI; deterministic.
 *
 *   npm i @napi-rs/canvas
 *   node scripts/paperize.mjs input.jpg output.png [--mode newsprint|accent]
 *     [--width 1080] [--cell 4.2] [--angle 15] [--contrast 1.35]
 *     [--border 8] [--seed 11]
 *
 * Transparent input (pre-cut PNG, e.g. from local `rembg`) → scissors-cut paper
 * look with a paper border ring (§7c). Opaque input → newspaper-clipping look.
 */
import { createCanvas, loadImage } from '@napi-rs/canvas';
import { writeFile } from 'node:fs/promises';

const [, , inPath, outPath, ...rest] = process.argv;
if (!inPath || !outPath) {
  console.error('usage: node paperize.mjs <in> <out.png> [--mode newsprint|accent] [--width N] ...');
  process.exit(1);
}
const arg = (name, def) => {
  const i = rest.indexOf(`--${name}`);
  return i >= 0 ? rest[i + 1] : def;
};

const MODE = arg('mode', 'newsprint');
const PRESET = MODE === 'accent'
  ? { cell: 4.6, angle: 22, contrast: 1.5, paper: '#FFD21E', border: '#FBF6EA' }
  : { cell: 4.2, angle: 15, contrast: 1.35, paper: '#F4ECD8', border: '#F4ECD8' };
const INK = '#1C1A17';
const W = parseInt(arg('width', '1080'), 10);
const CELL = parseFloat(arg('cell', String(PRESET.cell)));
const ANGLE = parseFloat(arg('angle', String(PRESET.angle)));
const CONTRAST = parseFloat(arg('contrast', String(PRESET.contrast)));
const BORDER = parseInt(arg('border', '8'), 10);
const SEED = parseInt(arg('seed', '11'), 10);
const GRAIN = parseFloat(arg('grain', '0.12'));

const seededRandom = (seed) => {
  let a = seed >>> 0;
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

const img = await loadImage(inPath);
const H = Math.round((img.height / img.width) * W);
const pad = BORDER + 12;
const cw = W + pad * 2, ch = H + pad * 2;

const s = createCanvas(cw, ch);
const sc = s.getContext('2d');
sc.drawImage(img, pad, pad, W, H);
const data = sc.getImageData(0, 0, cw, ch).data;
const px = (x, y) => {
  x = Math.max(0, Math.min(cw - 1, x | 0));
  y = Math.max(0, Math.min(ch - 1, y | 0));
  const i = (y * cw + x) * 4;
  return {
    l: (0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]) / 255,
    a: data[i + 3] / 255,
  };
};

let transparent = 0, samples = 0;
for (let i = 3; i < data.length; i += 4 * 97) { samples++; if (data[i] < 16) transparent++; }
const isCutout = transparent > samples * 0.05;

const o = createCanvas(cw, ch);
const oc = o.getContext('2d');

if (isCutout) {
  const sil = createCanvas(cw, ch);
  const silc = sil.getContext('2d');
  silc.drawImage(s, 0, 0);
  silc.globalCompositeOperation = 'source-in';
  silc.fillStyle = PRESET.border;
  silc.fillRect(0, 0, cw, ch);
  for (let k = 0; k < 16; k++) {
    const a = (k / 16) * Math.PI * 2;
    oc.drawImage(sil, Math.cos(a) * BORDER, Math.sin(a) * BORDER);
  }
  oc.drawImage(sil, 0, 0);
} else {
  oc.fillStyle = PRESET.paper;
  oc.fillRect(0, 0, cw, ch);
}

oc.fillStyle = INK;
const A = (ANGLE * Math.PI) / 180;
const cosA = Math.cos(A), sinA = Math.sin(A);
const R = Math.hypot(cw, ch);
let dots = 0;
for (let v = -R; v < R; v += CELL) {
  for (let u = -R; u < R; u += CELL) {
    const x = cosA * u - sinA * v + cw / 2;
    const y = sinA * u + cosA * v + ch / 2;
    if (x < -CELL || x > cw + CELL || y < -CELL || y > ch + CELL) continue;
    const p = px(x, y);
    if (isCutout && p.a < 0.5) continue;
    const l = Math.max(0, Math.min(1, (p.l - 0.5) * CONTRAST + 0.5));
    const r = (1 - l) * CELL * 0.62;
    if (r < 0.25) continue;
    oc.beginPath(); oc.arc(x, y, r, 0, 6.2832); oc.fill(); dots++;
  }
}

if (GRAIN > 0) {
  const n = createCanvas(cw, ch);
  const nc = n.getContext('2d');
  const id = nc.createImageData(cw, ch);
  const rnd = seededRandom(SEED);
  for (let i = 0; i < id.data.length; i += 4) {
    const val = 185 + rnd() * 70;
    id.data[i] = val; id.data[i + 1] = val * 0.98; id.data[i + 2] = val * 0.92; id.data[i + 3] = 255;
  }
  nc.putImageData(id, 0, 0);
  oc.globalAlpha = GRAIN;
  oc.globalCompositeOperation = isCutout ? 'source-atop' : 'multiply';
  oc.drawImage(n, 0, 0);
}

await writeFile(outPath, o.toBuffer('image/png'));
console.log(
  `paperized ${inPath} → ${outPath} | mode=${MODE} cutout=${isCutout} ${cw}x${ch} dots=${dots}`
);
