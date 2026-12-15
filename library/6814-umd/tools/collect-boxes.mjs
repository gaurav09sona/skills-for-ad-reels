// Turns the UMD_BOXES console lines (logged by a route's box probe) into the boxes.json that
// tools/analyze-boxes.mjs reads. Remotion: render with `--log=verbose` and pass the log here.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));

export function parseBoxLog(text) {
  const byFrame = new Map();
  let skipped = 0;
  let width;
  let height;
  for (const line of text.split('\n')) {
    const i = line.indexOf('UMD_BOXES ');
    if (i < 0) continue;
    try {
      const o = JSON.parse(line.slice(i + 'UMD_BOXES '.length));
      width ??= o.width;
      height ??= o.height;
      byFrame.set(o.frame, { frame: o.frame, boxes: o.boxes });
    } catch {
      skipped++;
    }
  }
  if (!byFrame.size) throw new Error('no UMD_BOXES samples found: render with --log=verbose and a composition that includes the box probe');
  return { width, height, skipped, frames: [...byFrame.values()].sort((a, b) => a.frame - b.frame) };
}

export function buildBoxesJson({ width, height, frames }, { safeArea, minHeightPct, expected, allow } = {}) {
  const out = { width, height, frames };
  if (minHeightPct !== undefined) out.minHeightPct = minHeightPct;
  if (expected) out.expected = expected;
  if (allow) out.allow = allow;
  if (safeArea) {
    const a = JSON.parse(readFileSync(join(here, 'platforms.json'), 'utf8')).safeAreas[safeArea];
    if (!a) throw new Error(`unknown safe area: ${safeArea}`);
    const [cw, ch] = a.canvas;
    out.safe = { top: Math.round((a.top * height) / ch), bottom: Math.round((a.bottom * height) / ch), left: Math.round((a.left * width) / cw), right: Math.round((a.right * width) / cw) };
  }
  return out;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const log = a.find((x, i) => !x.startsWith('--') && !['--safe', '--min-height', '--out', '--expected', '--allow'].includes(a[i - 1]));
  if (!log || !opt('--out')) { console.error('usage: collect-boxes.mjs <render.log> --out boxes.json [--safe reels] [--min-height 2] [--expected file.json] [--allow allow.json]'); process.exit(2); }
  try {
    const parsed = parseBoxLog(readFileSync(log, 'utf8'));
    const json = buildBoxesJson(parsed, { safeArea: opt('--safe'), minHeightPct: opt('--min-height') ? Number(opt('--min-height')) : undefined, expected: opt('--expected') ? JSON.parse(readFileSync(opt('--expected'), 'utf8')) : undefined, allow: opt('--allow') ? JSON.parse(readFileSync(opt('--allow'), 'utf8')) : undefined });
    writeFileSync(opt('--out'), JSON.stringify(json));
    console.log(JSON.stringify({ out: opt('--out'), frames: json.frames.length, skipped: parsed.skipped }));
  } catch (e) { console.error(e.message); process.exit(1); }
}
