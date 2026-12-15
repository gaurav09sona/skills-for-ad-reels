// Tier 0 gate (bans 0.1 to 0.3): things that make a frame-by-frame render wrong or non-reproducible.
// Source-level, route-neutral: it scans text, so it works for any JS/CSS based route.
import { readdir, readFile } from 'node:fs/promises';
import { join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SKIP = new Set(['node_modules', 'out', '.git', 'dist', 'build', '.venv', '.claude', '.agents', 'evidence']);
const EXT = /\.(tsx?|jsx?|mjs|cjs|css)$/;
const RULES = [
  { id: '0.1', re: /@keyframes\b|\banimation(-[a-z-]+)?\s*:|\btransition(-[a-z-]+)?\s*:|\b(animate|transition)-[a-z0-9[]|\b(setTimeout|setInterval|requestAnimationFrame)\s*\(/,
    message: 'CSS animation/transition, Tailwind animate-/transition- class, or timer-driven animation: Remotion-style renderers draw frames independently and possibly out of order' },
  { id: '0.2', re: /\bMath\.random\s*\(|\bDate\.now\s*\(/, message: 'non-deterministic value in a render path: seed it from the frame instead' },
  { id: '0.3', re: /\bfetch\(\s*['"`]https?:|\bsrc\s*=\s*['"]https?:|url\(\s*['"]?https?:/, message: 'network asset loaded at render time: bundle it locally and list it in assets.md' },
];

async function* walk(dir) {
  for (const e of await readdir(dir, { withFileTypes: true })) {
    if (SKIP.has(e.name)) continue;
    const p = join(dir, e.name);
    if (e.isDirectory()) yield* walk(p);
    else if (EXT.test(e.name)) yield p;
  }
}

export async function lintDeterminism(dir) {
  const findings = [];
  for await (const file of walk(dir)) {
    const lines = (await readFile(file, 'utf8')).split('\n');
    lines.forEach((line, i) => {
      const t = line.trim();
      if (t.startsWith('//') || t.startsWith('/*') || t.startsWith('*')) return;
      // Tooling code that is not animation (a measurement probe) may opt out of a line, with a written reason.
      if (/umd-allow:\s*\S/.test(line)) return;
      for (const r of RULES) {
        if (r.re.test(line)) findings.push({ id: r.id, severity: 4, message: r.message, evidence: `${relative(dir, file).split('\\').join('/')}:${i + 1}` });
      }
    });
  }
  return findings;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const dir = process.argv[2] ?? '.';
  const f = await lintDeterminism(dir);
  for (const x of f) console.log(`${x.evidence}  [${x.id}] ${x.message}`);
  console.log(f.length ? `${f.length} Tier 0 finding(s)` : 'no Tier 0 determinism findings');
  process.exit(f.length ? 1 : 0);
}
