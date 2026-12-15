// Aggregates every check it can run into one ranked report. Checks that cannot run are listed as
// unverified WITH the reason, never skipped silently. Findings rank 4 (floor broken) to 1 (polish).
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { hashFile } from './lib/run.mjs';
import { probeEnvironment } from './probe.mjs';
import { contactSheet } from './contact-sheet.mjs';
import { motionEnergy } from './motion-energy.mjs';
import { motionPulses, motionFindings } from './motion-pulses.mjs';
import { joinProfile } from './join-profile.mjs';
import { flashCheck } from './flash-check.mjs';
import { deliverCheck } from './deliver-check.mjs';
import { parseStoryboard } from './storyboard.mjs';
import { slideshowCheck } from './slideshow-check.mjs';
import { auditCurves } from './curve-audit.mjs';
import { lintDeterminism } from './lint-determinism.mjs';
import { analyzeBoxes } from './analyze-boxes.mjs';
import { validateBrand, brandCheck } from './brand.mjs';

const readJson = (p) => JSON.parse(readFileSync(p, 'utf8'));

export async function buildReport({ input, projectDir, contract, outDir, draft = false }) {
  mkdirSync(outDir, { recursive: true });
  const env = await probeEnvironment();
  if (!env.ffmpeg || !env.ffprobe) throw new Error('ffmpeg and ffprobe are required for the evidence pack');
  const findings = [];
  const unverified = [];
  const evidence = [];

  const sheet = await contactSheet({ input, outDir: join(outDir, 'contact'), count: 8 });
  evidence.push(`contact sheet: ${sheet.sheetPath}`);

  // holds declared in the storyboard are intent, not dead air; a broken storyboard is reported further down
  const sb = projectDir && join(projectDir, 'storyboard.md');
  let shots = null;
  let shotsError = null;
  if (sb && existsSync(sb)) { try { shots = parseStoryboard(readFileSync(sb, 'utf8')); } catch (e) { shotsError = e; } }
  const holds = (shots ?? []).flatMap((s) => s.holds ?? []);
  if (holds.length) evidence.push(`declared holds (not counted as dead air): ${holds.map((h) => `${h.from} to ${h.to}s, ${h.why}`).join('; ')}`);

  const me = await motionEnergy({ input, holds: holds.map((h) => ({ start: h.from, end: h.to })) });
  const curvePath = join(outDir, 'motion-energy.json');
  writeFileSync(curvePath, JSON.stringify(me, null, 2));
  evidence.push(`motion-energy curve: ${curvePath}`);
  for (const d of me.deadAir) findings.push({ id: 'dead-air', severity: 2, message: `almost no motion from ${d.start.toFixed(1)}s to ${d.end.toFixed(1)}s with no declared hold`, evidence: curvePath });
  if (me.flat) findings.push({ id: 'flat-motion', severity: 2, message: 'motion energy is nearly constant across the whole file', evidence: curvePath });

  // how it moves: frozen against drifting holds, pulses, and whether cuts are made on motion
  const mp = await motionPulses({ input, holds: holds.map((h) => ({ start: h.from, end: h.to })) });
  const pulsePath = join(outDir, 'motion-pulses.json');
  writeFileSync(pulsePath, JSON.stringify(mp, null, 1));
  evidence.push(`motion pulses: ${pulsePath} (still ${Math.round((mp.stillShare ?? 0) * 100)}%, drifting ${Math.round((mp.driftShare ?? 0) * 100)}%, cuts on motion ${mp.cuts.onMotion === null ? 'n/a' : `${Math.round(mp.cuts.onMotion * 100)}%`})`);
  findings.push(...motionFindings(mp, pulsePath));

  // safety first: flashing is a top-severity fault in any film
  const fl = await flashCheck({ input });
  findings.push(...fl.findings);
  evidence.push(`flash screen: worst second covers ${Math.round(Math.max(fl.worst.general.area, fl.worst.red.area) * 100)}% of the frame`);

  // works on any file: a longer film where most of the frame never changes over is one slide, whatever moves on it
  const jp = await joinProfile({ input });
  evidence.push(`joins seen: ${jp.summary.cuts} cuts, ${jp.summary.soft} soft`);
  if (jp.duration > 8 && !jp.joins.length) findings.push({ id: 'no-joins', severity: 3, message: `the picture never changes over in ${jp.duration.toFixed(1)}s: one ground, no visible join (a declared one-take may be fine; very slow or low-contrast joins can be missed)`, evidence: 'tools/join-profile.mjs' });

  if (contract) {
    const dc = await deliverCheck({ input, contract, draft });
    findings.push(...dc.findings);
    if (dc.measured.hasAudio && !dc.measured.loudness) unverified.push('loudness: the file has sound but the contract sets no loudness target, so it was not measured');
    evidence.push(`measured: ${JSON.stringify(dc.measured)}`);
  } else unverified.push('delivery contract: none given (size, fps, codec, audio, loudness not checked against a target)');

  if (shots) findings.push(...slideshowCheck(shots));
  else if (shotsError) findings.push({ id: 'storyboard-invalid', severity: 3, message: shotsError.message, evidence: sb });
  else unverified.push('slideshow check: no storyboard.md in the project');

  const sj = projectDir && join(projectDir, 'style.json');
  const cj = projectDir && join(projectDir, 'score.json');
  if (sj && cj && existsSync(sj) && existsSync(cj)) findings.push(...auditCurves({ style: readJson(sj), score: readJson(cj) }));
  else unverified.push('curve audit: style.json and score.json not both present');

  if (projectDir && existsSync(projectDir)) findings.push(...(await lintDeterminism(projectDir)));
  else unverified.push('determinism lint: no project source directory given');

  const bj = projectDir && join(projectDir, 'boxes.json');
  if (bj && existsSync(bj)) findings.push(...analyzeBoxes(readJson(bj)));
  else unverified.push('per-frame text boxes: no boxes.json (needs route collection; see routes/)');

  const bk = projectDir && join(projectDir, 'brand.json');
  if (bk && existsSync(bk)) {
    const brand = readJson(bk);
    findings.push(...validateBrand(brand, { dir: projectDir }));
    try { findings.push(...(await brandCheck({ input, brand })).findings); }
    catch (e) { findings.push({ id: 'brand-check-failed', severity: 2, message: e.message, evidence: bk }); }
  } else unverified.push('brand kit: no brand.json in the project (authentic colours, logo, mascot and type not checked)');

  unverified.push('photosensitivity: screened on a coarse grid, not a certified test');
  unverified.push('audio sync, hierarchy, taste and whether the piece serves its claim: human review required');

  findings.sort((a, b) => b.severity - a.severity);
  const md = [
    '# UMD report', '', `Input: ${resolve(input)}`, '',
    '## Open these first', ...evidence.map((e) => `- ${e}`), '',
    '## Findings (ranked: 4 floor broken, 3 top need missed, 2 timid or generic, 1 polish)',
    ...(findings.length ? findings.map((f) => `- **[${f.severity}] ${f.id}**: ${f.message} (evidence: ${f.evidence})`) : ['- none from the checks that ran']), '',
    '## Unverified (not checked, and why)', ...unverified.map((u) => `- ${u}`), '',
    'A passing check is a measurement, not quality. Open the images before judging.', '',
  ].join('\n');
  const markdownPath = join(outDir, 'report.md');
  writeFileSync(markdownPath, md);
  // machine-readable twin for tools/done-gate.mjs
  writeFileSync(join(outDir, 'report.json'), JSON.stringify({ input: resolve(input), sha256: await hashFile(input), draft, checkedContract: Boolean(contract), findings, unverified }, null, 2));
  return { markdownPath, findings, unverified };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const input = a.find((x, i) => !x.startsWith('--') && !['--project', '--contract', '--out'].includes(a[i - 1]));
  if (!input || !opt('--out')) { console.error('usage: report.mjs <video> --out <dir> [--project dir] [--contract file.json] [--draft]'); process.exit(2); }
  try {
    const r = await buildReport({ input, projectDir: opt('--project'), contract: opt('--contract') ? readJson(opt('--contract')) : undefined, outDir: opt('--out'), draft: a.includes('--draft') });
    console.log(JSON.stringify({ report: r.markdownPath, findings: r.findings.length, unverified: r.unverified.length }));
  } catch (e) { console.error(e.message); process.exit(1); }
}
