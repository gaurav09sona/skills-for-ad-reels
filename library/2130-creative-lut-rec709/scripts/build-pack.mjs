// Build the full LUT pack: one folder per look, every variant as a .cube, plus preview sheets.
// Usage: node build-pack.mjs --out <dir> [--size 33] [--no-previews] [--only 01_Kodachrome_64]
import fs from 'node:fs';
import path from 'node:path';
import { buildCube, parseCube } from './lut-engine.mjs';
import { LOOKS, expandLook } from './looks.mjs';

const args = process.argv.slice(2);
const arg = (name, def) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : def;
};
const OUT = path.resolve(arg('out', 'Lancea_LUT_Pack_Rec709'));
const SIZE = parseInt(arg('size', '33'), 10);
const ONLY = arg('only', null);
const PREVIEWS = !args.includes('--no-previews');

let sharp = null;
if (PREVIEWS) {
  try { sharp = (await import('sharp')).default; } catch { console.warn('sharp not found, skipping previews'); }
}

// Test chart: ColorChecker, skin tones, grey ramp, hue sweep. Values are display-referred sRGB/Rec.709.
const CC = [
  [115, 82, 68], [194, 150, 130], [98, 122, 157], [87, 108, 67], [133, 128, 177], [103, 189, 170],
  [214, 126, 44], [80, 91, 166], [193, 90, 99], [94, 60, 108], [157, 188, 64], [224, 163, 46],
  [56, 61, 150], [70, 148, 73], [175, 54, 60], [231, 199, 31], [187, 86, 149], [8, 133, 161],
  [243, 243, 242], [200, 200, 200], [160, 160, 160], [122, 122, 121], [85, 85, 85], [52, 52, 52],
];
const SKIN = [
  [255, 224, 196], [241, 194, 167], [224, 172, 138], [198, 134, 103],
  [161, 102, 73], [120, 75, 55], [90, 56, 40], [60, 40, 30],
];
const W = 480, H = 320;

function hsv(h, s, v) {
  const c = v * s, x = c * (1 - Math.abs(((h / 60) % 2) - 1)), m = v - c;
  const t = h < 60 ? [c, x, 0] : h < 120 ? [x, c, 0] : h < 180 ? [0, c, x] : h < 240 ? [0, x, c] : h < 300 ? [x, 0, c] : [c, 0, x];
  return t.map((q) => q + m);
}

function chartPixel(x, y) {
  if (y < 160) {
    const i = Math.floor(y / 40) * 6 + Math.floor(x / 80);
    return CC[i].map((v) => v / 255);
  }
  if (y < 200) return SKIN[Math.floor(x / 60)].map((v) => v / 255);
  if (y < 230) { const v = x / (W - 1); return [v, v, v]; }
  const h = (x / W) * 360, t = (y - 230) / (H - 230);
  if (t < 0.5) return hsv(h, 1, 0.25 + 1.5 * t);
  return hsv(h, 1 - (t - 0.5) * 1.6, 1);
}

const CHART = new Float32Array(W * H * 3);
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) CHART.set(chartPixel(x, y), (y * W + x) * 3);

function renderThrough(sampler) {
  const buf = Buffer.alloc(W * H * 3);
  for (let i = 0; i < W * H; i++) {
    const c = [CHART[i * 3], CHART[i * 3 + 1], CHART[i * 3 + 2]];
    const o = sampler ? sampler(c) : c;
    for (let j = 0; j < 3; j++) buf[i * 3 + j] = Math.round(Math.min(1, Math.max(0, o[j])) * 255);
  }
  return buf;
}

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

async function contactSheet(title, tiles, file) {
  const cols = 3, pad = 16, labelH = 30, headH = 56;
  const rows = Math.ceil(tiles.length / cols);
  const sw = cols * W + (cols + 1) * pad, sh = headH + rows * (H + labelH + pad) + pad;
  const comps = [];
  let svg = `<svg width="${sw}" height="${sh}" xmlns="http://www.w3.org/2000/svg">` +
    `<text x="${pad}" y="38" font-family="Arial, sans-serif" font-size="26" font-weight="bold" fill="#eee">${esc(title)}</text>`;
  tiles.forEach((t, i) => {
    const cx = pad + (i % cols) * (W + pad), cy = headH + Math.floor(i / cols) * (H + labelH + pad);
    comps.push({ input: t.buf, raw: { width: W, height: H, channels: 3 }, left: cx, top: cy + labelH });
    svg += `<text x="${cx}" y="${cy + 21}" font-family="Arial, sans-serif" font-size="17" fill="#ccc">${esc(t.label)}</text>`;
  });
  svg += '</svg>';
  await sharp({ create: { width: sw, height: sh, channels: 3, background: '#1b1b1b' } })
    .composite([{ input: Buffer.from(svg), left: 0, top: 0 }, ...comps])
    .png().toFile(file);
}

// Validation: finite values in range, grey axis stays monotonic.
function validate(cube) {
  const issues = [];
  for (const v of cube.data) if (v.some((x) => !Number.isFinite(x) || x < 0 || x > 1)) { issues.push('value out of range'); break; }
  const n = cube.size;
  let prev = -1, maxDrop = 0;
  for (let i = 0; i < n; i++) {
    const v = cube.data[i + i * n + i * n * n];
    const y = 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
    if (y < prev) maxDrop = Math.max(maxDrop, prev - y);
    prev = y;
  }
  if (maxDrop > 0.002) issues.push(`grey axis not monotonic (drop ${maxDrop.toFixed(4)})`);
  const black = cube.data[0], white = cube.data[cube.data.length - 1];
  return { issues, black, white };
}

fs.mkdirSync(OUT, { recursive: true });
const previewDir = path.join(OUT, '_Previews');
if (sharp) fs.mkdirSync(previewDir, { recursive: true });
const original = renderThrough(null);
const report = [];
let count = 0;

for (const look of LOOKS) {
  if (ONLY && look.id !== ONLY) continue;
  const dir = path.join(OUT, look.id);
  fs.mkdirSync(dir, { recursive: true });
  const jobs = expandLook(look);
  const tiles = [{ label: 'Original (Rec.709 input)', buf: original }];
  const lines = [`# ${look.title}`, '', look.desc, '', 'Apply after CST Out (Rec.709 / Gamma 2.4 or sRGB).', '', '| File | Variant |', '|---|---|'];
  for (const job of jobs) {
    const text = buildCube({
      title: job.title, ops: job.ops, size: SIZE,
      comments: [
        'Creative look LUT, display-referred input and output.',
        'Place AFTER Color Space Transform (Output Gamma Rec.709 Gamma 2.4 or sRGB).',
        'Do not apply to log footage.',
      ],
    });
    const file = path.join(dir, job.file);
    fs.writeFileSync(file, text);
    const cube = parseCube(text);
    const v = validate(cube);
    report.push({ file: path.relative(OUT, file), ...v });
    lines.push(`| ${job.file} | ${job.name} |`);
    if (sharp) tiles.push({ label: job.name, buf: renderThrough(cube.sample) });
    count++;
  }
  fs.writeFileSync(path.join(dir, 'README.md'), lines.join('\n') + '\n');
  if (sharp) await contactSheet(look.title, tiles, path.join(previewDir, `${look.id}.png`));
  console.log(`${look.id}: ${jobs.length} LUTs`);
}

const bad = report.filter((r) => r.issues.length);
fs.writeFileSync(path.join(OUT, '_validation.json'), JSON.stringify(report, null, 1));
console.log(`\n${count} LUTs written to ${OUT}`);
console.log(bad.length ? `Issues:\n${bad.map((b) => `${b.file}: ${b.issues.join(', ')}`).join('\n')}` : 'Validation: all LUTs passed');
