// Delivery contract check on the FINISHED FILE (not the composition). Findings: severity 4 floor broken .. 1 polish.
import { readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run, ffprobeJson } from './lib/run.mjs';

const here = dirname(fileURLToPath(import.meta.url));

export function defaultLoudness() {
  return JSON.parse(readFileSync(join(here, 'platforms.json'), 'utf8')).loudness; // unverified starting values
}

function frac(s) {
  const [n, d] = String(s || '0/1').split('/').map(Number);
  return d ? n / d : n;
}

async function measureLoudness(input) {
  const r = await run('ffmpeg', ['-hide_banner', '-nostats', '-i', input, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], { timeoutMs: 600000 });
  const sum = r.stderr.split('Summary:').pop();
  const i = sum.match(/\bI:\s+(-?[\d.]+|-inf)\s+LUFS/);
  const p = sum.match(/True peak:[\s\S]*?Peak:\s+(-?[\d.]+|-inf)\s+dBFS/);
  if (!i) return null;
  return { integrated: Number(i[1]), truePeak: p ? Number(p[1]) : null };
}

export async function deliverCheck({ input, contract = {}, draft = false }) {
  const findings = [];
  const add = (id, severity, message, evidence) => findings.push({ id, severity, message, evidence });
  let probe;
  try {
    probe = await ffprobeJson(input);
  } catch (e) {
    add('truncated-file', 4, 'file is unreadable or truncated (no valid container)', e.message.slice(0, 200));
    return { ok: false, findings, measured: {} };
  }
  const v = probe.streams.find((s) => s.codec_type === 'video');
  const a = probe.streams.find((s) => s.codec_type === 'audio');
  if (!v) {
    add('no-video', 4, 'no video stream', 'ffprobe streams');
    return { ok: false, findings, measured: {} };
  }
  const duration = Number(probe.format.duration);
  const measured = {
    width: v.width, height: v.height, fps: frac(v.avg_frame_rate || v.r_frame_rate), duration,
    codec: v.codec_name, pixFmt: v.pix_fmt, hasAudio: Boolean(a), loudness: null,
  };
  const c = contract;
  // a low-fi draft may be scaled down, but must keep the delivery shape
  const scaledDraft = draft && c.width && c.height && v.width <= c.width && Math.abs(v.width / v.height - c.width / c.height) < 0.01;
  if (!scaledDraft && ((c.width && c.width !== v.width) || (c.height && c.height !== v.height))) {
    add('dimensions', 4, `expected ${c.width ?? '?'}x${c.height ?? '?'}, file is ${v.width}x${v.height}`, `ffprobe width=${v.width} height=${v.height}`);
  }
  if (c.fps && Math.abs(c.fps - measured.fps) > 0.1) add('fps', 3, `expected ${c.fps} fps, file is ${measured.fps.toFixed(3)}`, `ffprobe avg_frame_rate=${v.avg_frame_rate}`);
  if (c.minDurationSec && duration < c.minDurationSec) add('duration', 3, `duration ${duration.toFixed(2)}s is under ${c.minDurationSec}s`, `ffprobe duration=${duration}`);
  if (c.maxDurationSec && duration > c.maxDurationSec) add('duration', 3, `duration ${duration.toFixed(2)}s is over ${c.maxDurationSec}s`, `ffprobe duration=${duration}`);
  if (c.codec && c.codec !== v.codec_name) add('codec', 3, `expected codec ${c.codec}, file is ${v.codec_name}`, `ffprobe codec_name=${v.codec_name}`);
  if (c.pixFmt && c.pixFmt !== v.pix_fmt) add('pix-fmt', 3, `expected pixel format ${c.pixFmt}, file is ${v.pix_fmt}`, `ffprobe pix_fmt=${v.pix_fmt}`);
  if (c.audio === true && !a) add('no-audio', 4, 'contract requires audio but the file has no audio stream', 'ffprobe streams');
  if (c.loudness && a) {
    const l = await measureLoudness(input);
    measured.loudness = l;
    if (l && Number.isFinite(l.integrated) && Math.abs(l.integrated - c.loudness.integrated) > c.loudness.tolerance) {
      add('loudness', 2, `integrated ${l.integrated} LUFS, target ${c.loudness.integrated} ±${c.loudness.tolerance} (target unverified for the platform)`, 'ffmpeg ebur128 summary');
    }
    if (l && l.truePeak !== null && l.truePeak > c.loudness.truePeakMax) {
      add('true-peak', 3, `true peak ${l.truePeak} dBTP is above ${c.loudness.truePeakMax} dBTP`, 'ffmpeg ebur128 summary');
    }
  }
  return { ok: findings.every((f) => f.severity < 3), findings, measured };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const input = a.find((x) => !x.startsWith('--') && a[a.indexOf(x) - 1] !== '--contract');
  const ci = a.indexOf('--contract');
  if (!input) { console.error('usage: deliver-check.mjs <file> [--contract contract.json] [--draft]'); process.exit(2); }
  try {
    const contract = ci >= 0 ? JSON.parse(readFileSync(a[ci + 1], 'utf8')) : {};
    const r = await deliverCheck({ input, contract, draft: a.includes('--draft') });
    console.log(JSON.stringify(r, null, 2));
    process.exit(r.ok ? 0 : 1);
  } catch (e) { console.error(e.message); process.exit(2); }
}
