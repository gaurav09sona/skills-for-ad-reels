// M1 stage A — media probe: the deterministic facts every other stage binds
// to. Wraps ffprobe and adds the content hash the manifest/EDL contracts
// require. No judgment lives here: it reports what the file is, flags what
// looks unusual, and leaves every decision to the agent steps in SKILL.md.
//
// Usage:  node scripts/probe-media.mjs <media-path> [--json]
// Exit:   0 = probed cleanly (warnings allowed), 1 = probe failed, 2 = usage.
import { createReadStream, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { pathToFileURL } from 'node:url';

const execFileP = promisify(execFile);

const HELP = `probe-media — deterministic facts about one media file

Usage:
  node scripts/probe-media.mjs <media-path> [--json]

Emits container, duration, size, MD5 (the hash manifests and EDLs bind to),
per-stream codec/dimensions/fps/channels, and warnings (no audio stream,
unusual fps, ...). Default output is human-readable; --json emits one JSON
object for pipelines.

Exit codes: 0 probed (warnings do not fail), 1 probe error, 2 usage error.`;

// Common broadcast/web rates; anything else earns a warning, not an error.
const USUAL_FPS = [23.976, 24, 25, 29.97, 30, 48, 50, 59.94, 60];

const parseRate = (rate) => {
  // ffprobe rates are "num/den" strings; "0/0" means unknown.
  const [num, den] = String(rate ?? '').split('/').map(Number);
  if (!num || !den) return null;
  return Math.round((num / den) * 1000) / 1000;
};

export const md5OfFile = (path) =>
  new Promise((resolve, reject) => {
    const hash = createHash('md5');
    createReadStream(path)
      .on('data', (chunk) => hash.update(chunk))
      .on('error', reject)
      .on('end', () => resolve(hash.digest('hex')));
  });

export async function probeMedia(path) {
  const size_bytes = statSync(path).size;
  const { stdout } = await execFileP('ffprobe', [
    '-v', 'error', '-show_format', '-show_streams', '-of', 'json', path,
  ]);
  const probe = JSON.parse(stdout);

  const duration = Number(probe.format?.duration);
  const streams = (probe.streams ?? []).map((s) => {
    const out = { index: s.index, type: s.codec_type, codec: s.codec_name };
    if (s.codec_type === 'video') {
      out.width = s.width;
      out.height = s.height;
      // nominal_fps is the declared timebase rate; fps the measured average.
      // Screen captures are routinely variable-rate, so both matter.
      out.nominal_fps = parseRate(s.r_frame_rate);
      out.fps = parseRate(s.avg_frame_rate);
      out.pix_fmt = s.pix_fmt;
      // Frame count and the stream's own duration, when the container carries
      // them (mp4 does). Determinism QC compares these — ffmpeg's framesync
      // pads the shorter input during psnr/ssim, so per-frame stats alone
      // cannot see a missing frame.
      const nbFrames = Number(s.nb_frames);
      out.nb_frames = s.nb_frames !== undefined && Number.isFinite(nbFrames) ? nbFrames : null;
      const streamDur = Number(s.duration);
      out.stream_duration_seconds = s.duration !== undefined && Number.isFinite(streamDur)
        ? Math.round(streamDur * 1000) / 1000 : null;
    }
    if (s.codec_type === 'audio') {
      out.channels = s.channels;
      out.sample_rate = Number(s.sample_rate) || null;
    }
    return out;
  });

  const warnings = [];
  const video = streams.filter((s) => s.type === 'video');
  const audio = streams.filter((s) => s.type === 'audio');
  if (video.length === 0) warnings.push('no video stream');
  if (audio.length === 0) {
    warnings.push('no audio stream (fine for silent sources; silent-output QC expects exactly this)');
  }
  for (const v of video) {
    if (v.fps == null && v.nominal_fps == null) {
      warnings.push(`video stream ${v.index}: frame rate unknown`);
      continue;
    }
    const nominal = v.nominal_fps ?? v.fps;
    if (!USUAL_FPS.some((u) => Math.abs(u - nominal) < 0.05)) {
      warnings.push(`video stream ${v.index}: unusual fps ${nominal}`);
    }
    if (v.fps != null && v.nominal_fps != null && Math.abs(v.fps - v.nominal_fps) > 0.5) {
      warnings.push(`video stream ${v.index}: variable frame rate suspected (average ${v.fps} vs nominal ${v.nominal_fps})`);
    }
  }
  if (!Number.isFinite(duration) || duration <= 0) {
    warnings.push('container reports no usable duration');
  }

  return {
    path,
    container: probe.format?.format_name ?? null,
    duration_seconds: Number.isFinite(duration) ? Math.round(duration * 100) / 100 : null,
    size_bytes,
    md5: await md5OfFile(path),
    streams,
    warnings,
  };
}

const printHuman = (r) => {
  const line = (k, v) => console.log(`  ${k.padEnd(18)}${v}`);
  console.log(r.path);
  line('container', r.container);
  line('duration', r.duration_seconds == null ? 'unknown' : `${r.duration_seconds} s`);
  line('size', `${r.size_bytes} bytes (${(r.size_bytes / 1e6).toFixed(1)} MB)`);
  line('md5', r.md5);
  for (const s of r.streams) {
    const desc = s.type === 'video'
      ? `${s.codec} ${s.width}x${s.height} @ ${s.nominal_fps ?? '?'} fps nominal, ${s.fps ?? '?'} avg (${s.pix_fmt})`
      : s.type === 'audio'
        ? `${s.codec} ${s.channels}ch ${s.sample_rate ?? '?'} Hz`
        : s.codec;
    line(`stream ${s.index}`, `${s.type}: ${desc}`);
  }
  for (const w of r.warnings) console.log(`  WARN  ${w}`);
};

const main = async () => {
  const args = process.argv.slice(2);
  if (args.includes('--help') || args.includes('-h')) { console.log(HELP); process.exit(0); }
  const json = args.includes('--json');
  const paths = args.filter((a) => !a.startsWith('--'));
  if (paths.length !== 1) { console.error(HELP); process.exit(2); }
  try {
    const result = await probeMedia(paths[0]);
    if (json) console.log(JSON.stringify(result, null, 2));
    else printHuman(result);
  } catch (err) {
    console.error(`probe failed: ${err.message}`);
    process.exit(1);
  }
};

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await main();
}
