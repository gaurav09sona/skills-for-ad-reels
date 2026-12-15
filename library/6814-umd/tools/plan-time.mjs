// Splits a fixed duration across items (shots) by weight, with a reading floor for text and an exact frame total.
// Floors: 0.3 s per word, at least 1 s for a text item; a pure image has a 12-frame (0.4 s at 30 fps) floor.
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

export function allocateTime({ seconds, fps = 30, items }) {
  if (!(seconds > 0)) throw new Error('seconds must be a positive number');
  if (!items?.length) throw new Error('at least one item is required');
  const total = Math.round(seconds * fps);
  const warnings = [];
  const w = items.map((it) => ({ id: it.id, weight: it.weight ?? 1, min: Math.max(it.words ? Math.max(1, 0.3 * it.words) * fps : 0, Math.round(0.4 * fps)) }));
  const minSum = w.reduce((s, x) => s + x.min, 0);
  let suggestCut = [];
  if (minSum > total) {
    warnings.push(`too many items for ${seconds}s: floors need ${(minSum / fps).toFixed(1)}s; shortening everything below its floor`);
    suggestCut = [...w].sort((a, b) => a.weight - b.weight).slice(0, Math.ceil((minSum - total) / Math.round(0.4 * fps))).map((x) => x.id);
  }
  // start from floors (scaled down if they do not fit), then share the remainder by weight; largest remainder keeps the total exact
  const floorScale = minSum > total ? total / minSum : 1;
  const frames = w.map((x) => Math.floor(x.min * floorScale));
  let rest = total - frames.reduce((a, b) => a + b, 0);
  const wsum = w.reduce((s, x) => s + x.weight, 0);
  const shares = w.map((x) => (rest * x.weight) / wsum);
  const adds = shares.map(Math.floor);
  let left = rest - adds.reduce((a, b) => a + b, 0);
  shares.map((s, i) => [s - Math.floor(s), i]).sort((a, b) => b[0] - a[0]).slice(0, left).forEach(([, i]) => adds[i]++);
  const out = [];
  let start = 0;
  w.forEach((x, i) => { const n = frames[i] + adds[i]; out.push({ id: x.id, startFrame: start, frames: n, seconds: Math.round((n / fps) * 100) / 100 }); start += n; });
  return { fps, totalFrames: total, items: out, warnings, suggestCut };
}

// Starting plan from ingest.json: every item at weight 1 with its words counted. Split, merge and weight it by hand.
export function planFromIngest(ingest, { seconds, fps = 30 }) {
  if (!ingest?.items?.length) throw new Error('the ingest file has no items');
  return { seconds, fps, items: ingest.items.map((it) => ({ id: it.id, weight: 1, words: (it.text ?? '').split(/\s+/).filter(Boolean).length })) };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const file = opt('--from') ?? a[0];
  if (!file || file.startsWith('--')) { console.error('usage: plan-time.mjs <plan.json>   ({"seconds":15,"fps":30,"items":[{"id":"a","weight":2,"words":8}]})\n   or: plan-time.mjs --from ingest/ingest.json --seconds 15 [--fps 30]   (prints a starting plan to edit)'); process.exit(2); }
  try {
    const data = JSON.parse(readFileSync(file, 'utf8'));
    const plan = opt('--from') ? planFromIngest(data, { seconds: Number(opt('--seconds')), fps: Number(opt('--fps') ?? 30) }) : data;
    const timed = allocateTime(plan);
    console.log(JSON.stringify(opt('--from') ? { plan, timed } : timed, null, 2));
  } catch (e) { console.error(e.message); process.exit(1); }
}
