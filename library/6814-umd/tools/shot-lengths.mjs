// Cut detection and shot-length statistics for any video. Use median and spread, not the average: a mean hides
// a mix of very short and very long shots. The scene threshold is a starting value; soft transitions may be missed.
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run, ffprobeJson } from './lib/run.mjs';

export function summarize(shots) {
  const t = shots.map((s) => s.seconds).sort((a, b) => a - b);
  const n = t.length;
  if (!n) return { count: 0 };
  const mean = t.reduce((a, b) => a + b, 0) / n;
  const median = n % 2 ? t[(n - 1) / 2] : (t[n / 2 - 1] + t[n / 2]) / 2;
  const stddev = Math.sqrt(t.reduce((a, b) => a + (b - mean) ** 2, 0) / n);
  return { count: n, median, mean: Math.round(mean * 1000) / 1000, min: t[0], max: t[n - 1], stddev: Math.round(stddev * 1000) / 1000, underHalfSecond: t.filter((x) => x < 0.5).length };
}

export async function shotLengths({ input, threshold = 0.3 }) {
  const probe = await ffprobeJson(input);
  const duration = Number(probe.format.duration);
  const r = await run('ffmpeg', ['-v', 'error', '-i', input, '-an', '-vf', `select='gt(scene,${threshold})',metadata=print:file=-`, '-f', 'null', '-'], { timeoutMs: 600000 });
  if (r.code !== 0) throw new Error(`could not read ${input}: ${r.stderr.trim()}`);
  const cuts = [...r.stdout.matchAll(/pts_time:([\d.]+)/g)].map((m) => Number(m[1])).filter((t) => t > 0.05 && t < duration - 0.05);
  const bounds = [0, ...cuts, duration];
  const shots = bounds.slice(0, -1).map((s, i) => ({ start: Math.round(s * 1000) / 1000, seconds: Math.round((bounds[i + 1] - s) * 1000) / 1000 }));
  return { duration, shots, summary: summarize(shots) };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const input = process.argv[2];
  if (!input) { console.error('usage: shot-lengths.mjs <video>'); process.exit(2); }
  shotLengths({ input }).then((r) => console.log(JSON.stringify({ duration: r.duration, ...r.summary, shots: r.shots.map((s) => s.seconds) }))).catch((e) => { console.error(e.message); process.exit(1); });
}
