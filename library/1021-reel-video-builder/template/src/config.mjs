import fs from 'node:fs';
import path from 'node:path';
import { loadImage } from '@napi-rs/canvas';
import { DEFAULT_THEME, DEFAULT_VIDEO, DEFAULT_SYNC } from './theme.mjs';
import { SCENES, SCENE_TYPES } from './draw/scenes.mjs';
import { setFont } from './draw/util.mjs';

const HEX = /^#[0-9a-f]{6}$/i;
const countWords = (s) => String(s || '').replace(/\*/g, '').trim().split(/\s+/).filter(Boolean).length;

export function parseArgs(argv) {
  const o = { _: [], flags: {} };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const [k, v] = a.slice(2).split('=');
      if (v !== undefined) o.flags[k] = v;
      else if (argv[i + 1] && !argv[i + 1].startsWith('--')) o.flags[k] = argv[++i];
      else o.flags[k] = true;
    } else o._.push(a);
  }
  return o;
}

export function specNames(root, spec = 'reel.json') {
  const file = path.resolve(root, spec);
  const base = path.basename(file, '.json');
  return {
    file, base,
    timings: path.join(path.dirname(file), base === 'reel' ? 'timings.json' : `${base}.timings.json`),
    out: path.join(root, 'out', base),
    stills: path.join(root, 'stills', base),
  };
}

export function estimateTimings(lines, sync) {
  let t = sync.lead;
  return lines.map((l) => {
    if (typeof l.start === 'number' && typeof l.end === 'number') { t = l.end + sync.gap; return { start: l.start, end: l.end }; }
    const d = Math.max(1.2, countWords(l.say || l.cap) / sync.wps);
    const o = { start: +t.toFixed(3), end: +(t + d).toFixed(3) };
    t = o.end + sync.gap;
    return o;
  });
}

export function loadProject(root, spec = 'reel.json', opts = {}) {
  const N = specNames(root, spec);
  if (!fs.existsSync(N.file)) throw new Error(`Spec not found: ${N.file}`);
  let raw;
  try { raw = JSON.parse(fs.readFileSync(N.file, 'utf8')); } catch (e) { throw new Error(`${path.basename(N.file)} is not valid JSON: ${e.message}`); }

  const P = {
    root, names: N, raw,
    meta: { brand: '', handle: '', language: 'en', kind: 'organic', disclaimer: '', audioDir: 'audio', ...(raw.meta || {}) },
    video: { ...DEFAULT_VIDEO, ...(raw.video || {}) },
    theme: { ...DEFAULT_THEME, ...(raw.theme || {}) },
    captions: { style: 'pop', size: 15, ...(raw.captions || {}) },
    sync: { ...DEFAULT_SYNC, ...(raw.sync || {}) },
    images: {},
  };
  setFont(P.theme.font);

  const lines = Array.isArray(raw.lines) ? raw.lines : [];
  let timings = null, source = 'spec';
  if (!opts.ignoreTimings && fs.existsSync(N.timings)) {
    timings = JSON.parse(fs.readFileSync(N.timings, 'utf8'));
    if (timings.count !== lines.length) {
      throw new Error(`${path.basename(N.timings)} was made for ${timings.count} lines but the spec has ${lines.length}. Run "npm run sync" (or "npm run estimate") again, or delete the timings file.`);
    }
    source = timings.source || 'timings';
  }
  const est = timings ? timings.lines : estimateTimings(lines, P.sync);
  if (!timings && lines.some((l) => typeof l.start !== 'number' || typeof l.end !== 'number')) source = 'estimate';
  P.timingSource = source;
  P.lines = lines.map((l, i) => ({ say: l.say || '', cap: String(l.cap || ''), start: est[i].start, end: est[i].end }));
  P.duration = P.lines.length ? P.lines[P.lines.length - 1].end + P.video.tail : 0;

  P.scenes = (Array.isArray(raw.scenes) ? raw.scenes : []).map((s) => {
    const { type, lines: ln, at, delays, ...props } = s;
    const a = Array.isArray(ln) ? ln[0] : ln, b = Array.isArray(ln) ? (ln[1] ?? ln[0]) : ln;
    return { type, a, b, at, delays, props, raw: s };
  });
  P.scenes.forEach((s, i) => {
    s.tin = i === 0 ? 0 : (P.lines[s.a] ? P.lines[s.a].start - 0.05 : 0);
    s.tout = Infinity;
  });
  P.scenes.forEach((s, i) => { if (P.scenes[i + 1]) s.tout = P.scenes[i + 1].tin; });
  return P;
}

export async function loadAssets(P) {
  const tryLoad = async (rel) => {
    const p = path.resolve(P.root, rel);
    return fs.existsSync(p) ? loadImage(p) : null;
  };
  if (P.theme.logoPosition !== 'none' || P.scenes.some((s) => s.props.icon === 'logo' || s.type === 'cta')) P.images.logo = await tryLoad(P.theme.logo);
  for (const s of P.scenes) if (s.props.image) P.images['cta-image'] = await tryLoad(s.props.image);
  return P;
}

// Static checks (no canvas needed). Returns { errors, warnings, notes }.
export function validate(P) {
  const errors = [], warnings = [], notes = [];
  const { width: W, height: H } = P.video;
  if (!(W > 0 && H > 0) || Math.abs(W / H - 9 / 16) > 0.01) errors.push(`video must be 9:16 (got ${W}x${H}). Use 1080x1920 or 720x1280.`);
  if (W % 2 || H % 2) errors.push('video width and height must be even numbers.');
  for (const k of ['bg', 'ink', 'dim', 'accent', 'good', 'bad']) if (!HEX.test(P.theme[k])) errors.push(`theme.${k} must be a 6-digit hex colour like #FFB020 (got "${P.theme[k]}").`);
  if (!['pop', 'line'].includes(P.captions.style)) errors.push('captions.style must be "pop" or "line".');
  if (!P.lines.length) errors.push('"lines" is empty. Add at least one line with a "cap".');
  P.lines.forEach((l, i) => {
    if (!l.cap.trim()) errors.push(`lines[${i}] has no "cap" (caption).`);
    if (!(l.end > l.start)) errors.push(`lines[${i}] end must be greater than start.`);
    if (i && l.start < P.lines[i - 1].end - 1e-6) warnings.push(`lines[${i}] starts before lines[${i - 1}] ends; captions will overlap.`);
    const wps = countWords(l.say || l.cap) / Math.max(0.1, l.end - l.start);
    if (P.timingSource !== 'audio' && wps > 3.2) warnings.push(`lines[${i}] is fast (${wps.toFixed(1)} words/s). Lengthen it or shorten the text.`);
  });
  if (!P.scenes.length) errors.push('"scenes" is empty. Add at least one scene.');
  const covered = new Set();
  let prevB = -1;
  P.scenes.forEach((s, i) => {
    const w = `scenes[${i}]`;
    if (!SCENE_TYPES.includes(s.type)) { errors.push(`${w}: unknown type "${s.type}". Use one of: ${SCENE_TYPES.join(', ')}.`); return; }
    if (!Number.isInteger(s.a) || !Number.isInteger(s.b) || s.a < 0 || s.b < s.a || s.b >= P.lines.length) { errors.push(`${w}: "lines" must be [first,last] indexes within 0..${P.lines.length - 1}.`); return; }
    if (s.a <= prevB) errors.push(`${w}: line ranges must ascend without overlapping (starts at ${s.a}, previous ended at ${prevB}).`);
    prevB = s.b;
    for (let k = s.a; k <= s.b; k++) covered.add(k);
    SCENES[s.type].check(s.props, P).forEach((m) => errors.push(`${w}: ${m}`));
    if (s.props.image && !fs.existsSync(path.resolve(P.root, s.props.image))) errors.push(`${w}: image not found: ${s.props.image}`);
  });
  P.lines.forEach((_, i) => { if (!covered.has(i)) warnings.push(`lines[${i}] has no scene. Every line should have one visual that proves it.`); });
  if (P.theme.logoPosition !== 'none' && !fs.existsSync(path.resolve(P.root, P.theme.logo))) warnings.push(`logo not found at ${P.theme.logo}; it will be skipped.`);
  if (!P.meta.brand) warnings.push('meta.brand is empty; the end card will show no brand name.');
  if (P.meta.kind === 'ad') {
    notes.push('AD CHECK: confirm every claim, price, rating and result shown is real and supplied by the owner (nothing invented).');
    notes.push('AD CHECK: avoid review-gating flows (steering only happy customers to public reviews), misleading before/after, and unverified results.');
    notes.push('AD CHECK: add meta.disclaimer if any outcome is dramatised. Re-read the platform ad policy before publishing; policies change.');
  }
  return { errors, warnings, notes };
}
