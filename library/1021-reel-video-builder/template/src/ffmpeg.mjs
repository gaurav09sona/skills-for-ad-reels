import { spawnSync } from 'node:child_process';
import fs from 'node:fs';

let cached = null;
export async function ffmpegPath() {
  if (cached) return cached;
  if (process.env.FFMPEG && fs.existsSync(process.env.FFMPEG)) return (cached = process.env.FFMPEG);
  try {
    const m = await import('ffmpeg-static');
    if (m.default && fs.existsSync(m.default)) return (cached = m.default);
  } catch { /* fall through to system ffmpeg */ }
  return (cached = 'ffmpeg');
}

export async function runFfmpeg(args) {
  const bin = await ffmpegPath();
  const r = spawnSync(bin, ['-hide_banner', ...args], { encoding: 'utf8', maxBuffer: 1 << 26 });
  if (r.error) throw new Error(`Cannot run ffmpeg (${bin}): ${r.error.message}. Run "npm install" or install ffmpeg 4.4+ and retry.`);
  return r;
}

export async function durationOf(file) {
  const r = await runFfmpeg(['-i', file, '-f', 'null', '-']);
  const times = [...(r.stderr || '').matchAll(/time=(\d+):(\d+):(\d+(?:\.\d+)?)/g)];
  if (times.length) { const m = times[times.length - 1]; return +m[1] * 3600 + +m[2] * 60 + parseFloat(m[3]); }
  const d = /Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)/.exec(r.stderr || '');
  if (d) return +d[1] * 3600 + +d[2] * 60 + parseFloat(d[3]);
  throw new Error('Could not read duration of ' + file);
}
