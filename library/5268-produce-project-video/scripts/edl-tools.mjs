// M1 stage B — the deterministic halves of the selection loop, exactly as
// they were first run by hand during validation: proxy build, contact-sheet passes, single
// timestamped frames, and EDL subclip extraction. Selection judgment,
// verification judgment, and privacy judgment stay agent work per SKILL.md;
// nothing here decides what a clip means.
//
// Usage:  node scripts/edl-tools.mjs <subcommand> ... (see --help)
// Exit:   0 = done, 1 = failure, 2 = usage.
import { mkdirSync, readdirSync, renameSync, existsSync, writeFileSync } from 'node:fs';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { pathToFileURL } from 'node:url';
import path from 'node:path';
import { loadYaml, schemaProblems, edlSemanticProblems } from './contracts.mjs';
import { md5OfFile, probeMedia } from './probe-media.mjs';

const execFileP = promisify(execFile);

const HELP = `edl-tools — deterministic pieces of the select->verify->extract loop

Usage:
  node scripts/edl-tools.mjs proxy   <src> --out <dir>
  node scripts/edl-tools.mjs sheets  <src> --out <dir> (--interval <s> | --fps <n>) [--from <s>] [--to <s>]
  node scripts/edl-tools.mjs frame   <src> --at <s> --out <dir>
  node scripts/edl-tools.mjs extract <src> --edl <edl.yaml> --out <dir> [--scale 1920:1080] [--fps 30] [--clips id,id,...]

Subcommands (all accept --json for a machine-readable summary):
  proxy    1280w / 30 fps / crf 28 / no-audio working proxy (the validated
           contact-sheet substrate) -> <dir>/proxy.mp4
  sheets   one selection pass: frames with the SOURCE timestamp in every
           filename (t0012.50s.png), tiled into 5x6 contact sheets, plus
           index.json mapping every tile -> timestamp. Use --interval for
           pass 1 (survey), --fps 1|2|4 for passes 2-3 over --from/--to
           windows. Timestamps live in filenames and index.json only —
           nothing is drawn onto frames.
  frame    one full-resolution frame at --at seconds -> <dir>/t<at>s.png
  extract  validate the EDL against schema/edl.schema.json, require the
           source file's MD5 to equal the EDL's binding hash, then cut one
           subclip per clip (c01..cNN in story order; crf 18, no audio,
           default 1920:1080 @ 30). freeze_extension_s becomes a physical
           held-last-frame tail (tpad clone), so downstream compositions
           can play each file at face duration. --clips extracts a subset
           by id. <src> is passed on the command line precisely so
           sanitized example paths never need editing; --source <path> is
           accepted as an equivalent spelling.

Exit codes: 0 done, 1 failure, 2 usage error.`;

const fail = (msg, code = 1) => { console.error(`edl-tools: ${msg}`); process.exit(code); };

const parseArgs = (argv) => {
  const args = { _: [] };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (!a.startsWith('--')) { args._.push(a); continue; }
    const key = a.slice(2);
    if (key === 'json' || key === 'help') { args[key] = true; continue; }
    const val = argv[i + 1];
    if (val === undefined || val.startsWith('--')) fail(`--${key} needs a value`, 2);
    args[key] = val;
    i += 1;
  }
  return args;
};

const num = (v, name) => {
  const n = Number(v);
  if (!Number.isFinite(n) || n < 0) fail(`${name} must be a non-negative number, got "${v}"`, 2);
  return n;
};

const ffmpeg = async (fargs) => {
  try {
    await execFileP('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...fargs], { maxBuffer: 16 * 1024 * 1024 });
  } catch (err) {
    fail(`ffmpeg failed: ${err.stderr || err.message}`);
  }
};

// Frame filenames carry the source timestamp — the convention validation
// settled on so that a tile is traceable to a second without burned-in text.
const tName = (t) => `t${t.toFixed(2).padStart(7, '0')}s.png`;

const SHEET_COLS = 5;
const SHEET_ROWS = 6;
const TILE_WIDTH = 426; // validated tile size from the selection trials

// ---------------------------------------------------------------- proxy --
const cmdProxy = async (args) => {
  const src = args._[0] ?? fail('proxy needs a <src>', 2);
  const out = args.out ?? fail('proxy needs --out <dir>', 2);
  mkdirSync(out, { recursive: true });
  const dest = path.join(out, 'proxy.mp4');
  await ffmpeg(['-i', src, '-vf', 'fps=30,scale=1280:-2:flags=lanczos',
    '-c:v', 'libx264', '-crf', '28', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-an', dest]);
  const probe = await probeMedia(dest);
  const result = { proxy: dest, duration_seconds: probe.duration_seconds, size_bytes: probe.size_bytes };
  if (args.json) console.log(JSON.stringify(result, null, 2));
  else console.log(`proxy: ${dest} (${probe.duration_seconds}s, ${(probe.size_bytes / 1e6).toFixed(1)} MB)`);
};

// --------------------------------------------------------------- sheets --
const cmdSheets = async (args) => {
  const src = args._[0] ?? fail('sheets needs a <src>', 2);
  const out = args.out ?? fail('sheets needs --out <dir>', 2);
  if ((args.interval === undefined) === (args.fps === undefined)) {
    fail('sheets needs exactly one of --interval <s> or --fps <n>', 2);
  }
  const step = args.interval !== undefined ? num(args.interval, '--interval') : 1 / num(args.fps, '--fps');
  if (step <= 0) fail('frame step must be positive', 2);
  const from = args.from !== undefined ? num(args.from, '--from') : 0;
  const to = args.to !== undefined ? num(args.to, '--to') : null;
  if (to !== null && to <= from) fail('--to must be greater than --from', 2);

  const framesDir = path.join(out, 'frames');
  const sheetsDir = path.join(out, 'sheets');
  mkdirSync(framesDir, { recursive: true });
  mkdirSync(sheetsDir, { recursive: true });
  if (readdirSync(framesDir).some((f) => f.startsWith('t'))) {
    fail(`${framesDir} already holds a pass — sheets tiles every frame in the dir, so use a fresh --out per pass`);
  }

  // One decode pass; frame k lands at from + k*step in source time.
  const seek = from > 0 ? ['-ss', String(from)] : [];
  const window = to !== null ? ['-t', String(to - from)] : [];
  const tmpPattern = path.join(framesDir, 'seq%06d.png');
  await ffmpeg([...seek, '-i', src, ...window,
    '-vf', `fps=1/${step},scale=${TILE_WIDTH}:-2:flags=lanczos`, tmpPattern]);

  const seq = readdirSync(framesDir).filter((f) => f.startsWith('seq')).sort();
  if (seq.length === 0) fail('no frames produced — check --from/--to against the source duration');
  const frames = seq.map((f, k) => {
    const t_s = Math.round((from + k * step) * 100) / 100;
    const file = tName(t_s);
    renameSync(path.join(framesDir, f), path.join(framesDir, file));
    return { file: path.join('frames', file), t_s };
  });

  // Tile the renamed frames into contact sheets (glob order == time order
  // because the names are fixed-width). Incomplete sheets pad with black.
  await ffmpeg(['-framerate', '1', '-pattern_type', 'glob', '-i', path.join(framesDir, 't*.png'),
    '-vf', `tile=${SHEET_COLS}x${SHEET_ROWS}`, path.join(sheetsDir, 'sheet_%02d.png')]);

  const perSheet = SHEET_COLS * SHEET_ROWS;
  for (const [k, fr] of frames.entries()) {
    fr.sheet = path.join('sheets', `sheet_${String(Math.floor(k / perSheet) + 1).padStart(2, '0')}.png`);
    fr.row = Math.floor((k % perSheet) / SHEET_COLS);
    fr.col = k % SHEET_COLS;
  }
  const index = {
    source: path.resolve(src),
    from_s: from,
    to_s: to,
    step_s: Math.round(step * 1000) / 1000,
    tile_grid: `${SHEET_COLS}x${SHEET_ROWS}`,
    sheets: readdirSync(sheetsDir).sort().map((f) => path.join('sheets', f)),
    frames,
  };
  writeFileSync(path.join(out, 'index.json'), `${JSON.stringify(index, null, 2)}\n`);

  if (args.json) console.log(JSON.stringify({ out: path.resolve(out), frame_count: frames.length, sheet_count: index.sheets.length, index: path.join(out, 'index.json') }, null, 2));
  else console.log(`sheets: ${frames.length} frames (${tName(frames[0].t_s)} .. ${tName(frames.at(-1).t_s)}), ${index.sheets.length} sheet(s), index.json written to ${out}`);
};

// ---------------------------------------------------------------- frame --
const cmdFrame = async (args) => {
  const src = args._[0] ?? fail('frame needs a <src>', 2);
  const out = args.out ?? fail('frame needs --out <dir>', 2);
  const at = num(args.at ?? fail('frame needs --at <seconds>', 2), '--at');
  mkdirSync(out, { recursive: true });
  const dest = path.join(out, tName(at));
  await ffmpeg(['-ss', String(at), '-i', src, '-frames:v', '1', dest]);
  if (!existsSync(dest)) fail(`no frame at ${at}s — beyond the end of the source?`);
  if (args.json) console.log(JSON.stringify({ frame: dest, t_s: at }, null, 2));
  else console.log(`frame: ${dest}`);
};

// -------------------------------------------------------------- extract --
export const loadAndValidateEdl = (edlPath) => {
  const edl = loadYaml(edlPath);
  const problems = schemaProblems('edl.schema.json', edl);
  // Semantics come from the ONE shared implementation (contracts.mjs) — the
  // renderers run the same function, so no entry point can accept a plan
  // another entry point would refuse.
  if (problems.length === 0) problems.push(...edlSemanticProblems(edl));
  return { edl, problems };
};

export const extractClips = async ({ src, edl, outDir, scale = '1920:1080', fps = 30, clipIds = null }) => {
  const actualMd5 = await md5OfFile(src);
  if (actualMd5 !== edl.source.content_md5) {
    throw new Error(`source hash mismatch: ${src} is ${actualMd5}, but the EDL is bound to ${edl.source.content_md5} — wrong file, or the recording changed and every approval on this EDL is stale`);
  }
  mkdirSync(outDir, { recursive: true });
  const ordered = [...edl.clips].sort((a, b) => a.order - b.order);
  const wanted = clipIds ? ordered.filter((c) => clipIds.includes(c.id)) : ordered;
  if (clipIds) {
    const missing = clipIds.filter((id) => !edl.clips.some((c) => c.id === id));
    if (missing.length) throw new Error(`--clips ids not in the EDL: ${missing.join(', ')}`);
  }
  const results = [];
  for (const clip of wanted) {
    const name = `c${String(ordered.indexOf(clip) + 1).padStart(2, '0')}.mp4`;
    const dest = path.join(outDir, name);
    const dur = Math.round((clip.end_s - clip.start_s) * 1000) / 1000;
    const freeze = clip.freeze_extension_s ?? 0;
    // Preserve aspect: fit inside the target box and pad to it, so a
    // non-16:9 source letterboxes instead of stretching. When the scale
    // spec is not a fixed WxH box (e.g. "1280:-2"), plain scale applies.
    const [sw, sh] = String(scale).split(':').map(Number);
    const boxed = Number.isFinite(sw) && sw > 0 && Number.isFinite(sh) && sh > 0;
    const filters = [`fps=${fps}`];
    if (boxed) {
      filters.push(`scale=${sw}:${sh}:force_original_aspect_ratio=decrease:flags=lanczos`,
        `pad=${sw}:${sh}:(ow-iw)/2:(oh-ih)/2:color=black`);
    } else {
      filters.push(`scale=${scale}:flags=lanczos`);
    }
    // The freeze tail is physical (tpad clone) and the output is locked to
    // the exact frame count: fps resampling can deliver 89 frames for a
    // 3.00 s @ 30 fps window depending on source timestamps, and a
    // one-frame-short subclip shifts every downstream scene boundary. tpad
    // clones the held last frame PAST the target (freeze + 1 s of slack) and
    // -frames:v drops everything beyond frame N, so every subclip lands at
    // exactly round((cut + freeze) * fps) frames.
    const frames = Math.round((dur + freeze) * fps);
    filters.push(`tpad=stop_mode=clone:stop_duration=${freeze + 1}`);
    // -ss/-t are input options: read exactly [start_s, end_s), then let the
    // filter graph (fps, scale, tpad freeze tail) own the output duration.
    await ffmpeg(['-ss', String(clip.start_s), '-t', String(dur), '-i', src,
      '-vf', filters.join(','), '-frames:v', String(frames),
      '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-an', dest]);
    const probe = await probeMedia(dest);
    results.push({
      file: dest,
      clip_id: clip.id,
      order: clip.order,
      source_in_s: clip.start_s,
      source_out_s: clip.end_s,
      freeze_extension_s: freeze,
      expected_duration_s: Math.round((dur + freeze) * 1000) / 1000,
      actual_duration_s: probe.duration_seconds,
    });
  }
  return results;
};

const cmdExtract = async (args) => {
  const src = args.source ?? args._[0] ?? fail('extract needs a <src> (or --source <path>)', 2);
  const out = args.out ?? fail('extract needs --out <dir>', 2);
  const edlPath = args.edl ?? fail('extract needs --edl <edl.yaml>', 2);
  const { edl, problems } = loadAndValidateEdl(edlPath);
  if (problems.length) {
    for (const p of problems) console.error(`  FAIL  ${p}`);
    fail(`${edlPath} does not satisfy schema/edl.schema.json — refusing to cut from an invalid plan`);
  }
  const clipIds = args.clips ? args.clips.split(',').map((s) => s.trim()).filter(Boolean) : null;
  let results;
  try {
    results = await extractClips({
      src, edl, outDir: out,
      scale: args.scale ?? '1920:1080',
      fps: args.fps ? num(args.fps, '--fps') : 30,
      clipIds,
    });
  } catch (err) {
    fail(err.message);
  }
  if (args.json) console.log(JSON.stringify({ out: path.resolve(out), clips: results }, null, 2));
  else {
    for (const r of results) {
      const drift = Math.abs(r.actual_duration_s - r.expected_duration_s);
      console.log(`  ${path.basename(r.file)}  ${r.clip_id}  ${r.source_in_s}-${r.source_out_s}s` +
        (r.freeze_extension_s ? ` +${r.freeze_extension_s}s freeze` : '') +
        `  -> ${r.actual_duration_s}s (expected ${r.expected_duration_s}s${drift > 0.11 ? ' — DRIFT' : ''})`);
    }
    console.log(`extract: ${results.length} subclip(s) in ${out}`);
  }
};

// ----------------------------------------------------------------- main --
const main = async () => {
  const argv = process.argv.slice(2);
  if (argv.length === 0 || argv[0] === '--help' || argv[0] === '-h') {
    console.log(HELP);
    process.exit(argv.length === 0 ? 2 : 0);
  }
  const [sub, ...rest] = argv;
  const args = parseArgs(rest);
  if (args.help) { console.log(HELP); process.exit(0); }
  const commands = { proxy: cmdProxy, sheets: cmdSheets, frame: cmdFrame, extract: cmdExtract };
  const cmd = commands[sub] ?? fail(`unknown subcommand "${sub}" — one of: ${Object.keys(commands).join(', ')}`, 2);
  await cmd(args);
};

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  await main();
}
