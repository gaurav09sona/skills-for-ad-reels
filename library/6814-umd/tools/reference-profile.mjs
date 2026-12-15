// Profiles a reference clip as a technique card: numbers only (pace, cuts, holds, energy rhythm, loudness).
// Learn the technique, never copy the identity: nothing from the picture is kept.
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { motionEnergy } from './motion-energy.mjs';
import { shotLengths } from './shot-lengths.mjs';
import { ffprobeJson, run } from './lib/run.mjs';

const HOLD = 0.002; // same low-motion threshold as motion-energy

export async function profileReference({ input }) {
  const probe = await ffprobeJson(input);
  const v = probe.streams.find((s) => s.codec_type === 'video');
  const hasAudio = probe.streams.some((s) => s.codec_type === 'audio');
  const sl = await shotLengths({ input });
  const me = await motionEnergy({ input, sampleFps: 10 });
  const e = me.samples.map((s) => s.energy).sort((a, b) => a - b);
  const median = e.length ? e[Math.floor(e.length / 2)] : 0;
  const peak = e.length ? e[e.length - 1] : 0;
  const mean = e.length ? e.reduce((a, b) => a + b, 0) / e.length : 0;
  const holdShare = me.samples.length ? me.samples.filter((s) => s.energy < HOLD).length / me.samples.length : 0;
  let audio = null;
  if (hasAudio) {
    const r = await run('ffmpeg', ['-hide_banner', '-nostats', '-i', input, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-']);
    const sum = r.stderr.split('Summary:').pop();
    const i = /\bI:\s+(-?[\d.]+)\s+LUFS/.exec(sum);
    audio = i ? { integratedLufs: Number(i[1]) } : null;
  }
  const [n, d] = String(v.avg_frame_rate).split('/').map(Number);
  const notes = [];
  if (sl.shots.length === 1) notes.push('one continuous shot (no cuts detected); soft joins and morphs may not register as cuts');
  return {
    duration: sl.duration,
    fps: d ? Math.round((n / d) * 100) / 100 : n,
    size: `${v.width}x${v.height}`,
    shots: sl.summary,
    cutsPer10s: Math.round(((sl.shots.length - 1) / sl.duration) * 100) / 10 * 10 / 10,
    holdShare: Math.round(holdShare * 100) / 100,
    energy: { median: Math.round(median * 10000) / 10000, peakToMean: mean > 0 ? Math.round((peak / mean) * 10) / 10 : null },
    audio,
    notes,
  };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const input = process.argv[2];
  if (!input) { console.error('usage: reference-profile.mjs <video>'); process.exit(2); }
  profileReference({ input }).then((p) => console.log(JSON.stringify(p, null, 2))).catch((e) => { console.error(e.message); process.exit(1); });
}
