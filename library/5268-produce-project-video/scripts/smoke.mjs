// Smoke — the cheap end-to-end confidence pass: schemas + examples still
// validate, the reference recordings (when present) probe to their recorded
// binding facts, a contact-sheet pass runs on a 30s window, and QC accepts a
// conforming render while refusing a violating one. Renders are NOT
// exercised here (they cost minutes); use render-draft / render-final
// directly for that.
//
// The reference media are NOT distributed with this repository: point
// ROUTE_SRC / RAW_SRC / ROUTE_ASSETS at local copies to run the media-bound
// checks; without them those checks are skipped with a note (the synthetic
// fixtures and guardrail negatives still run and still gate). Outputs go to
// a temp dir (override with SMOKE_OUT). Exit 0 = every executed check holds.
import { existsSync, readFileSync, writeFileSync, copyFileSync, mkdirSync, mkdtempSync } from 'node:fs';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import path from 'node:path';
import YAML from 'yaml';

const execFileP = promisify(execFile);
const root = path.dirname(path.dirname(fileURLToPath(import.meta.url)));

// Optional reference media (not distributed): the shipped Route promo's
// source recording, and the raw unchaptered production walkthrough the
// hard-mode gate test used. Unset means the checks bound to them skip.
const ROUTE_SRC = process.env.ROUTE_SRC ?? '';
const RAW_SRC = process.env.RAW_SRC ?? '';

let failures = 0;
let skips = 0;
const fail = (msg) => { failures += 1; console.error(`  FAIL  ${msg}`); };
const ok = (msg) => console.log(`  ok    ${msg}`);
const skip = (msg) => { skips += 1; console.log(`  skip  ${msg}`); };
const near = (a, b, tol) => Math.abs(a - b) <= tol;

const out = process.env.SMOKE_OUT ?? mkdtempSync(path.join(tmpdir(), 'ppv-smoke-'));

const runJson = async (script, args) => {
  const { stdout } = await execFileP('node', [path.join(root, 'scripts', script), ...args], { maxBuffer: 16 * 1024 * 1024 });
  return JSON.parse(stdout);
};

// qc-video exits 1 when a check fails — that is a result, not a tool error.
// The exit code travels WITH the report (exit_code) and every assertion
// checks BOTH: the second review mutated qc-video to always exit 0 and all
// 29 smoke checks stayed green, which proved this helper was discarding the
// exit code and nothing downstream ever read it. A verdict and its exit
// code disagreeing is exactly the regression these checks exist to catch.
const runQc = async (args) => {
  try {
    const { stdout } = await execFileP('node', [path.join(root, 'scripts', 'qc-video.mjs'), ...args, '--json'], { maxBuffer: 16 * 1024 * 1024 });
    return { ...JSON.parse(stdout), exit_code: 0 };
  } catch (err) {
    if (err.stdout) return { ...JSON.parse(err.stdout), exit_code: err.code ?? 1 };
    throw err;
  }
};

const ffmpeg = (fargs) => execFileP('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...fargs], { maxBuffer: 16 * 1024 * 1024 });

// 1. Contracts and examples still hold.
try {
  await execFileP('node', [path.join(root, 'scripts', 'validate-schemas.mjs')]);
  ok('validate-schemas: schemas compile, examples valid');
} catch {
  fail('validate-schemas failed — run npm run validate for details');
}

// 2. Reference recordings (when present) probe to their recorded binding
//    facts. These recordings are not distributed; the checks skip without
//    them rather than failing a machine that simply lacks the media.
const expectProbe = async (label, src, envName, checks) => {
  if (!src || !existsSync(src)) return skip(`${label}: reference recording not present (set ${envName} to run its binding checks)`);
  const p = await runJson('probe-media.mjs', [src, '--json']);
  for (const [desc, holds] of checks(p)) (holds ? ok : fail)(`${label}: ${desc}`);
};
await expectProbe('route', ROUTE_SRC, 'ROUTE_SRC', (p) => [
  [`duration ${p.duration_seconds}s ~= 777.4s`, near(p.duration_seconds, 777.4, 0.5)],
  ['no audio stream', p.streams.every((s) => s.type !== 'audio')],
  [`md5 ${p.md5} matches the manifest binding hash`, p.md5 === '68a2e126bdc973fbf90cad61117d3294'],
]);
await expectProbe('raw-walkthrough', RAW_SRC, 'RAW_SRC', (p) => {
  const v = p.streams.find((s) => s.type === 'video');
  return [
    [`duration ${p.duration_seconds}s ~= 420.2s`, near(p.duration_seconds, 420.2, 0.5)],
    [`video ${v?.width}x${v?.height} @ ${v?.nominal_fps} nominal`, v?.width === 4096 && v?.height === 2304 && v?.nominal_fps === 60],
    [`md5 ${p.md5} matches the gate-test binding hash`, p.md5 === 'ab85b4593e4124a739b44233e436b599'],
  ];
});

// 3. One contact-sheet pass over a 30s window.
if (!ROUTE_SRC || !existsSync(ROUTE_SRC)) {
  skip('sheets: contact-sheet pass needs the Route reference recording (set ROUTE_SRC)');
} else {
  const sheetDir = path.join(out, 'sheets-30s');
  try {
    const r = await runJson('edl-tools.mjs', ['sheets', ROUTE_SRC, '--out', sheetDir, '--interval', '3.5', '--from', '20', '--to', '50', '--json']);
    (r.frame_count === 9 ? ok : fail)(`sheets: ${r.frame_count} frames from the 20-50s window (expected 9)`);
    const index = JSON.parse(readFileSync(path.join(sheetDir, 'index.json'), 'utf8'));
    const allThere = index.frames.every((f) => existsSync(path.join(sheetDir, f.file)));
    (allThere && index.frames[0]?.t_s === 20 ? ok : fail)('sheets: index.json maps tiles to timestamps and every frame file exists');
  } catch (err) {
    fail(`sheets pass failed: ${err.message}`);
  }
}

// 4. QC on a synthetic 1s fixture: it accepts a conforming file, refuses a
//    violating one, and calls two identical files deterministic. No render
//    involved, so this stays in the cheap tier.
const qcDir = path.join(out, 'qc');
mkdirSync(qcDir, { recursive: true });
const fixture = (name, extra) => {
  const dest = path.join(qcDir, name);
  return ffmpeg(['-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=30:duration=1', ...extra,
    '-c:v', 'libx264', '-crf', '30', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', dest]).then(() => dest);
};
try {
  const silent = await fixture('silent.mp4', ['-an']);
  const noisy = await fixture('noisy.mp4', ['-f', 'lavfi', '-i', 'sine=frequency=440:duration=1', '-c:a', 'aac', '-shortest']);
  const manifestPath = path.join(qcDir, 'fixture.manifest.yaml');
  writeFileSync(manifestPath, `schema_version: "0.1"
project: { id: qc-fixture, product_name: QC Fixture, value_proposition: Synthetic clip that exists only to exercise qc-video. }
sources: { recordings: [ { id: primary, path: /dev/null, rights: synthetic-test-pattern, content_md5: "d41d8cd98f00b204e9800998ecf8427e" } ] }
story: { kind: promo, style: recording-cut, target_duration_seconds: 1, audience: the QC script itself }
privacy: { forbidden_content: [], masks: [] }
outputs:
  - { id: silent-clip, kind: web-hero-loop, type: video, format: h264-mp4, width: 320, height: 180, fps: 30, duration_seconds: 1, audio: silent, subtitles: none }
  - { id: noisy-clip, kind: social-promo, type: video, format: h264-mp4, width: 320, height: 180, fps: 30, duration_seconds: 1, audio: narration-and-music, subtitles: none }
  - { id: mystery-clip, kind: web-hero-loop, type: video, format: mystery-container, width: 320, height: 180, fps: 30, duration_seconds: 1, audio: silent, subtitles: none }
  - { id: tiny-budget, kind: web-hero-loop, type: video, format: h264-mp4, width: 320, height: 180, fps: 30, duration_seconds: 1, audio: silent, subtitles: none, budgets: { max_file_size_bytes: 1000 } }
`);
  const good = await runQc(['check', silent, '--manifest', manifestPath, '--output-id', 'silent-clip', '--report', path.join(qcDir, 'good.qc-report.json')]);
  (good.summary.verdict === 'PASS' && good.exit_code === 0 ? ok : fail)(`qc check: conforming render verdict ${good.summary.verdict}, exit ${good.exit_code} (${good.summary.pass} checks passed)`);

  const bad = await runQc(['check', noisy, '--manifest', manifestPath, '--output-id', 'silent-clip', '--report', path.join(qcDir, 'bad.qc-report.json')]);
  const audioCheck = bad.checks.find((c) => c.id === 'audio_policy');
  (bad.summary.verdict === 'FAIL' && bad.exit_code !== 0 && audioCheck?.status === 'fail' ? ok : fail)(
    `qc check: a silent output carrying an audio stream is refused, exit ${bad.exit_code} (${audioCheck?.actual})`);

  // A file WITH audio and no declared loudness target is unverified, not
  // passed: verdict INCOMPLETE.
  const inc = await runQc(['check', noisy, '--manifest', manifestPath, '--output-id', 'noisy-clip', '--report', path.join(qcDir, 'incomplete.qc-report.json')]);
  const loud = inc.checks.find((c) => c.id === 'loudness');
  (inc.summary.verdict === 'INCOMPLETE' && inc.exit_code !== 0 && loud?.status === 'skipped' ? ok : fail)(
    `qc check: audio with no loudness target -> ${inc.summary.verdict}, exit ${inc.exit_code} (expected INCOMPLETE, non-zero)`);

  // A declared format qc-video cannot verify must FAIL, never pass by default.
  const myst = await runQc(['check', silent, '--manifest', manifestPath, '--output-id', 'mystery-clip', '--report', path.join(qcDir, 'mystery.qc-report.json')]);
  const fmt = myst.checks.find((c) => c.id === 'format');
  (myst.summary.verdict === 'FAIL' && myst.exit_code !== 0 && fmt?.status === 'fail' ? ok : fail)(
    `qc check: unknown declared format "mystery-container" -> ${myst.summary.verdict}, exit ${myst.exit_code} (format ${fmt?.status})`);

  // Declared budgets are enforced.
  const bud = await runQc(['check', silent, '--manifest', manifestPath, '--output-id', 'tiny-budget', '--report', path.join(qcDir, 'budget.qc-report.json')]);
  const budCheck = bud.checks.find((c) => c.id === 'budget_file_size');
  (bud.summary.verdict === 'FAIL' && bud.exit_code !== 0 && budCheck?.status === 'fail' ? ok : fail)(
    `qc check: 1 kB file-size budget refused, exit ${bud.exit_code} (${budCheck?.actual})`);

  const copy = path.join(qcDir, 'silent-copy.mp4');
  copyFileSync(silent, copy);
  const det = await runQc(['determinism', silent, copy, '--report', path.join(qcDir, 'det.qc-report.json')]);
  const bothAbsent = det.checks.find((c) => c.id === 'audio_stream_hash');
  (det.summary.verdict === 'PASS' && det.exit_code === 0 && det.video?.identical_fraction === 1 && bothAbsent?.status === 'pass' ? ok : fail)(
    `qc determinism: identical files, ${det.video?.identical_frames}/${det.video?.frames} frames identical, audio absent==absent is a pass, exit 0`);

  // Frame-count divergence: ffmpeg's psnr/ssim framesync pads the shorter
  // input, so per-frame stats alone call a 60-vs-59-frame pair identical.
  // The decoded frame-count check must catch it.
  const f60 = path.join(qcDir, 'f60.mp4');
  const f59 = path.join(qcDir, 'f59.mp4');
  await ffmpeg(['-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=30:duration=2', '-frames:v', '60',
    '-c:v', 'libx264', '-crf', '30', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', f60]);
  await ffmpeg(['-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=30:duration=2', '-frames:v', '59',
    '-c:v', 'libx264', '-crf', '30', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', f59]);
  const detFrames = await runQc(['determinism', f60, f59, '--report', path.join(qcDir, 'det-frames.qc-report.json')]);
  const fc = detFrames.checks.find((c) => c.id === 'frame_count');
  (detFrames.summary.verdict === 'FAIL' && detFrames.exit_code !== 0 && fc?.status === 'fail' ? ok : fail)(
    `qc determinism: 60-frame vs 59-frame pair refused, exit ${detFrames.exit_code} (frame_count ${fc?.actual})`);

  // An audio-only pair is not a render pair and must never PASS.
  const wav = path.join(qcDir, 'tone.m4a');
  await ffmpeg(['-f', 'lavfi', '-i', 'sine=frequency=440:duration=1', '-c:a', 'aac', wav]);
  const wavCopy = path.join(qcDir, 'tone-copy.m4a');
  copyFileSync(wav, wavCopy);
  const detAudio = await runQc(['determinism', wav, wavCopy, '--report', path.join(qcDir, 'det-audio.qc-report.json')]);
  const vs = detAudio.checks.find((c) => c.id === 'video_streams');
  (detAudio.summary.verdict === 'FAIL' && detAudio.exit_code !== 0 && vs?.status === 'fail' ? ok : fail)(
    `qc determinism: audio-only pair refused, exit ${detAudio.exit_code} (${vs?.actual})`);

  // Two files whose FIRST audio track is byte-identical while the SECOND
  // differs: determinism must FAIL. Hashing only 0:a:0 would wave an extra
  // or divergent track straight through — every stream is hashed. Built
  // with -c copy muxing so track 0's bytes are identical by construction.
  const mtBase = path.join(qcDir, 'mt-base.mp4');
  await ffmpeg(['-f', 'lavfi', '-i', 'testsrc2=size=320x180:rate=30:duration=1',
    '-c:v', 'libx264', '-crf', '30', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', '-an', mtBase]);
  const mtShared = path.join(qcDir, 'mt-shared.m4a');
  const mtSecondA = path.join(qcDir, 'mt-second-a.m4a');
  const mtSecondB = path.join(qcDir, 'mt-second-b.m4a');
  await ffmpeg(['-f', 'lavfi', '-i', 'sine=frequency=440:duration=1', '-c:a', 'aac', mtShared]);
  await ffmpeg(['-f', 'lavfi', '-i', 'sine=frequency=880:duration=1', '-c:a', 'aac', mtSecondA]);
  await ffmpeg(['-f', 'lavfi', '-i', 'sine=frequency=1000:duration=1', '-c:a', 'aac', mtSecondB]);
  const multiA = path.join(qcDir, 'multi-a.mp4');
  const multiB = path.join(qcDir, 'multi-b.mp4');
  await ffmpeg(['-i', mtBase, '-i', mtShared, '-i', mtSecondA, '-map', '0:v', '-map', '1:a', '-map', '2:a', '-c', 'copy', multiA]);
  await ffmpeg(['-i', mtBase, '-i', mtShared, '-i', mtSecondB, '-map', '0:v', '-map', '1:a', '-map', '2:a', '-c', 'copy', multiB]);
  const detMulti = await runQc(['determinism', multiA, multiB, '--report', path.join(qcDir, 'det-multi.qc-report.json')]);
  const mh = detMulti.checks.find((c) => c.id === 'audio_stream_hash');
  const mhStreams = detMulti.audio_stream_hashes ?? [];
  (detMulti.summary.verdict === 'FAIL' && detMulti.exit_code !== 0 && mh?.status === 'fail'
    && mhStreams[0]?.identical === true && mhStreams[1]?.identical === false ? ok : fail)(
    `qc determinism: identical first track, differing second track refused, exit ${detMulti.exit_code} (${mh?.actual})`);
} catch (err) {
  fail(`qc fixture pass failed: ${err.message}`);
}

// 5. Guardrail negatives: every one of these must be REFUSED (non-zero exit,
//    named reason). Cheap on purpose — no engine render is involved, so a
//    regression that re-opens one of these holes fails in seconds.
const negDir = path.join(out, 'neg');
mkdirSync(negDir, { recursive: true });
const examplesDir = path.join(root, 'schema', 'examples');
const loadExample = (name) => YAML.parse(readFileSync(path.join(examplesDir, name), 'utf8'));
const writeDoc = (name, doc) => {
  const p = path.join(negDir, name);
  writeFileSync(p, YAML.stringify(doc));
  return p;
};
const run = async (script, args) => {
  try {
    const r = await execFileP('node', [path.join(root, 'scripts', script), ...args], { maxBuffer: 16 * 1024 * 1024 });
    return { code: 0, text: `${r.stdout}\n${r.stderr}` };
  } catch (err) {
    return { code: err.code ?? 1, text: `${err.stdout ?? ''}\n${err.stderr ?? ''}` };
  }
};
const expectRefusal = async (desc, script, args, substr) => {
  const r = await run(script, args);
  const hit = r.code !== 0 && r.text.includes(substr);
  (hit ? ok : fail)(`refused: ${desc}${hit ? '' : r.code === 0 ? ' — but it exited 0' : ` — exit ${r.code} without "${substr}"`}`);
};

const manifestPathStd = path.join(examplesDir, 'route.manifest.yaml');

{
  // Zero-area mask region: schema-level refusal (privacy hole, not a no-op).
  const edl = loadExample('route-final.edl.yaml');
  edl.clips.find((c) => c.id === 'round-1').masks[0].w = 0;
  await expectRefusal('mask region with w=0', 'render-draft.mjs',
    ['--manifest', manifestPathStd, '--edl', writeDoc('edl-mask-w0.yaml', edl), '--out', path.join(negDir, 'w0'), '--no-render'],
    'must be > 0');
}
{
  // Mask region extending past the frame: renderer-level refusal.
  const edl = loadExample('route-final.edl.yaml');
  edl.clips.find((c) => c.id === 'round-1').masks[0].x = 0.8; // x+w = 1.173
  await expectRefusal('mask region past the frame edge', 'render-draft.mjs',
    ['--manifest', manifestPathStd, '--edl', writeDoc('edl-mask-past.yaml', edl), '--out', path.join(negDir, 'past'), '--no-render'],
    'extends past the frame');
}

// Governance gates in render-final: every one of these reproductions passed
// silently before the rework, and every one must now be a refusal. All fail
// before any source/render work, so they cost milliseconds.
const edlPathStd = path.join(examplesDir, 'route-final.edl.yaml');
const planPathStd = path.join(examplesDir, 'route-final.audio-plan.yaml');
const finalArgs = (manifestPath, planPath) => ['--manifest', manifestPath, '--edl', edlPathStd,
  '--audio-plan', planPath, '--output-id', 'linkedin', '--out', path.join(negDir, 'final'), '--no-render'];
{
  // Duplicate narration segment ids: the second file used to silently
  // replace the first segment's audio.
  const plan = loadExample('route-final.audio-plan.yaml');
  plan.narration.segments[1].id = plan.narration.segments[0].id;
  await expectRefusal('duplicate narration segment ids', 'render-final.mjs',
    finalArgs(manifestPathStd, writeDoc('plan-dup-id.yaml', plan)),
    'appears more than once');
}
{
  // Music with no manifest rights record: used to render without a warning.
  const man = loadExample('route.manifest.yaml');
  delete man.music;
  await expectRefusal('plan music without manifest music.rights_record', 'render-final.mjs',
    finalArgs(writeDoc('manifest-no-music.yaml', man), planPathStd),
    'rights_record');
}
{
  // Narration while the voice gate is unpassed: manifest voice null used to
  // render with the plan's own voice claim, voiding VOICE_APPROVED.
  const man = loadExample('route.manifest.yaml');
  man.narration.voice = null;
  await expectRefusal('narration with manifest narration.voice null', 'render-final.mjs',
    finalArgs(writeDoc('manifest-voice-null.yaml', man), planPathStd),
    'VOICE_APPROVED');
}
{
  // Manifest declares a privacy mask for the EDL's recording; the EDL places
  // no region anywhere (route.edl.yaml, the archived selection pass). The
  // DRAFT must refuse — draft-first means the draft is the first leakable
  // surface, and this rendered silently (rc=0, zero warnings) before the
  // second rework. render-final runs the same shared check at the same spot.
  await expectRefusal('draft from a mask-declaring manifest and a region-less EDL', 'render-draft.mjs',
    ['--manifest', manifestPathStd, '--edl', path.join(examplesDir, 'route.edl.yaml'),
      '--out', path.join(negDir, 'no-regions'), '--no-render'],
    'no clip places a region');
}
{
  // A zero-span clip (start_s == end_s, face duration carried by the freeze
  // alone) must be refused by BOTH renderers before any composition exists —
  // --no-render included. The second review got a composition out of each.
  const edl = loadExample('route-final.edl.yaml');
  const clip = edl.clips.find((c) => c.id === 'round-1');
  clip.end_s = clip.start_s;
  const zeroSpan = writeDoc('edl-zero-span.yaml', edl);
  await expectRefusal('zero-span clip in render-draft --no-render', 'render-draft.mjs',
    ['--manifest', manifestPathStd, '--edl', zeroSpan, '--out', path.join(negDir, 'zspan-draft'), '--no-render'],
    'must exceed start_s');
  await expectRefusal('zero-span clip in render-final --no-render', 'render-final.mjs',
    ['--manifest', manifestPathStd, '--edl', zeroSpan, '--audio-plan', planPathStd,
      '--output-id', 'linkedin', '--out', path.join(negDir, 'zspan-final'), '--no-render'],
    'must exceed start_s');
}
{
  // Bookend CLI overrides that are not finite non-negative seconds are a
  // usage error: "-5" once rendered a negative opening card and "nope"
  // became NaN, which every comparison waves through.
  await expectRefusal('--open-card-s -5 (negative bookend override)', 'render-final.mjs',
    [...finalArgs(manifestPathStd, planPathStd), '--open-card-s', '-5', '--close-card-s', '18'],
    'non-negative');
  await expectRefusal('--close-card-s nope (non-numeric bookend override)', 'render-final.mjs',
    [...finalArgs(manifestPathStd, planPathStd), '--close-card-s', 'nope'],
    'non-negative');
}
{
  // Narration while the voice gate holds an EMPTY STRING: "" is every bit
  // as much "no recorded selection" as null, and the second review rendered
  // with it. The schema's \S pattern refuses it at load.
  const man = loadExample('route.manifest.yaml');
  man.narration.voice = '';
  await expectRefusal('narration with manifest narration.voice ""', 'render-final.mjs',
    finalArgs(writeDoc('manifest-voice-empty.yaml', man), planPathStd),
    '/narration/voice');
}
{
  // render-final implements only the hybrid grammar; the other styles must
  // be refused, never silently rendered as hybrid.
  const man = loadExample('route.manifest.yaml');
  man.story.style = 'recording-cut';
  await expectRefusal('story.style recording-cut in render-final', 'render-final.mjs',
    finalArgs(writeDoc('manifest-style.yaml', man), planPathStd),
    'only the hybrid grammar');
}
{
  // Subtitles are not implemented in M1: a declared sidecar/burned-in output
  // must be refused loudly, not shipped without its deliverable.
  const man = loadExample('route.manifest.yaml');
  man.outputs[0].subtitles = 'sidecar';
  await expectRefusal('outputs[].subtitles: sidecar in render-final', 'render-final.mjs',
    finalArgs(writeDoc('manifest-subs.yaml', man), planPathStd),
    'NOT implemented in M1');
}

// 5b. The standard worked example, kept honest: manifest, final EDL
//     (bookends included), audio plan — must reach a complete composition
//     with zero extra flags beyond the sanitized-path --source override.
//     Needs the read-only reference assets (ROUTE_SRC, plus ROUTE_ASSETS: a
//     directory holding paulyudin-piano-508963.mp3 and narration/*.wav);
//     skipped with a note when this machine lacks them.
{
  const CL_PUB = process.env.ROUTE_ASSETS ?? '';
  if (!ROUTE_SRC || !existsSync(ROUTE_SRC) || !CL_PUB || !existsSync(path.join(CL_PUB, 'paulyudin-piano-508963.mp3'))) {
    skip('standard-config check: reference assets not present (set ROUTE_SRC and ROUTE_ASSETS to run it)');
  } else {
    const planDir = path.join(out, 'std-plan');
    mkdirSync(path.join(planDir, 'narration'), { recursive: true });
    copyFileSync(planPathStd, path.join(planDir, 'route-final.audio-plan.yaml'));
    copyFileSync(path.join(CL_PUB, 'paulyudin-piano-508963.mp3'), path.join(planDir, 'paulyudin-piano-508963.mp3'));
    for (const f of ['01-hook', '02-interpret', '03-rounds', '04-snapshots', '05-analysis', '06-audit', '07-provenance', '08-closing']) {
      copyFileSync(path.join(CL_PUB, 'narration', `${f}.wav`), path.join(planDir, 'narration', `${f}.wav`));
    }
    const r = await run('render-final.mjs', ['--manifest', manifestPathStd, '--edl', edlPathStd,
      '--audio-plan', path.join(planDir, 'route-final.audio-plan.yaml'),
      '--output-id', 'linkedin', '--out', path.join(out, 'std-final'),
      '--source', ROUTE_SRC, '--no-render']);
    if (r.code !== 0) fail(`standard config with zero bookend flags failed: ${r.text.slice(-400)}`);
    else {
      const rep = JSON.parse(readFileSync(path.join(out, 'std-final', 'linkedin', 'final-report.json'), 'utf8'));
      const t = rep.timeline;
      (t.open_card.duration_s === 5 && t.close_card.duration_s === 8 && t.total_s === 70 ? ok : fail)(
        `standard config, zero extra flags: EDL bookends give ${t.open_card.duration_s}s + footage + ${t.close_card.duration_s}s = ${t.total_s}s`);
      (rep.privacy.regions_rendered === 6 ? ok : fail)(
        `standard config: ${rep.privacy.regions_rendered} mask regions in the final composition (expected 6)`);
    }

    // Rights bound to bytes: point the plan's music at a narration file and
    // the render must refuse — manifest music.source.content_md5 describes
    // different bytes than the file entering the mix (second review; the
    // old rights gate only checked that a record EXISTS).
    const swapped = YAML.parse(readFileSync(path.join(planDir, 'route-final.audio-plan.yaml'), 'utf8'));
    swapped.music.path = 'narration/01-hook.wav';
    const swappedPath = path.join(planDir, 'swapped-music.audio-plan.yaml');
    writeFileSync(swappedPath, YAML.stringify(swapped));
    await expectRefusal('music bed whose bytes differ from music.source.content_md5', 'render-final.mjs',
      ['--manifest', manifestPathStd, '--edl', edlPathStd, '--audio-plan', swappedPath,
        '--output-id', 'linkedin', '--out', path.join(negDir, 'swapped-music'),
        '--source', ROUTE_SRC, '--no-render'],
      'bound to a different file');
  }
}

// 6. The two privacy facts the draft composition must get right, checked on
//    the real Route inputs without an engine render: pinned typography role
//    OBJECTS resolve to family names (never "[object Object]"), and the
//    EDL's mask regions are present in the draft markup.
if (!ROUTE_SRC || !existsSync(ROUTE_SRC)) {
  skip('draft-composition privacy checks need the Route reference recording (set ROUTE_SRC)');
} else {
  const draftDir = path.join(out, 'draft-comp');
  const r = await run('render-draft.mjs', ['--manifest', manifestPathStd,
    '--edl', path.join(examplesDir, 'route-final.edl.yaml'),
    '--out', draftDir, '--source', ROUTE_SRC, '--no-render']);
  if (r.code !== 0) fail(`draft composition (--no-render) failed: ${r.text.slice(-400)}`);
  else {
    const html = readFileSync(path.join(draftDir, 'composition', 'index.html'), 'utf8');
    (!html.includes('[object Object]') ? ok : fail)('draft composition: no "[object Object]" from typography role objects');
    (html.includes('Avenir Next') ? ok : fail)('draft composition: pinned typography object resolved to its family name');
    const maskCount = (html.match(/class="mask solid"/g) ?? []).length;
    (maskCount === 6 ? ok : fail)(`draft composition: ${maskCount} mask region(s) rendered (expected 6 from route-final.edl.yaml)`);
  }
}

const skipNote = skips === 0 ? ''
  : ` (${skips} media-bound check group(s) skipped — set ROUTE_SRC / RAW_SRC / ROUTE_ASSETS to run them)`;
console.log(failures === 0 ? `\nSmoke passed.${skipNote}` : `\n${failures} smoke check(s) FAILED.${skipNote}`);
process.exit(failures === 0 ? 0 : 1);
