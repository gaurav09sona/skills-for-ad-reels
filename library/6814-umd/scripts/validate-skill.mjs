// Validates the UMD skill structure: frontmatter, relative links, compactness, ban detectors.
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const COMMANDS = ['create', 'polish', 'report-slop', 'reanimate', 'showreel'];
const MAX_WORDS = 900;
const SECTIONS = ['commands', 'references', 'routes'];

function mdFiles(root) {
  const out = [];
  if (existsSync(join(root, 'SKILL.md'))) out.push(join(root, 'SKILL.md'));
  for (const s of SECTIONS) {
    const d = join(root, s);
    if (!existsSync(d)) continue;
    for (const f of readdirSync(d)) if (f.endsWith('.md')) out.push(join(d, f));
  }
  return out;
}

function frontmatter(text) {
  const m = text.match(/^---\n([\s\S]*?)\n---\n/);
  if (!m) return null;
  const fm = {};
  for (const line of m[1].split('\n')) {
    const kv = line.match(/^([\w-]+):\s*(.*)$/);
    if (kv) fm[kv[1]] = kv[2].trim();
  }
  return fm;
}

export function validateSkill(root) {
  const errors = [];
  const skillPath = join(root, 'SKILL.md');
  if (!existsSync(skillPath)) {
    errors.push('SKILL.md is missing');
  } else {
    const fm = frontmatter(readFileSync(skillPath, 'utf8'));
    if (!fm) errors.push('SKILL.md has no frontmatter');
    else {
      if (!fm.name) errors.push('SKILL.md frontmatter is missing name');
      if (!fm.description) errors.push('SKILL.md frontmatter is missing description');
    }
  }
  for (const c of COMMANDS) {
    if (!existsSync(join(root, 'commands', `${c}.md`))) errors.push(`commands/${c}.md is missing`);
  }
  for (const file of mdFiles(root)) {
    const rel = file.slice(root.length + 1);
    const text = readFileSync(file, 'utf8');
    for (const m of text.matchAll(/\]\(([^)\s]+)\)/g)) {
      const target = m[1].split('#')[0];
      if (!target || /^[a-z]+:/i.test(target)) continue;
      if (!existsSync(resolve(dirname(file), target))) errors.push(`${rel}: broken link ${m[1]}`);
    }
    if (rel.startsWith('references/') || rel.startsWith('routes/') || rel.startsWith('commands/')) {
      const words = text.split(/\s+/).filter(Boolean).length;
      if (words > MAX_WORDS) errors.push(`${rel}: ${words} words, over the ${MAX_WORDS} word limit`);
    }
  }
  const bans = join(root, 'references', 'bans.md');
  if (existsSync(bans)) {
    for (const line of readFileSync(bans, 'utf8').split('\n')) {
      if (!line.trim().startsWith('|')) continue;
      const cells = line.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
      if (/^[-: ]+$/.test(cells[0]) || !/^\d/.test(cells[0])) continue;
      if (!cells[cells.length - 1]) errors.push(`references/bans.md: ban ${cells[0]} has no detector`);
    }
  }
  return { ok: errors.length === 0, errors };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
  const r = validateSkill(root);
  for (const e of r.errors) console.error(e);
  console.log(r.ok ? 'skill valid' : `${r.errors.length} problem(s)`);
  process.exit(r.ok ? 0 : 1);
}
