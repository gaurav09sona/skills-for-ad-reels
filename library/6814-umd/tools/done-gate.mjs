// The last gate before delivery. Blocks when the evidence is missing, stale, from a draft, or shows a broken floor.
// Passing means the records and checks exist for THIS file. It does not mean the film is good.
import { existsSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { validateBrand } from './brand.mjs';
import { hashFile } from './lib/run.mjs';

const RECORDS = ['direction.md', 'storyboard.md', 'assets.md', 'contract.json'];

export async function doneGate({ video, projectDir, evidence }) {
  const blocks = [];
  const block = (id, message, fix) => blocks.push({ id, message, fix });
  if (!existsSync(video)) throw new Error(`no video at ${video}`);

  for (const r of RECORDS) {
    const p = join(projectDir, r);
    if (!existsSync(p) || !readFileSync(p, 'utf8').trim()) block('missing-record', `${r} is missing or empty`, `write ${r}`);
  }

  const bk = join(projectDir, 'brand.json');
  const cp = join(projectDir, 'contract.json');
  let contract = {};
  if (existsSync(cp)) { try { contract = JSON.parse(readFileSync(cp, 'utf8')); } catch (e) { block('missing-record', `contract.json cannot be read: ${e.message}`, 'fix the JSON'); } }
  if (existsSync(bk)) {
    try { for (const f of validateBrand(JSON.parse(readFileSync(bk, 'utf8')), { dir: projectDir }).filter((x) => x.severity >= 3)) block('brand-kit', f.message, 'source the value or mark it as unverified in the kit'); }
    catch (e) { block('brand-kit', `brand.json cannot be read: ${e.message}`, 'fix the JSON'); }
  } else if (!contract.noBrand) block('no-brand-kit', 'there is no brand.json and no reason why', 'build the kit, or put "noBrand": "<reason>" in contract.json');

  const rp = join(evidence, 'report.json');
  let tellTheUser = [];
  if (!existsSync(rp)) block('no-evidence', `no report in ${evidence}`, 'run tools/report.mjs on the final file with --project and --contract');
  else {
    const r = JSON.parse(readFileSync(rp, 'utf8'));
    tellTheUser = r.unverified;
    if (r.sha256 !== (await hashFile(video))) block('stale-evidence', 'the report was made on a different version of this file', 'run the report again on the file you deliver');
    if (r.draft) block('draft-report', 'the report was run with --draft', 'run it on the full-size file without --draft');
    if (!r.checkedContract) block('no-contract-check', 'the report was run without --contract', 'run it again with the contract');
    for (const f of r.findings.filter((x) => x.severity >= 4)) block('floor-broken', `${f.id}: ${f.message}`, f.evidence);
    tellTheUser = [...tellTheUser, ...r.findings.filter((x) => x.severity === 3).map((f) => `open finding, ${f.id}: ${f.message}`)];
  }
  return { ok: blocks.length === 0, blocks, tellTheUser };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const video = a.find((x, i) => !x.startsWith('--') && !['--project', '--evidence'].includes(a[i - 1]));
  if (!video || !opt('--project') || !opt('--evidence')) { console.error('usage: done-gate.mjs <final video> --project <dir> --evidence <last report dir>'); process.exit(2); }
  try {
    const r = await doneGate({ video, projectDir: opt('--project'), evidence: opt('--evidence') });
    console.log(r.ok ? 'PASS: the records and evidence exist for this file. This is not a judgement of quality.' : `BLOCKED: ${r.blocks.length}\n${r.blocks.map((b) => `- ${b.id}: ${b.message}\n  fix: ${b.fix}`).join('\n')}`);
    if (r.tellTheUser.length) console.log(`Say in the final message:\n${r.tellTheUser.map((u) => `- ${u}`).join('\n')}`);
    process.exit(r.ok ? 0 : 1);
  } catch (e) { console.error(e.message); process.exit(2); }
}
