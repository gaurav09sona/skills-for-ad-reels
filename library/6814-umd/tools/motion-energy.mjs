// Motion-energy curve from any video file.
// energy = mean absolute difference between consecutive sampled frames, as a fraction of full scale (0..1).
// Static footage is ~0; a hard cut or fast move is much higher. Thresholds are starting values, not truths.
import { writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run } from './lib/run.mjs';

const LOW = 0.002; // below this a sample counts as "nothing is moving"
const FLAT_STDDEV = 0.003; // total variation below this across the clip counts as monotone

function parse(stdout) {
  const samples = [];
  let t = null;
  for (const line of stdout.split('\n')) {
    const pts = line.match(/pts_time:([\d.]+)/);
    if (pts) t = Number(pts[1]);
    const y = line.match(/lavfi\.signalstats\.YAVG=([\d.]+)/);
    if (y && t !== null) samples.push({ t: Math.round(t * 1000) / 1000, energy: Number(y[1]) / 255 });
  }
  return samples;
}

function runsWhere(samples, pred, step, minLen) {
  const out = [];
  let start = null;
  let last = null;
  for (const s of samples) {
    if (pred(s)) { if (start === null) start = s.t; last = s.t; }
    else if (start !== null) { out.push([start, last + step]); start = null; }
  }
  if (start !== null) out.push([start, last + step]);
  return out.filter(([a, b]) => b - a >= minLen);
}

function subtract(runs, holds) {
  let cur = runs;
  for (const h of holds) {
    cur = cur.flatMap(([a, b]) => {
      if (h.end <= a || h.start >= b) return [[a, b]];
      const parts = [];
      if (h.start > a) parts.push([a, h.start]);
      if (h.end < b) parts.push([h.end, b]);
      return parts;
    });
  }
  return cur;
}

export async function motionEnergy({ input, sampleFps = 10, holds = [], deadAirSec = 1.5 }) {
  const vf = `fps=${sampleFps},scale=160:-2,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-`;
  const r = await run('ffmpeg', ['-v', 'error', '-i', input, '-an', '-vf', vf, '-f', 'null', '-'], { timeoutMs: 600000 });
  if (r.code !== 0) throw new Error(`motion-energy could not read ${input}: ${r.stderr.trim()}`);
  const samples = parse(r.stdout);
  const step = 1 / sampleFps;
  const deadAir = subtract(runsWhere(samples, (s) => s.energy < LOW, step, deadAirSec), holds)
    .filter(([a, b]) => b - a >= deadAirSec)
    .map(([start, end]) => ({ start, end }));
  const e = samples.map((s) => s.energy);
  const mean = e.reduce((a, b) => a + b, 0) / (e.length || 1);
  const sd = Math.sqrt(e.reduce((a, b) => a + (b - mean) ** 2, 0) / (e.length || 1));
  const pileUps = runsWhere(samples, (s) => s.energy > mean + 2 * sd && sd > 0, step, 0.3).map(([start, end]) => ({ start, end }));
  return { samples, deadAir, pileUps, flat: sd < FLAT_STDDEV };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const input = a.find((x, i) => !x.startsWith('--') && a[i - 1] !== '--out');
  if (!input) { console.error('usage: motion-energy.mjs <input> [--out curve.json]'); process.exit(2); }
  try {
    const r = await motionEnergy({ input });
    const i = a.indexOf('--out');
    if (i >= 0) writeFileSync(a[i + 1], JSON.stringify(r, null, 2));
    console.log(JSON.stringify({ samples: r.samples.length, deadAir: r.deadAir, pileUps: r.pileUps, flat: r.flat }));
  } catch (e) { console.error(e.message); process.exit(1); }
}
