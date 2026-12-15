// Makes a film's sound effects from a short score, with no samples to license: whoosh, riser, impact, click, tick, swell, drone.
// Times are when a sound LANDS (its loudest point), so a hit is written at the frame it belongs to. Output: 48 kHz stereo WAV.
// Synthesised sound is a starting point: someone must listen, and real recordings often beat it.
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run } from './lib/run.mjs';

const SR = 48000; const TAU = Math.PI * 2;
const rng = (seed) => { let a = seed >>> 0 || 1; return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 2147483648 - 1; }; };
const buf = (sec) => new Float32Array(Math.max(1, Math.round(sec * SR)));
// band-pass whose centre moves: gives noise a direction
const sweep = (x, hz, q) => { let lo = 0; let band = 0; for (let i = 0; i < x.length; i++) { const f = 2 * Math.sin(Math.PI * Math.min(0.22, hz(i / x.length) / SR)); lo += f * band; const hi = x[i] - lo - band / q; band += f * hi; x[i] = band; } return x; };
const noise = (n, r) => { const x = new Float32Array(n); for (let i = 0; i < n; i++) x[i] = r(); return x; };
const norm = (x, to = 1) => { let m = 0; for (const v of x) m = Math.max(m, Math.abs(v)); if (m) for (let i = 0; i < x.length; i++) x[i] *= to / m; return x; };

// Each maker returns the sound and the second inside it that must land on the cue.
export const MAKERS = {
  // air moved by something passing: grows, peaks, drops away. weight 0 light, 1 heavy
  whoosh({ length = 0.7, weight = 0.5, r }) {
    const x = noise(buf(length).length, r); const top = 2600 - 1900 * weight; const peak = 0.62;
    sweep(x, (p) => 160 + top * Math.exp(-(((p - peak) / 0.26) ** 2)), 1.1);
    for (let i = 0; i < x.length; i++) { const p = i / x.length; x[i] *= p < peak ? (p / peak) ** 2.4 : Math.exp(-(p - peak) * 9); }
    return { x: norm(x), land: length * peak };
  },
  // expectation: ends exactly on the cue
  riser({ length = 1.6, weight = 0.5, r }) {
    const x = noise(buf(length).length, r); sweep(x, (p) => 180 + (2400 - 1400 * weight) * p ** 2.2, 1.6); let ph = 0;
    for (let i = 0; i < x.length; i++) { const p = i / x.length; ph += (TAU * (55 + 55 * p * p)) / SR; x[i] = (x[i] * 0.8 + Math.sin(ph) * 0.25) * p ** 2.6 * Math.min(1, (1 - p) * 90); }
    return { x: norm(x), land: length };
  },
  // three layers: a short knock, a body that falls in pitch, a low tail
  impact({ length = 1.8, weight = 0.6, r }) {
    const x = buf(length); const n = noise(x.length, r); let ph = 0; let s = 0; const f0 = 110 - 45 * weight;
    for (let i = 0; i < x.length; i++) { const t = i / SR; ph += (TAU * (f0 * 0.5 + f0 * Math.exp(-t * 22))) / SR; s += (n[i] - s) * 0.12; x[i] = Math.sin(ph) * Math.exp(-t * (4.5 - 2.5 * weight)) + s * Math.exp(-t * 42) * 1.1 + n[i] * Math.exp(-t * 320) * 0.25; x[i] = Math.tanh(x[i] * 1.5); }
    return { x: norm(x), land: 0.006 };
  },
  // a small mechanism: two contacts close together, with the body it is mounted in
  click({ length = 0.16, weight = 0.5, r }) {
    const x = buf(length); const hit = (at, g) => { for (let i = Math.round(at * SR); i < x.length; i++) { const t = i / SR - at; x[i] += g * (r() * Math.exp(-t * 900) * 0.8 + Math.sin(TAU * (1500 - 900 * weight) * t) * Math.exp(-t * 210) + Math.sin(TAU * (240 - 90 * weight) * t) * Math.exp(-t * 60) * 0.9); } };
    hit(0, 0.45); hit(0.022 + 0.01 * weight, 1); return { x: norm(x), land: 0.022 + 0.01 * weight };
  },
  tick({ length = 0.06, weight = 0.3, r }) { const x = buf(length); for (let i = 0; i < x.length; i++) { const t = i / SR; x[i] = (Math.sin(TAU * (2600 - 1500 * weight) * t) + r() * 0.3) * Math.exp(-t * 170); } return { x: norm(x), land: 0.001 }; },
  // warm chord that opens and closes; `note` in Hz
  swell({ length = 4, note = 110, r }) {
    const x = buf(length); const parts = [1, 1.5, 2, 2.5198, 3].flatMap((m, k) => [-1, 1].map((d) => ({ f: note * m * (1 + d * 0.0016), g: 1 / (1 + k * 0.9), p: (r() + 1) * Math.PI })));
    for (let i = 0; i < x.length; i++) { const t = i / SR; const p = i / x.length; const open = Math.sin(Math.PI * Math.min(1, p)) ** 1.3; let v = 0; parts.forEach((q, k) => { v += Math.sin(TAU * q.f * t + q.p) * q.g * (k < 4 ? 1 : open); }); x[i] = v * open; }
    return { x: norm(x), land: length / 2 };
  },
  drone({ length = 10, note = 55, r }) {
    const x = buf(length); const n = noise(x.length, r); let s = 0; const ph = [0, 1, 2].map(() => (r() + 1) * Math.PI);
    for (let i = 0; i < x.length; i++) { const t = i / SR; const p = i / x.length; s += (n[i] - s) * 0.008; const e = Math.min(1, t / 1.2, (length - t) / 1.2); x[i] = (Math.sin(TAU * note * t + ph[0]) * 0.7 + Math.sin(TAU * note * 2.003 * t + ph[1]) * 0.25 * (0.6 + 0.4 * Math.sin(TAU * 0.13 * t + ph[2])) + s * 5) * e * (1 + 0 * p); }
    return { x: norm(x), land: 0 };
  },
};

// Small room: four combs and two all-passes, different on each side
const room = (L, R, wet) => { const one = (src, off) => { const out = new Float32Array(src.length); for (const d of [1557, 1617, 1491, 1422]) { const b = new Float32Array(d + off); let k = 0; let lp = 0; for (let i = 0; i < src.length; i++) { const y = b[k]; lp += (y - lp) * 0.45; b[k] = src[i] + lp * 0.8; out[i] += y * 0.25; k = (k + 1) % b.length; } } for (const d of [225, 556]) { const b = new Float32Array(d + off); let k = 0; for (let i = 0; i < out.length; i++) { const y = b[k]; b[k] = out[i] + y * 0.5; out[i] = y - out[i] * 0.5; k = (k + 1) % b.length; } } return out; }; const a = one(L, 0); const c = one(R, 37); for (let i = 0; i < L.length; i++) { L[i] += a[i] * wet; R[i] += c[i] * wet; } };

export function render({ seconds, events, room: wet = 0.18, seed = 1, peak = 0.7 }) {
  if (!(seconds > 0)) throw new Error('the score needs "seconds"');
  const N = Math.round(seconds * SR); const L = new Float32Array(N); const R = new Float32Array(N); const placed = [];
  (events ?? []).forEach((e, k) => {
    const make = MAKERS[e.kind]; if (!make) throw new Error(`event ${k + 1}: unknown sound "${e.kind}"; use ${Object.keys(MAKERS).join(', ')}`);
    if (!Number.isFinite(e.at)) throw new Error(`event ${k + 1} (${e.kind}) needs "at" in seconds`);
    // a different seed each time, so a repeated sound is never an exact copy
    const { x, land } = make({ ...e, r: rng(seed * 7919 + k * 104729 + 13) });
    const g = 10 ** ((e.db ?? -6) / 20); const pan = Math.max(-1, Math.min(1, e.pan ?? 0)); const to = e.panTo ?? pan; const start = Math.round((e.at - land) * SR);
    for (let i = 0; i < x.length; i++) { const j = start + i; if (j < 0 || j >= N) continue; const a = ((pan + (to - pan) * (i / x.length) + 1) * Math.PI) / 4; L[j] += x[i] * g * Math.cos(a) * 1.414; R[j] += x[i] * g * Math.sin(a) * 1.414; }
    placed.push({ kind: e.kind, at: e.at, startsAt: Math.round((start / SR) * 1000) / 1000 });
  });
  if (wet > 0) room(L, R, wet);
  let m = 0; for (let i = 0; i < N; i++) m = Math.max(m, Math.abs(L[i]), Math.abs(R[i]));
  const s = m > peak ? peak / m : 1; const end = Math.round(0.02 * SR);
  const out = Buffer.alloc(44 + N * 4); out.write('RIFF', 0); out.writeUInt32LE(36 + N * 4, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(2, 22); out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 4, 28); out.writeUInt16LE(4, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(N * 4, 40);
  for (let i = 0; i < N; i++) { const e = Math.min(1, (N - i) / end) * s * 32767; out.writeInt16LE(Math.round(L[i] * e), 44 + i * 4); out.writeInt16LE(Math.round(R[i] * e), 46 + i * 4); }
  return { wav: out, placed };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2); const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  if (!a[0] || a[0].startsWith('--') || !opt('--out')) { console.error('usage: sound-kit.mjs <sounds.json> --out effects.wav [--music track.wav --mix final.wav [--music-from 0] [--music-db -8] [--lufs -14]]\n  sounds.json: {"seconds":15,"events":[{"kind":"click","at":2.5,"db":-8,"weight":0.6,"pan":0}]}'); process.exit(2); }
  try {
    const score = JSON.parse(readFileSync(a[0], 'utf8')); const r = render(score); writeFileSync(opt('--out'), r.wav);
    console.log(`${r.placed.length} sounds, ${score.seconds}s: ${opt('--out')}`);
    if (opt('--mix')) {
      // the music dips a little under the louder effects, then the whole mix is set to one loudness
      const T = Number(opt('--lufs') ?? -14); const fade = Math.max(0, score.seconds - 0.6);
      const chain = opt('--music') ? `[1:a]atrim=start=${Number(opt('--music-from') ?? 0)},asetpts=PTS-STARTPTS,aresample=${SR},volume=${Number(opt('--music-db') ?? -8)}dB,apad,atrim=0:${score.seconds},afade=t=out:st=${fade}:d=0.6[m];[0:a]asplit[e][k];[m][k]sidechaincompress=threshold=0.06:ratio=2.5:attack=5:release=220[d];[d][e]amix=inputs=2:normalize=0` : '[0:a]anull';
      const base = ['-hide_banner', '-nostats', '-y', '-i', opt('--out'), ...(opt('--music') ? ['-i', opt('--music')] : [])];
      const m = await run('ffmpeg', [...base, '-filter_complex', `${chain},loudnorm=I=${T}:TP=-1.5:LRA=11:print_format=json[o]`, '-map', '[o]', '-f', 'null', '-']);
      if (m.code !== 0) throw new Error(`mix failed: ${m.stderr.trim().split('\n').slice(-2).join(' ')}`);
      const j = JSON.parse(m.stderr.slice(m.stderr.lastIndexOf('{'), m.stderr.lastIndexOf('}') + 1));
      const w = await run('ffmpeg', [...base, '-filter_complex', `${chain},loudnorm=I=${T}:TP=-1.5:LRA=11:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset},aresample=${SR}[o]`, '-map', '[o]', '-c:a', 'pcm_s16le', opt('--mix')]);
      if (w.code !== 0) throw new Error(`mix failed: ${w.stderr.trim().split('\n').slice(-2).join(' ')}`);
      console.log(`mix: ${opt('--mix')} (was ${j.input_i} LUFS, aimed at ${T}). Listen to it: nothing here can.`);
    }
  } catch (e) { console.error(e.message); process.exit(1); }
}
