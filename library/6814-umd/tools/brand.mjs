// Authentic brand kit: validation of brand.json and a palette-adherence check on rendered frames.
// A brand kit is only authentic if every value has a source. Never redraw or imitate a logo or mascot.
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { contactSheet } from './contact-sheet.mjs';
import { oklab, normalizeHex } from './palettes/index.mjs';

const HEX = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i;
const TOLERANCE = 0.14; // OKLab distance: lighting and shading move colours; unverified starting value
const MIN_ON_PALETTE = 0.5; // below this share the frames are mostly off-brand (unverified starting value)

export function validateBrand(brand, { dir = '.' } = {}) {
  const findings = [];
  const add = (id, severity, message, evidence = 'brand.json') => findings.push({ id, severity, message, evidence });
  const s = brand.source;
  if (!s || !(s.url || s.path || (Array.isArray(s) && s.length))) add('brand-no-source', 3, 'the brand kit has no source (an official guidelines page, the installed product, or files the owner supplied); without one it is not authentic');
  for (const [role, c] of Object.entries(brand.palette ?? {})) {
    if (!c || !HEX.test(String(c.hex ?? ''))) add('brand-bad-hex', 3, `palette role "${role}" has no valid hex`, `palette.${role}`);
    else if (!String(c.source ?? '').trim()) add('brand-colour-no-source', 3, `palette role "${role}" (${c.hex}) has no source; write where the value came from`, `palette.${role}`);
  }
  for (const l of brand.logos ?? []) {
    if (l.redrawn) add('brand-logo-redrawn', 4, `logo "${l.id}" is marked redrawn; use the supplied file unmodified, never a redraw or imitation`, `logos.${l.id}`);
    if (!l.path || !existsSync(join(dir, l.path))) add('brand-logo-missing', 3, `logo "${l.id}" file not found at ${l.path}`, `logos.${l.id}`);
  }
  if (!(brand.logos ?? []).length && !String(brand.logoPolicy ?? '').trim()) add('brand-no-logo', 2, 'no logo files and no logoPolicy; ask the owner for the assets or state type-only with a reason');
  for (const f of brand.fonts ?? []) if (!String(f.licence ?? '').trim()) add('brand-font-no-licence', 2, `font "${f.family}" has no licence note`, `fonts.${f.family}`);
  return findings;
}

export async function brandCheck({ input, brand, count = 8 }) {
  const colours = Object.values(brand.palette ?? {}).map((c) => c.hex).filter((h) => HEX.test(String(h))).map(normalizeHex);
  if (!colours.length) throw new Error('brand.palette has no valid colours to check against');
  const labs = colours.map((h) => oklab(h));
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  const work = mkdtempSync(join(tmpdir(), 'umd-brand-'));
  let on = 0;
  let total = 0;
  const cache = new Map();
  try {
    const probe = await contactSheet({ input, outDir: work, count, timecode: false });
    for (const fr of probe.frames) {
      const raw = await new Promise((res, rej) => {
        const p = spawn('ffmpeg', ['-v', 'error', '-i', fr.path, '-vf', 'scale=48:-2', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']);
        const chunks = [];
        p.stdout.on('data', (d) => chunks.push(d));
        p.on('error', rej);
        p.on('close', () => res(Buffer.concat(chunks)));
      });
      for (let i = 0; i + 2 < raw.length; i += 3) {
        const key = (raw[i] << 16) | (raw[i + 1] << 8) | raw[i + 2];
        let hit = cache.get(key);
        if (hit === undefined) {
          const lab = oklab('#' + key.toString(16).padStart(6, '0'));
          hit = labs.some((c) => dist(lab, c) <= TOLERANCE);
          cache.set(key, hit);
        }
        total++;
        if (hit) on++;
      }
    }
    var frameCount = probe.frames.length; // eslint-disable-line no-var
  } finally {
    rmSync(work, { recursive: true, force: true });
  }
  const onPaletteShare = total ? on / total : 0;
  const findings = [];
  if (onPaletteShare < MIN_ON_PALETTE) findings.push({ id: 'off-brand-palette', severity: 3, message: `only ${(onPaletteShare * 100).toFixed(0)}% of sampled pixels are within the brand palette's tolerance; the piece does not read as this brand`, evidence: `brand check on ${frameCount} frames` });
  return { onPaletteShare: Math.round(onPaletteShare * 1000) / 1000, findings };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [cmd, a, b] = process.argv.slice(2);
  try {
    if (cmd === 'validate' && a) {
      const f = validateBrand(JSON.parse(readFileSync(a, 'utf8')), { dir: resolve(a, '..') });
      for (const x of f) console.log(`[${x.severity}] ${x.id}: ${x.message}`);
      console.log(f.length ? `${f.length} finding(s)` : 'brand kit valid');
      process.exit(f.some((x) => x.severity >= 3) ? 1 : 0);
    } else if (cmd === 'check' && a && b) {
      const r = await brandCheck({ input: a, brand: JSON.parse(readFileSync(b, 'utf8')) });
      console.log(JSON.stringify(r, null, 2));
    } else { console.error('usage: brand.mjs validate <brand.json> | brand.mjs check <video> <brand.json>'); process.exit(2); }
  } catch (e) { console.error(e.message); process.exit(1); }
}
