// M1 stage D — per-output QC: does this file actually match what the manifest
// declared, and are two renders of the same composition equivalent? Every
// check states expected vs actual and lands in qc-report.json; the exit code
// is a convenience, never the evidence — the report is the artefact.
//
// Determinism deliberately does NOT compare whole-file MD5s: the parity build
// showed video streams are not byte-stable at 70 s
// while audio streams are. So: audio stream hash must match exactly, video is
// judged per frame with PSNR/SSIM thresholds.
//
// Usage:  node scripts/qc-video.mjs <check|determinism> ... (see --help)
// Exit:   0 = every check passed, 1 = at least one FAIL (or tool error),
//         2 = usage.
import { mkdtempSync, writeFileSync, readFileSync, existsSync, mkdirSync } from 'node:fs';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { pathToFileURL } from 'node:url';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { loadValidated } from './contracts.mjs';
import { probeMedia } from './probe-media.mjs';

const execFileP = promisify(execFile);

// Defaults measured on the parity build's own determinism pair (two renders
// of one 70 s composition): audio byte-identical,
// 1567/2100 frames byte-identical, worst frame 39.21 dB PSNR / 0.993 SSIM.
// The parity report's off-hand "PSNR >= 45 dB" suggestion would have failed
// that very pair — these thresholds sit below what the engine actually
// achieves and above what a real regression produces (a brightness nudge of
// 0.06 measured 28.07 dB).
const PSNR_MIN_DEFAULT = 30;
const SSIM_MIN_DEFAULT = 0.98;
const DURATION_TOLERANCE_DEFAULT = 0.25;

// What a declared `format` implies about the actual file. A declared format
// this table cannot verify is a FAIL, not a skip: "QC passed" must never
// describe a file whose format check never ran.
const FORMATS = {
  'h264-mp4': { codecs: ['h264'], containers: ['mov,mp4,m4a,3gp,3g2,mj2'] },
  'h265-mp4': { codecs: ['hevc'], containers: ['mov,mp4,m4a,3gp,3g2,mj2'] },
  webm: { codecs: ['vp8', 'vp9', 'av1'], containers: ['matroska,webm'] },
  png: { codecs: ['png'], containers: ['png_pipe', 'image2'] },
  jpeg: { codecs: ['mjpeg'], containers: ['image2', 'jpeg_pipe'] },
};

// A silent output must contain NO audio stream; every other policy mixes down
// to exactly one track (the validated engine behaviour).
const AUDIO_STREAMS_FOR = {
  silent: 0,
  'narration-and-music': 1,
  'narration-only': 1,
  'music-only': 1,
};

const HELP = `qc-video — per-output QC and render-to-render determinism

Usage:
  node scripts/qc-video.mjs check <render> --manifest <m.yaml> --output-id <id>
       [--duration-tolerance ${DURATION_TOLERANCE_DEFAULT}] [--target-lufs <LUFS>] [--max-true-peak <dBTP>]
       [--report <path>] [--json]
  node scripts/qc-video.mjs determinism <a> <b>
       [--psnr-min ${PSNR_MIN_DEFAULT}] [--ssim-min ${SSIM_MIN_DEFAULT}] [--report <path>] [--json]

check    Compares one rendered file against the outputs[] entry that declared
         it: duration (within tolerance), dimensions, fps, codec/container
         (a declared format qc-video has no expectation for is a FAIL),
         audio-stream policy (silent means literally zero streams), loudness
         (integrated LUFS + true peak via ffmpeg ebur128), and the file-size /
         average-bitrate budgets when the output declares them. Loudness is
         only CHECKED when a target is passed; without one, a file that HAS
         audio is unverified and the verdict is INCOMPLETE, never PASS.
determinism  Two renders of the same composition. Both files must carry a
         video stream and identical decoded frame counts (ffmpeg's framesync
         pads the shorter input during psnr/ssim, so per-frame stats alone
         cannot see a missing frame). Every audio stream must hash equal byte
         for byte; video is judged per frame (PSNR/SSIM) because video
         streams are NOT byte-stable at 70 s (measured).
         Whole-file MD5 is recorded as provenance only, never as a verdict.

Verdicts: PASS, FAIL, or INCOMPLETE (a critical check could not run — the
file is unverified, which is not a pass). Both modes write qc-report.json
(--report to place it) and a human summary. Exit code alone is not
sufficient evidence — the report is the artefact.

Exit codes: 0 = verdict PASS, 1 = FAIL or INCOMPLETE (or a tool error),
2 = usage.`;

const fail = (msg, code = 1) => { console.error(`qc-video: ${msg}`); process.exit(code); };

const parseArgs = (argv) => {
  const args = { _: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (!a.startsWith('--')) { args._.push(a); continue; }
    const key = a.slice(2);
    if (key === 'json' || key === 'help') { args[key] = true; continue; }
    const val = argv[i + 1];
    if (val === undefined || (val.startsWith('--') && Number.isNaN(Number(val)))) fail(`--${key} needs a value`, 2);
    args[key] = val;
    i += 1;
  }
  return args;
};

const num = (v, name) => {
  const n = Number(v);
  if (!Number.isFinite(n)) fail(`${name} must be a number, got "${v}"`, 2);
  return n;
};

const r3 = (n) => Math.round(n * 1000) / 1000;

// ffmpeg writes its measurements to stderr and exits 0; we want the text.
const ffmpegText = async (fargs) => {
  try {
    const { stderr } = await execFileP('ffmpeg', ['-hide_banner', '-nostdin', ...fargs], { maxBuffer: 64 * 1024 * 1024 });
    return stderr;
  } catch (err) {
    throw new Error(`ffmpeg failed: ${String(err.stderr || err.message).slice(-1500)}`);
  }
};

const check = (id, status, expected, actual, note) => ({ id, status, expected, actual, ...(note ? { note } : {}) });

// Checks that make or break the claim "this file is what the manifest
// declared" (or, in determinism mode, "these two renders are equivalent").
// A skipped critical check means the claim was never tested: the verdict is
// INCOMPLETE, never PASS.
const CRITICAL = new Set(['duration', 'dimensions', 'fps', 'format', 'audio_policy', 'loudness',
  'video_streams', 'frame_count', 'geometry', 'audio_stream_count', 'audio_stream_hash',
  'video_min_psnr', 'video_min_ssim']);

const summarise = (checks) => {
  const summary = {
    pass: checks.filter((c) => c.status === 'pass').length,
    fail: checks.filter((c) => c.status === 'fail').length,
    warn: checks.filter((c) => c.status === 'warn').length,
    skipped: checks.filter((c) => c.status === 'skipped').length,
  };
  const incomplete = checks.filter((c) => c.status === 'skipped' && CRITICAL.has(c.id)).map((c) => c.id);
  const verdict = summary.fail > 0 ? 'FAIL' : incomplete.length ? 'INCOMPLETE' : 'PASS';
  return { ...summary, ...(incomplete.length ? { unverified: incomplete } : {}), verdict };
};

// ------------------------------------------------------------ measurement --
export const measureLoudness = async (file) => {
  const text = await ffmpegText(['-i', file, '-map', '0:a:0', '-af', 'ebur128=peak=true', '-f', 'null', '-']);
  const summary = text.slice(text.lastIndexOf('Summary:'));
  const grab = (re) => {
    const m = summary.match(re);
    return m ? Number(m[1]) : null;
  };
  return {
    integrated_lufs: grab(/I:\s*(-?[\d.]+)\s*LUFS/),
    loudness_range_lu: grab(/LRA:\s*(-?[\d.]+)\s*LU/),
    true_peak_dbtp: grab(/Peak:\s*(-?[\d.]+)\s*dBFS/),
  };
};

// Mean luma of one frame, used for the blank first/last frame check.
const frameLuma = async (file, seekArgs) => {
  const text = await ffmpegText([...seekArgs, '-i', file, '-frames:v', '1',
    '-vf', 'signalstats,metadata=print', '-f', 'null', '-']);
  const m = text.match(/lavfi\.signalstats\.YAVG=([\d.]+)/);
  return m ? Number(m[1]) : null;
};

// MD5 of one audio stream's own bytes — the hash the determinism contract endorses.
const audioStreamMd5 = async (file, index = 0) => {
  try {
    const { stdout } = await execFileP('ffmpeg', ['-hide_banner', '-nostdin', '-v', 'error',
      '-i', file, '-map', `0:a:${index}`, '-c', 'copy', '-f', 'md5', '-'], { maxBuffer: 1024 * 1024 });
    return stdout.trim().replace(/^MD5=/, '');
  } catch {
    return null; // no such audio stream
  }
};

// Decoded frame count: the container's nb_frames when it carries one (mp4
// does), else an actual decode count. Never inferred from psnr/ssim output —
// framesync pads the shorter input, which is exactly the blind spot this
// check exists to close.
const frameCount = async (file, videoStream) => {
  if (!videoStream) return null;
  if (videoStream.nb_frames !== null && videoStream.nb_frames !== undefined) return videoStream.nb_frames;
  try {
    const { stdout } = await execFileP('ffprobe', ['-v', 'error', '-select_streams', 'v:0',
      '-count_frames', '-show_entries', 'stream=nb_read_frames', '-of', 'json', file], { maxBuffer: 1024 * 1024 });
    const n = Number(JSON.parse(stdout).streams?.[0]?.nb_read_frames);
    return Number.isFinite(n) ? n : null;
  } catch {
    return null;
  }
};

// ----------------------------------------------------------------- check ---
export const qcCheck = async ({ file, manifest, output, durationTolerance, targetLufs, maxTruePeak }) => {
  const probe = await probeMedia(file);
  const video = probe.streams.find((s) => s.type === 'video') ?? null;
  const audioCount = probe.streams.filter((s) => s.type === 'audio').length;
  const checks = [];
  const isVideo = output.type === 'video';

  // 1. Duration.
  if (isVideo && output.duration_seconds !== undefined) {
    const delta = Math.abs((probe.duration_seconds ?? 0) - output.duration_seconds);
    checks.push(check('duration', delta <= durationTolerance ? 'pass' : 'fail',
      `${output.duration_seconds} s ±${durationTolerance}`,
      `${probe.duration_seconds} s (delta ${r3(delta)} s)`));
  } else if (isVideo) {
    checks.push(check('duration', 'skipped', 'not declared', `${probe.duration_seconds} s`,
      'the output declares no duration_seconds'));
  }

  // 2. Dimensions.
  const dims = video ? `${video.width}x${video.height}` : 'no video stream';
  checks.push(check('dimensions', dims === `${output.width}x${output.height}` ? 'pass' : 'fail',
    `${output.width}x${output.height}`, dims));

  // 3. Frame rate (nominal — a rendered file should declare exactly what it is).
  if (isVideo && output.fps !== undefined) {
    const actualFps = video?.nominal_fps ?? video?.fps ?? null;
    checks.push(check('fps', actualFps !== null && Math.abs(actualFps - output.fps) <= 0.02 ? 'pass' : 'fail',
      `${output.fps} fps`, actualFps === null ? 'unknown' : `${actualFps} fps nominal, ${video?.fps ?? '?'} avg`));
  }

  // 4. Codec and container. A declared format this script cannot verify is a
  //    FAIL: the manifest made a claim and QC could not test it, so the file
  //    must not leave with a PASS.
  const spec = FORMATS[output.format];
  if (!spec) {
    checks.push(check('format', 'fail', output.format,
      `${probe.container} / ${video?.codec ?? 'no video'}`,
      `qc-video has no expectation for format "${output.format}" (knows: ${Object.keys(FORMATS).join(', ')}) — an unverifiable declaration fails; add the format to FORMATS or fix the manifest`));
  } else {
    const codecOk = video ? spec.codecs.includes(video.codec) : false;
    const containerOk = spec.containers.some((c) => (probe.container ?? '').includes(c));
    checks.push(check('format', codecOk && containerOk ? 'pass' : 'fail',
      `${output.format} (${spec.codecs.join('|')} in ${spec.containers[0]})`,
      `${video?.codec ?? 'no video'} in ${probe.container}`));
  }

  // 5. Audio policy. "silent" means no audio stream at all, not a silent one.
  if (isVideo) {
    const expected = AUDIO_STREAMS_FOR[output.audio];
    if (expected === undefined) {
      checks.push(check('audio_policy', 'skipped', output.audio ?? 'not declared', `${audioCount} stream(s)`,
        'unknown audio policy'));
    } else {
      checks.push(check('audio_policy', audioCount === expected ? 'pass' : 'fail',
        `${output.audio} -> exactly ${expected} audio stream(s)`, `${audioCount} stream(s)`));
    }
  }

  // 6. Loudness — measured whenever audio exists; only judged against a
  //    declared target. A default target would be a guess about the mix.
  let loudness = null;
  if (audioCount > 0) {
    loudness = await measureLoudness(file);
    if (targetLufs === null && maxTruePeak === null) {
      checks.push(check('loudness', 'skipped', 'no target declared',
        `${loudness.integrated_lufs} LUFS, true peak ${loudness.true_peak_dbtp} dBTP, LRA ${loudness.loudness_range_lu} LU`,
        'this file HAS audio and no target was declared, so its loudness is unverified — the verdict is INCOMPLETE, not PASS. Pass --target-lufs / --max-true-peak (render-final passes the audio plan\'s master targets) to judge it'));
    } else {
      if (targetLufs !== null) {
        const delta = Math.abs(loudness.integrated_lufs - targetLufs);
        checks.push(check('loudness_integrated', delta <= 1.0 ? 'pass' : 'fail',
          `${targetLufs} LUFS ±1.0`, `${loudness.integrated_lufs} LUFS (delta ${r3(delta)})`));
      }
      if (maxTruePeak !== null) {
        checks.push(check('true_peak', loudness.true_peak_dbtp <= maxTruePeak ? 'pass' : 'fail',
          `<= ${maxTruePeak} dBTP`, `${loudness.true_peak_dbtp} dBTP`));
      }
    }
  } else if (isVideo && output.audio !== 'silent') {
    checks.push(check('loudness', 'skipped', 'audio expected', 'no audio stream to measure'));
  }

  // 7. Budgets, when declared.
  const budgets = output.budgets ?? {};
  if (budgets.max_file_size_bytes !== undefined) {
    checks.push(check('budget_file_size', probe.size_bytes <= budgets.max_file_size_bytes ? 'pass' : 'fail',
      `<= ${budgets.max_file_size_bytes} bytes`, `${probe.size_bytes} bytes (${(probe.size_bytes / 1e6).toFixed(1)} MB)`));
  }
  let avgKbps = null;
  if (probe.duration_seconds) avgKbps = r3((probe.size_bytes * 8) / probe.duration_seconds / 1000);
  if (budgets.max_avg_bitrate_kbps !== undefined) {
    checks.push(check('budget_bitrate', avgKbps !== null && avgKbps <= budgets.max_avg_bitrate_kbps ? 'pass' : 'fail',
      `<= ${budgets.max_avg_bitrate_kbps} kbps`, avgKbps === null ? 'unknown' : `${avgKbps} kbps`));
  }

  // 8. Blank first/last frame — a warn, not a fail: fades to black are a
  //    legitimate design, a fully black render is not.
  if (isVideo && video) {
    const first = await frameLuma(file, ['-ss', '0']);
    const last = await frameLuma(file, ['-sseof', '-0.2']);
    // Limited-range black is Y=16, full-range black is Y=0; 17 catches both.
    const blank = (y) => y !== null && y <= 17;
    checks.push(check('edge_frames', blank(first) || blank(last) ? 'warn' : 'pass',
      'first and last frame carry picture (mean luma > 17)',
      `mean luma first ${first ?? '?'} / last ${last ?? '?'}`,
      blank(first) || blank(last) ? 'an edge frame is essentially black — intended fade, or a broken render?' : undefined));
  }

  return {
    generated_at: new Date().toISOString(),
    mode: 'check',
    subject: {
      path: path.resolve(file),
      md5: probe.md5, // provenance only — never a determinism verdict
      size_bytes: probe.size_bytes,
      duration_seconds: probe.duration_seconds,
      container: probe.container,
      streams: probe.streams,
      avg_bitrate_kbps: avgKbps,
      loudness,
    },
    declared: {
      manifest: manifest.path,
      project_id: manifest.doc.project.id,
      output,
      duration_tolerance_s: durationTolerance,
      target_lufs: targetLufs,
      max_true_peak_dbtp: maxTruePeak,
    },
    checks,
    summary: summarise(checks),
  };
};

const cmdCheck = async (args) => {
  const file = args._[0] ?? fail('check needs a <render> path', 2);
  if (!existsSync(file)) fail(`no such file: ${file}`);
  const manifestPath = args.manifest ?? fail('check needs --manifest <manifest.yaml>', 2);
  const outputId = args['output-id'] ?? fail('check needs --output-id <id>', 2);
  let manifest;
  try {
    manifest = loadValidated('project-manifest.schema.json', manifestPath);
  } catch (err) {
    fail(err.message);
  }
  const output = manifest.outputs.find((o) => o.id === outputId);
  if (!output) fail(`--output-id "${outputId}" is not in the manifest (have: ${manifest.outputs.map((o) => o.id).join(', ')})`);

  let report;
  try {
    report = await qcCheck({
      file,
      manifest: { path: path.resolve(manifestPath), doc: manifest },
      output,
      durationTolerance: args['duration-tolerance'] !== undefined ? num(args['duration-tolerance'], '--duration-tolerance') : DURATION_TOLERANCE_DEFAULT,
      targetLufs: args['target-lufs'] !== undefined ? num(args['target-lufs'], '--target-lufs') : null,
      maxTruePeak: args['max-true-peak'] !== undefined ? num(args['max-true-peak'], '--max-true-peak') : null,
    });
  } catch (err) {
    fail(err.message);
  }
  writeReport(args, report, path.join(path.dirname(path.resolve(file)), 'qc-report.json'));
  printReport(args, report);
  process.exit(report.summary.verdict === 'PASS' ? 0 : 1);
};

// ---------------------------------------------------------- determinism ---
// ffmpeg's psnr/ssim filters write one line per frame to a stats file.
const parseStats = (statsPath, key) => {
  const values = [];
  for (const line of readFileSync(statsPath, 'utf8').split('\n')) {
    const m = line.match(new RegExp(`\\b${key}:\\s*(inf|-?[\\d.]+)`));
    if (m) values.push(m[1] === 'inf' ? Infinity : Number(m[1]));
  }
  return values;
};

export const qcDeterminism = async ({ a, b, psnrMin, ssimMin }) => {
  const [pa, pb] = await Promise.all([probeMedia(a), probeMedia(b)]);
  const checks = [];
  const work = mkdtempSync(path.join(tmpdir(), 'ppv-qc-'));

  // Renders are videos. An audio-only pair has nothing to be deterministic
  // about, and must never come back PASS.
  const va = pa.streams.find((s) => s.type === 'video');
  const vb = pb.streams.find((s) => s.type === 'video');
  checks.push(check('video_streams', va && vb ? 'pass' : 'fail',
    'a video stream in both files',
    `${va ? 'video' : 'NO video'} vs ${vb ? 'video' : 'NO video'}`,
    va && vb ? undefined : 'determinism judges renders; a file without a video stream is not a render'));
  const geomA = va ? `${va.width}x${va.height}@${va.nominal_fps}` : 'none';
  const geomB = vb ? `${vb.width}x${vb.height}@${vb.nominal_fps}` : 'none';
  checks.push(check('geometry', geomA === geomB ? 'pass' : 'fail', geomA, geomB,
    geomA === geomB ? undefined : 'different geometry — the two files are not renders of the same composition'));
  const durDelta = Math.abs((pa.duration_seconds ?? 0) - (pb.duration_seconds ?? 0));
  checks.push(check('duration', durDelta <= 0.05 ? 'pass' : 'fail',
    `${pa.duration_seconds} s ±0.05`, `${pb.duration_seconds} s (delta ${r3(durDelta)} s)`));

  // Decoded frame counts and the video streams' own durations, BEFORE any
  // per-frame comparison: ffmpeg's psnr/ssim run under framesync, which pads
  // the shorter input by repeating its last frame — a 60-frame render against
  // a 59-frame render measures "every frame identical". Count first.
  let frames = null;
  if (va && vb) {
    const [fa, fb] = await Promise.all([frameCount(a, va), frameCount(b, vb)]);
    frames = { a: fa, b: fb };
    checks.push(check('frame_count', fa !== null && fa === fb ? 'pass' : 'fail',
      'identical decoded frame counts', `${fa ?? 'uncountable'} vs ${fb ?? 'uncountable'}`,
      fa === fb ? undefined : 'frame counts differ (or could not be counted) — psnr/ssim framesync padding would hide this, which is why it is checked first'));
    const sda = va.stream_duration_seconds;
    const sdb = vb.stream_duration_seconds;
    if (sda !== null && sdb !== null) {
      const sdd = Math.abs(sda - sdb);
      checks.push(check('video_stream_duration', sdd <= 0.02 ? 'pass' : 'fail',
        `${sda} s ±0.02`, `${sdb} s (delta ${r3(sdd)} s)`));
    }
  }

  // Audio: byte identity is required and achievable (measured),
  // on EVERY audio stream — hashing only 0:a:0 would let an extra or missing
  // track ride through.
  const na = pa.streams.filter((s) => s.type === 'audio').length;
  const nb = pb.streams.filter((s) => s.type === 'audio').length;
  checks.push(check('audio_stream_count', na === nb ? 'pass' : 'fail',
    'same number of audio streams', `${na} vs ${nb}`));
  let audioHashes = null;
  let ma = null;
  let mb = null;
  if (na === 0 && nb === 0) {
    checks.push(check('audio_stream_hash', 'pass', 'identical audio stream bytes',
      'both files carry no audio stream — nothing to hash, and absent == absent'));
  } else if (na !== nb) {
    checks.push(check('audio_stream_hash', 'fail', 'identical audio stream bytes',
      `stream counts differ (${na} vs ${nb}) — not comparable`));
  } else {
    audioHashes = [];
    for (let i = 0; i < na; i += 1) {
      const [ha, hb] = await Promise.all([audioStreamMd5(a, i), audioStreamMd5(b, i)]);
      audioHashes.push({ stream: i, a: ha, b: hb, identical: ha !== null && ha === hb });
    }
    [ma, mb] = [audioHashes[0].a, audioHashes[0].b];
    const bad = audioHashes.filter((h) => !h.identical);
    checks.push(check('audio_stream_hash', bad.length === 0 ? 'pass' : 'fail',
      `identical bytes on all ${na} audio stream(s)`,
      bad.length === 0 ? `${na} stream(s), all identical` : bad.map((h) => `stream ${h.stream}: ${h.a ?? 'none'} vs ${h.b ?? 'none'}`).join('; ')));
  }

  // Video: per-frame perceptual thresholds, never a whole-file hash.
  let video = null;
  if (geomA === geomB && va) {
    const psnrStats = path.join(work, 'psnr.log');
    const ssimStats = path.join(work, 'ssim.log');
    const psnrText = await ffmpegText(['-i', a, '-i', b, '-lavfi', `psnr=stats_file=${psnrStats}`, '-f', 'null', '-']);
    const ssimText = await ffmpegText(['-i', a, '-i', b, '-lavfi', `ssim=stats_file=${ssimStats}`, '-f', 'null', '-']);
    const psnrFrames = parseStats(psnrStats, 'psnr_avg');
    const ssimFrames = parseStats(ssimStats, 'All');
    const meanPsnr = Number(psnrText.match(/PSNR[^\n]*average:\s*([\d.inf]+)/)?.[1] ?? NaN);
    const meanSsim = Number(ssimText.match(/SSIM[^\n]*All:\s*([\d.]+)/)?.[1] ?? NaN);
    const finite = psnrFrames.filter((v) => Number.isFinite(v));
    const identical = psnrFrames.length - finite.length;
    const minPsnr = finite.length ? Math.min(...finite) : Infinity;
    const minSsim = ssimFrames.length ? Math.min(...ssimFrames) : 1;
    video = {
      frames: psnrFrames.length,
      identical_frames: identical,
      identical_fraction: psnrFrames.length ? r3(identical / psnrFrames.length) : null,
      min_psnr_db: Number.isFinite(minPsnr) ? r3(minPsnr) : 'inf',
      mean_psnr_db: Number.isFinite(meanPsnr) ? meanPsnr : 'inf',
      min_ssim: r3(minSsim),
      mean_ssim: meanSsim,
      differing_frame_indices: psnrFrames.flatMap((v, i) => (Number.isFinite(v) ? [i] : [])).slice(0, 20),
    };
    checks.push(check('video_min_psnr', minPsnr >= psnrMin ? 'pass' : 'fail',
      `>= ${psnrMin} dB on every frame`,
      Number.isFinite(minPsnr) ? `${r3(minPsnr)} dB worst frame (${identical}/${psnrFrames.length} frames byte-identical)` : 'every frame identical'));
    checks.push(check('video_min_ssim', minSsim >= ssimMin ? 'pass' : 'fail',
      `>= ${ssimMin} on every frame`, `${r3(minSsim)} worst frame, ${meanSsim} mean`));
  } else {
    checks.push(check('video_perceptual', 'skipped', 'per-frame PSNR/SSIM', 'not comparable — see geometry'));
  }

  return {
    generated_at: new Date().toISOString(),
    mode: 'determinism',
    method: 'video required in both + decoded frame counts + audio stream hashes (every stream) + per-frame PSNR/SSIM. Whole-file MD5 is recorded as provenance only — video streams are not byte-stable (measured).',
    subjects: [
      { path: path.resolve(a), md5: pa.md5, size_bytes: pa.size_bytes, audio_streams: na, frame_count: frames?.a ?? null, audio_stream_md5: ma },
      { path: path.resolve(b), md5: pb.md5, size_bytes: pb.size_bytes, audio_streams: nb, frame_count: frames?.b ?? null, audio_stream_md5: mb },
    ],
    audio_stream_hashes: audioHashes,
    thresholds: { psnr_min_db: psnrMin, ssim_min: ssimMin },
    video,
    checks,
    summary: summarise(checks),
  };
};

const cmdDeterminism = async (args) => {
  const [a, b] = args._;
  if (!a || !b) fail('determinism needs two file paths', 2);
  for (const f of [a, b]) if (!existsSync(f)) fail(`no such file: ${f}`);
  let report;
  try {
    report = await qcDeterminism({
      a, b,
      psnrMin: args['psnr-min'] !== undefined ? num(args['psnr-min'], '--psnr-min') : PSNR_MIN_DEFAULT,
      ssimMin: args['ssim-min'] !== undefined ? num(args['ssim-min'], '--ssim-min') : SSIM_MIN_DEFAULT,
    });
  } catch (err) {
    fail(err.message);
  }
  writeReport(args, report, path.join(path.dirname(path.resolve(a)), 'qc-report.json'));
  printReport(args, report);
  process.exit(report.summary.verdict === 'PASS' ? 0 : 1);
};

// ---------------------------------------------------------------- output --
const writeReport = (args, report, defaultPath) => {
  const dest = args.report ? path.resolve(args.report) : defaultPath;
  mkdirSync(path.dirname(dest), { recursive: true });
  writeFileSync(dest, `${JSON.stringify(report, null, 2)}\n`);
  report.report_path = dest;
};

const printReport = (args, report) => {
  if (args.json) { console.log(JSON.stringify(report, null, 2)); return; }
  const subject = report.mode === 'check'
    ? report.subject.path
    : report.subjects.map((s) => path.basename(s.path)).join(' vs ');
  console.log(`qc ${report.mode}: ${subject}`);
  for (const c of report.checks) {
    const tag = { pass: 'ok   ', fail: 'FAIL ', warn: 'warn ', skipped: 'skip ' }[c.status];
    console.log(`  ${tag} ${c.id.padEnd(18)} expected ${c.expected} | actual ${c.actual}`);
    if (c.note) console.log(`        ${c.note}`);
  }
  console.log(`verdict: ${report.summary.verdict} (${report.summary.pass} pass, ${report.summary.fail} fail, ${report.summary.warn} warn, ${report.summary.skipped} skipped)`);
  console.log(`report: ${report.report_path}  <- the evidence; the exit code is only a convenience`);
};

// ----------------------------------------------------------------- main ---
const main = async () => {
  const argv = process.argv.slice(2);
  if (argv.length === 0 || argv[0] === '--help' || argv[0] === '-h') {
    console.log(HELP);
    process.exit(argv.length === 0 ? 2 : 0);
  }
  const [sub, ...rest] = argv;
  const args = parseArgs(rest);
  if (args.help) { console.log(HELP); process.exit(0); }
  const commands = { check: cmdCheck, determinism: cmdDeterminism };
  const cmd = commands[sub] ?? fail(`unknown subcommand "${sub}" — one of: ${Object.keys(commands).join(', ')}`, 2);
  await cmd(args);
};

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await main();
}
