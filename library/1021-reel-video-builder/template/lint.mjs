// Checks the spec before rendering: structure, caption fit (real font metrics),
// pixel-level safe-zone check, scripts that need extra fonts. Exit code 1 on errors.
import './src/fatal.mjs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createCanvas } from '@napi-rs/canvas';
import { loadProject, loadAssets, validate, parseArgs } from './src/config.mjs';
import { registerFonts } from './src/fonts.mjs';
import { drawFrame, drawBackground, gridTransform } from './src/draw/frame.mjs';
import { layoutCaption } from './src/draw/captions.mjs';
import { SAFE, CONTENT } from './src/theme.mjs';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const args = parseArgs(process.argv.slice(2));
const P = loadProject(ROOT, args.flags.spec || 'reel.json');
const { errors, warnings, notes } = validate(P);
registerFonts(ROOT, P).forEach((w) => warnings.push(w));
await loadAssets(P);

const { width: W, height: H } = P.video;
const canvas = createCanvas(W, H), ctx = canvas.getContext('2d');

// caption fit
P.lines.forEach((l, i) => {
  const lay = layoutCaption(ctx, l.cap, P.captions.size);
  if (!lay.ok) errors.push(`lines[${i}] caption needs ${lay.rows.length} rows even at ${lay.fs}px. Shorten it: "${l.cap}"`);
  else if (lay.fs < P.captions.size - 2) warnings.push(`lines[${i}] caption shrank to ${lay.fs}px. Shorter text reads better.`);
});

// scripts that need extra fonts / have no spaces
const all = P.lines.map((l) => l.cap).concat(JSON.stringify(P.raw.scenes || []));
const needsFont = /[\u0600-\u06FF\u0980-\u0DFF\u0E00-\u0E7F\u3040-\u30FF\u4E00-\u9FFF\uAC00-\uD7AF]/;
if (all.some((s) => needsFont.test(s)) && !(P.theme.fontFiles || []).length) warnings.push('Text uses a script the bundled font does not cover (Latin and Devanagari are bundled). Add a font via theme.fontFiles and theme.font; see references/spec.md.');
if (all.some((s) => /[\u3040-\u30FF\u4E00-\u9FFF\u0E00-\u0E7F]/.test(s))) warnings.push('Chinese, Japanese and Thai have no spaces; the word wrapper cannot break lines there. Keep captions very short.');

// safe-zone pixel check: anything drawn outside the safe area (other than the background) is reported
const { sc, tx } = gridTransform(P);
const sx0 = Math.floor(tx + SAFE.left * sc), sx1 = Math.ceil(tx + SAFE.right * sc), sy0 = Math.floor(SAFE.top * sc), sy1 = Math.ceil(SAFE.bottom * sc);
drawBackground(ctx, P);
const bg = Buffer.from(canvas.data());
const times = new Set();
P.lines.forEach((l) => { times.add(+(l.start + Math.min((l.end - l.start) * 0.7, 3)).toFixed(2)); times.add(+(l.end - 0.05).toFixed(2)); });
P.scenes.forEach((s) => { if (P.lines[s.a]) times.add(+(P.lines[s.a].start + 0.9).toFixed(2)); });
let bad = 0;
for (const t of [...times].sort((a, b) => a - b)) {
  drawFrame(ctx, t, P);
  const d = canvas.data();
  let minX = W, maxX = -1, minY = H, maxY = -1;
  for (let y = 0; y < H; y++) {
    const inBand = y >= sy0 && y < sy1;
    for (let x = 0; x < W; x++) {
      if (inBand && x >= sx0 && x < sx1) { x = sx1 - 1; continue; }
      const k = (y * W + x) * 4;
      if (Math.abs(d[k] - bg[k]) > 2 || Math.abs(d[k + 1] - bg[k + 1]) > 2 || Math.abs(d[k + 2] - bg[k + 2]) > 2) {
        if (x < minX) minX = x; if (x > maxX) maxX = x; if (y < minY) minY = y; if (y > maxY) maxY = y;
      }
    }
  }
  if (maxX >= 0) { bad++; if (bad <= 4) errors.push(`content outside the safe area at t=${t}s (pixels x ${minX}-${maxX}, y ${minY}-${maxY}; safe is x ${sx0}-${sx1}, y ${sy0}-${sy1}).`); }
}
if (bad > 4) errors.push(`...and ${bad - 4} more times with content outside the safe area.`);

// scene content must stay above the caption zone (CONTENT bottom to safe bottom must be empty)
P.scenesOnly = true;
const zy0 = Math.ceil((CONTENT.y + CONTENT.h + 2) * sc), zy1 = Math.floor(SAFE.bottom * sc);
let intrude = 0;
for (const t of [...times].sort((a, b) => a - b)) {
  drawFrame(ctx, t, P);
  const d = canvas.data();
  let hit = false;
  for (let y = zy0; y < zy1 && !hit; y++) for (let x = sx0; x < sx1; x++) { const k = (y * W + x) * 4; if (Math.abs(d[k] - bg[k]) > 2 || Math.abs(d[k + 1] - bg[k + 1]) > 2 || Math.abs(d[k + 2] - bg[k + 2]) > 2) { hit = true; break; } }
  if (hit) { intrude++; if (intrude <= 3) errors.push(`scene content runs into the caption zone at t=${t}s. Use fewer or shorter items on that scene.`); }
}
if (intrude > 3) errors.push(`...and ${intrude - 3} more times with scene content in the caption zone.`);
P.scenesOnly = false;

warnings.forEach((w) => console.warn('warning:', w));
notes.forEach((n) => console.warn(n));
errors.forEach((e) => console.error('error:', e));
console.log(`\nChecked ${P.lines.length} lines, ${P.scenes.length} scenes, ${times.size} sample frames (timing: ${P.timingSource}).`);
console.log(errors.length ? `FAILED: ${errors.length} error(s).` : `PASSED with ${warnings.length} warning(s).`);
process.exit(errors.length ? 1 : 0);
