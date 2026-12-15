// Colour grading without extra software: reads a picture's tone and colour, writes a look as a standard .cube LUT, applies it.
// The .cube opens in Resolve, Premiere, After Effects, Blender and anything that uses OpenColorIO. If OpenColorIO's tools are
// installed, `view` also bakes an ACES display transform. Nothing is bundled and nothing is downloaded.
import { existsSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ffprobeJson, h264Encoder, hasBinary, run } from './lib/run.mjs';

// Starting looks, all gentle. Order: exposure, balance, contrast, split tone, saturation, film ends.
export const LOOKS = {
  clean: { contrast: 1.06, saturation: 1.04, shoulder: 0.1 },
  'warm-print': { temperature: 0.1, contrast: 1.12, pivot: 0.42, shadows: ['#24405a', 0.1], highlights: ['#ffd9a8', 0.1], saturation: 0.94, black: 0.02, shoulder: 0.35 },
  'cool-night': { temperature: -0.14, exposure: -0.12, contrast: 1.14, pivot: 0.36, shadows: ['#16314f', 0.14], highlights: ['#ffe7c4', 0.07], saturation: 0.9, shoulder: 0.25 },
  'soft-day': { exposure: 0.06, contrast: 0.94, pivot: 0.5, highlights: ['#fff1dd', 0.06], saturation: 0.96, black: 0.03, shoulder: 0.3 },
  silver: { contrast: 1.2, pivot: 0.45, saturation: 0.45, shoulder: 0.3 },
};
const KEYS = ['exposure', 'temperature', 'tint', 'contrast', 'pivot', 'shadows', 'highlights', 'saturation', 'black', 'shoulder', 'strength'];
const clamp = (v) => Math.max(0, Math.min(1, v));
const luma = (c) => 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
const hex = (h) => { const m = /^#?([0-9a-f]{6})$/i.exec(h); if (!m) throw new Error(`"${h}" is not a six-digit hex colour`); return [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16) / 255); };

export function gradeColour(rgb, look) {
  for (const k of Object.keys(look)) if (!KEYS.includes(k)) throw new Error(`unknown setting "${k}"; use ${KEYS.join(', ')}`);
  const { exposure = 0, temperature = 0, tint = 0, contrast = 1, pivot = 0.435, shadows, highlights, saturation = 1, black = 0, shoulder = 0, strength = 1 } = look;
  let c = rgb.map((v) => v * 2 ** (exposure / 2.2)); // exposure in stops, on display values
  const gain = [1 + temperature * 0.35, 1 - tint * 0.2, 1 - temperature * 0.35]; const l0 = luma(gain); c = c.map((v, i) => (v * gain[i]) / l0);
  c = c.map((v) => (v <= 0 ? 0 : pivot * (v / pivot) ** contrast)); // contrast turns around the pivot, so mid grey stays put
  const l = clamp(luma(c));
  for (const [t, w] of [[shadows, (1 - l) ** 2 * Math.min(1, l * 8)], [highlights, l ** 2 * Math.min(1, (1 - l) * 8)]]) {
    if (!t) continue; const h = hex(t[0]); const lh = luma(h) || 1e-6; c = c.map((v, i) => v + (h[i] - lh) * t[1] * w); // adds colour, not light
  }
  const m = luma(c); c = c.map((v) => m + (v - m) * saturation);
  if (shoulder > 0) { const k = 1 - 0.35 * shoulder; c = c.map((v) => (v <= k ? v : k + (1 - k) * (1 - Math.exp(-(v - k) / (1 - k))) * 1.0)); }
  c = c.map((v) => black + v * (1 - black));
  return c.map((v, i) => clamp(rgb[i] + (v - rgb[i]) * strength));
}

export function toCube(look, { size = 33, title = 'UMD look' } = {}) {
  const out = [`TITLE "${title}"`, `LUT_3D_SIZE ${size}`, 'DOMAIN_MIN 0 0 0', 'DOMAIN_MAX 1 1 1'];
  for (let b = 0; b < size; b++) for (let g = 0; g < size; g++) for (let r = 0; r < size; r++) out.push(gradeColour([r, g, b].map((v) => v / (size - 1)), look).map((v) => v.toFixed(6)).join(' '));
  return `${out.join('\n')}\n`;
}

// Numbers a colourist reads off the scopes, from frames across the file.
export async function readPicture({ input, frames = 12 }) {
  const p = await ffprobeJson(input); const d = Number(p.format.duration) || 0; const work = mkdtempSync(join(tmpdir(), 'umd-grade-')); const rows = [];
  try {
    const n = d > 0.2 ? frames : 1;
    for (let i = 0; i < n; i++) {
      const f = join(work, 'f.rgb'); const t = n === 1 ? 0 : ((i + 0.5) / n) * d;
      const r = await run('ffmpeg', ['-y', '-v', 'error', ...(t ? ['-ss', String(t)] : []), '-i', input, '-frames:v', '1', '-vf', 'scale=160:90:flags=area,format=rgb24', '-f', 'rawvideo', f]);
      if (r.code !== 0 || !existsSync(f)) continue; const b = readFileSync(f); if (!b.length) continue;
      const L = []; let sat = 0; let low = 0; let high = 0; const sh = [0, 0, 0, 0]; const hi = [0, 0, 0, 0];
      for (let k = 0; k < b.length; k += 3) { const c = [b[k] / 255, b[k + 1] / 255, b[k + 2] / 255]; const l = luma(c); L.push(l); const mx = Math.max(...c); sat += mx ? (mx - Math.min(...c)) / mx : 0; if (mx <= 0.008) low++; if (Math.min(...c) >= 0.992) high++; const z = l < 0.25 ? sh : l > 0.6 ? hi : null; if (z) { c.forEach((v, q) => { z[q] += v; }); z[3]++; } }
      L.sort((x, y) => x - y); const q = (x) => Math.round(L[Math.floor(x * (L.length - 1))] * 100); const N = L.length; const warm = (z) => (z[3] > N * 0.02 ? Math.round(((z[0] - z[2]) / z[3]) * 100) : null);
      rows.push({ t: Math.round(t * 100) / 100, black: q(0.01), shadow: q(0.1), mid: q(0.5), light: q(0.9), white: q(0.99), saturation: Math.round((sat / N) * 100), crushed: Math.round((low / N) * 100), clipped: Math.round((high / N) * 100), shadowWarmth: warm(sh), lightWarmth: warm(hi) });
    }
  } finally { rmSync(work, { recursive: true, force: true }); }
  if (!rows.length) throw new Error(`could not read any frame of ${input}`);
  const med = (k) => { const v = rows.map((r) => r[k]).filter((x) => x !== null).sort((a, b) => a - b); return v.length ? v[v.length >> 1] : null; };
  const notes = [];
  if (med('white') - med('black') < 45) notes.push('flat: little distance between black and white. Intended?');
  if (rows.some((r) => r.clipped > 12)) notes.push('large areas are pure white in some frames: detail there is gone');
  if (rows.filter((r) => r.crushed > 45).length > rows.length / 2) notes.push('most frames are largely pure black: check it on a phone in daylight');
  if (med('saturation') > 75) notes.push('very saturated throughout: give the eye a neutral somewhere');
  if (med('shadowWarmth') !== null && med('lightWarmth') !== null && Math.abs(med('shadowWarmth') - med('lightWarmth')) < 3) notes.push('shadows and lights share one temperature: the light may feel flat');
  return { median: Object.fromEntries(Object.keys(rows[0]).filter((k) => k !== 't').map((k) => [k, med(k)])), notes, rows };
}

const escapeFilter = (p) => resolve(p).replace(/\\/g, '/').replace(/([:'\\,;[\]])/g, '\\$1').replace(/ /g, '\\ ');
export async function applyLut({ input, lut, out, grain = 0 }) {
  if (resolve(input) === resolve(out)) throw new Error('the output would overwrite the source');
  const still = /\.(png|jpe?g|webp|tiff?)$/i.test(out);
  const work = mkdtempSync(join(tmpdir(), 'umd-lut-')); const safe = join(work, 'look.cube'); writeFileSync(safe, readFileSync(lut)); // a plain path inside the filter string
  try {
    // work at 16 bit so the grade itself does not band, then return to 8 bit with dither
    const vf = `format=gbrp16le,lut3d=file=${escapeFilter(safe)}:interp=tetrahedral${grain ? `,noise=alls=${grain}:allf=t` : ''},${still ? 'format=rgb24' : 'scale=out_color_matrix=bt709:out_range=tv:sws_dither=ed,format=yuv420p'}`;
    const r = await run('ffmpeg', ['-y', '-v', 'error', '-i', input, '-vf', vf, ...(still ? ['-frames:v', '1'] : ['-c:v', await h264Encoder(), '-b:v', '20M', '-c:a', 'copy', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart']), out], { timeoutMs: 1800000 });
    if (r.code !== 0) throw new Error(`grade failed: ${r.stderr.trim().slice(0, 300)}`);
  } finally { rmSync(work, { recursive: true, force: true }); }
}

export async function bakeView({ out, from = 'ACEScct', display = 'sRGB - Display', view = 'ACES 1.0 - SDR Video', config = 'ocio://default' }) {
  if (!(await hasBinary('ociobakelut'))) throw new Error('OpenColorIO tools are not installed. Looks made by this tool do not need them.');
  const r = await run('ociobakelut', ['--iconfig', config, '--inputspace', from, '--displayview', display, view, '--format', 'iridas_cube', '--cubesize', '33', out]);
  if (r.code !== 0) throw new Error(`ociobakelut: ${(r.stderr || r.stdout).trim().slice(0, 300)}`);
}

const lookOf = (s) => { if (LOOKS[s]) return LOOKS[s]; if (existsSync(s)) return JSON.parse(readFileSync(s, 'utf8')); throw new Error(`no look called "${s}": use ${Object.keys(LOOKS).join(', ')}, or a .json file`); };
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2); const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  try {
    if (a[0] === 'read' && a[1]) { const r = await readPicture({ input: a[1] }); console.log(JSON.stringify(a.includes('--all') ? r : { median: r.median, notes: r.notes })); }
    else if (a[0] === 'make' && a[1] && opt('--out')) { const look = lookOf(a[1]); writeFileSync(opt('--out'), toCube(opt('--strength') ? { ...look, strength: Number(opt('--strength')) } : look, { title: LOOKS[a[1]] ? a[1] : 'UMD look' })); console.log(opt('--out')); }
    else if (a[0] === 'apply' && a[1] && opt('--lut') && opt('--out')) { await applyLut({ input: a[1], lut: opt('--lut'), out: opt('--out'), grain: Number(opt('--grain') ?? 0) }); console.log(`${opt('--out')}: open it beside the original`); }
    else if (a[0] === 'view' && opt('--out')) { await bakeView({ out: opt('--out'), from: opt('--from') }); console.log(`${opt('--out')}: expects ${opt('--from') ?? 'ACEScct'} input, not ordinary video`); }
    else { console.error(`usage: grade.mjs read <video or image> [--all]\n       grade.mjs make <${Object.keys(LOOKS).join('|')}|look.json> --out look.cube [--strength 0.6]\n       grade.mjs apply <video or image> --lut look.cube --out graded.mp4 [--grain 4]\n       grade.mjs view --out aces.cube [--from ACEScct]   (needs OpenColorIO)`); process.exit(2); }
  } catch (e) { console.error(e.message); process.exit(1); }
}
