// Usage:
//   node sync.mjs              measure audio/01..NN.* (any common format), write timings.json + out/<name>.audio.wav
//   node sync.mjs --estimate   no audio: time lines from word counts (silent preview or captions-only video)
//   node sync.mjs --clear      delete timings.json and the synced audio
// Options: --spec file.json
// Optional background music: put audio/music.(mp3|wav|m4a|ogg). It is looped, lowered and ducked under the voice.
import './src/fatal.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadProject, estimateTimings, parseArgs } from './src/config.mjs';
import { runFfmpeg, durationOf } from './src/ffmpeg.mjs';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const args = parseArgs(process.argv.slice(2));
const P = loadProject(ROOT, args.flags.spec || 'reel.json', { ignoreTimings: true });
const N = P.raw.lines.length;
const { lead, gap, musicVolume, loudness } = P.sync;
const audioOut = `${P.names.out}.audio.wav`;
fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });
const write = (source, lines) => fs.writeFileSync(P.names.timings, JSON.stringify({ source, count: N, lines }, null, 2));
const fail = (m) => { console.error('error:', m); process.exit(1); };

if (args.flags.clear) {
  for (const f of [P.names.timings, audioOut]) if (fs.existsSync(f)) fs.rmSync(f);
  console.log('Cleared timings and synced audio.'); process.exit(0);
}

if (args.flags.estimate) {
  const bare = P.raw.lines.map((l) => ({ say: l.say, cap: l.cap }));
  const lines = estimateTimings(bare, P.sync);
  write('estimate', lines);
  if (fs.existsSync(audioOut)) fs.rmSync(audioOut);
  console.log(`Estimated timings for ${N} lines at ${P.sync.wps} words/s -> ${path.basename(P.names.timings)}. Total ${(lines[N - 1].end + P.video.tail).toFixed(1)} s.`);
  process.exit(0);
}

const dir = path.join(ROOT, P.meta.audioDir);
const names = fs.existsSync(dir) ? fs.readdirSync(dir) : [];
const pad = (i) => String(i).padStart(2, '0');
const files = [];
for (let i = 1; i <= N; i++) {
  const hits = names.filter((n) => n.startsWith(pad(i) + '.'));
  if (!hits.length) fail(`Missing ${P.meta.audioDir}/${pad(i)}.* (need ${N} files named 01..${pad(N)}). For a silent video run "npm run estimate".`);
  if (hits.length > 1) console.warn(`warning: several files for line ${i}: ${hits.join(', ')}; using ${hits[0]}`);
  files.push(path.join(dir, hits[0]));
}

// 1) trim leading/trailing silence of each take (TTS files often have it) and normalise format
const tmp = path.join(ROOT, 'out', 'tmp'); fs.rmSync(tmp, { recursive: true, force: true }); fs.mkdirSync(tmp, { recursive: true });
const trim = 'silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.04,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.12,areverse';
const clean = [], durs = [];
for (let i = 0; i < N; i++) {
  const out = path.join(tmp, pad(i + 1) + '.wav');
  const r = await runFfmpeg(['-y', '-i', files[i], '-af', trim, '-ar', '48000', '-ac', '1', out]);
  if (r.status !== 0 || !fs.existsSync(out)) fail(`ffmpeg could not read ${path.basename(files[i])}:\n${(r.stderr || '').slice(-600)}`);
  const d = await durationOf(out);
  if (!(d > 0.2)) fail(`${path.basename(files[i])} is empty or silent after trimming.`);
  clean.push(out); durs.push(d);
}

// 2) timings
let t = lead;
const lines = durs.map((d) => { const o = { start: +t.toFixed(3), end: +(t + d).toFixed(3) }; t += d + gap; return o; });
const total = lines[N - 1].end + P.video.tail;

// 3) mix: each take delayed to its start, optional ducked music, loudness normalised
const music = names.find((n) => /^music\.(mp3|wav|m4a|ogg|aac|flac)$/i.test(n));
const inputs = [];
clean.forEach((f) => inputs.push('-i', f));
if (music) inputs.push('-stream_loop', '-1', '-i', path.join(dir, music));
const parts = lines.map((l, i) => `[${i}:a]adelay=${Math.round(l.start * 1000)}:all=1[a${i}]`);
parts.push(`${lines.map((_, i) => `[a${i}]`).join('')}amix=inputs=${N}:normalize=0:duration=longest[v]`);
if (music) {
  parts.push(`[${N}:a]volume=${musicVolume},aresample=48000[m]`);
  parts.push('[v]asplit=2[v1][v2]');
  parts.push('[m][v2]sidechaincompress=threshold=0.02:ratio=9:attack=20:release=350[md]');
  parts.push('[v1][md]amix=inputs=2:normalize=0:duration=longest[mx]');
  parts.push(`[mx]loudnorm=I=${loudness}:TP=-1.5:LRA=11[out]`);
} else parts.push(`[v]loudnorm=I=${loudness}:TP=-1.5:LRA=11[out]`);
const r = await runFfmpeg(['-y', ...inputs, '-filter_complex', parts.join(';'), '-map', '[out]', '-ar', '48000', '-ac', '2', '-t', total.toFixed(3), audioOut]);
if (r.status !== 0) fail('ffmpeg mix failed (needs ffmpeg 4.4+):\n' + (r.stderr || '').slice(-800));

write('audio', lines);
console.log(`Synced ${N} takes${music ? ' + music' : ''}. Total ${total.toFixed(1)} s -> ${path.basename(P.names.timings)}, out/${path.basename(audioOut)}`);
console.log('Next: npm run stills (check captions), then npm run render');
