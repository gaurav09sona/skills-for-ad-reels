#!/usr/bin/env node
// Installs the skill into a project, or for the whole user account. Copies only what an agent needs: no pictures,
// tests or dependencies. Remembers what it wrote, so an update replaces its own files quietly, removes files the skill
// no longer has, and keeps a backup only of files you changed yourself.
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, realpathSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const ITEMS = ['SKILL.md', 'LICENSE', 'commands', 'references', 'routes', 'tools', 'library'];
const PLACES = { claude: '.claude/skills/umd', agents: '.agents/skills/umd' };
const RECORD = '.installed.json';
const SKIP = /^(node_modules|\.venv|__pycache__|\..*)$/;

const list = (p) => (statSync(p).isFile() ? [p] : readdirSync(p, { withFileTypes: true }).flatMap((e) => (SKIP.test(e.name) ? [] : list(join(p, e.name)))));
const hash = (f) => createHash('sha256').update(readFileSync(f)).digest('hex');
export const skillFiles = () => ITEMS.flatMap((i) => list(join(root, i))).map((f) => relative(root, f).split('\\').join('/'));

// Which agent folders to use: the ones asked for, else the ones the project already has, else Claude Code's.
const choose = (target, agent) => {
  if (agent === 'both') return Object.keys(PLACES);
  if (agent) { if (!PLACES[agent]) throw new Error(`--agent must be claude, agents or both, not "${agent}"`); return [agent]; }
  const have = Object.keys(PLACES).filter((k) => existsSync(join(target, `.${k}`)));
  return have.length ? have : ['claude'];
};

export function install({ target, agent, dryRun = false }) {
  if (existsSync(target) && !statSync(target).isDirectory()) throw new Error(`${target} is not a folder`);
  const files = skillFiles(); const done = []; const stamp = new Date().toISOString().replace(/[:.]/g, '-');
  const { version } = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));
  for (const k of choose(target, agent)) {
    const dir = join(target, PLACES[k]); const rec = join(dir, RECORD);
    if (resolve(dir) === root) throw new Error('this is the installed copy itself; run the installer from a fresh download');
    let before = {};
    if (existsSync(rec)) { try { before = JSON.parse(readFileSync(rec, 'utf8')).files ?? {}; } catch { /* a broken record counts as none */ } }
    const now = {}; const backups = []; const removed = [];
    const keep = (rel) => { const f = join(dir, rel); backups.push(`${rel}.bak-${stamp}`); if (!dryRun) renameSync(f, `${f}.bak-${stamp}`); };
    for (const rel of files) {
      const from = join(root, rel); const to = join(dir, rel); now[rel] = hash(from);
      if (existsSync(to)) { const h = hash(to); if (h === now[rel]) continue; if (h !== before[rel]) keep(rel); }
      if (dryRun) continue;
      mkdirSync(dirname(to), { recursive: true }); copyFileSync(from, to);
    }
    for (const [rel, h] of Object.entries(before)) {
      // only paths this installer could have written, and only inside its own folder
      if (now[rel] || rel.startsWith('/') || rel.split('/').includes('..') || !ITEMS.includes(rel.split('/')[0])) continue;
      const f = join(dir, rel); if (!existsSync(f)) continue;
      if (hash(f) === h) { removed.push(rel); if (!dryRun) rmSync(f); } else keep(rel);
    }
    if (!dryRun) writeFileSync(rec, `${JSON.stringify({ version, files: now }, null, 1)}\n`);
    done.push({ dir, files: files.length, updating: Object.keys(before).length > 0, backups, removed });
  }
  return done;
}

const HELP = `Unparalleled Motion: installs the skill for your coding agent.

  npx github:Phantom-Con-Artist/unparalleled-motion-design [options]

  --target <folder>   project to install into (default: this folder)
  --global            install for your whole user account instead
  --agent <name>      claude, agents (other tools that read .agents), or both
                      (default: whichever the project already uses, else claude)
  --dry-run           show what would happen and write nothing
  --help              this text

Run the same command again to update. To remove it, delete the umd folder it names.`;

const entry = process.argv[1] && existsSync(process.argv[1]) && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url);
if (entry) {
  const a = process.argv.slice(2); const o = {};
  try {
    for (let i = 0; i < a.length; i++) {
      if (a[i] === '--help' || a[i] === '-h') { console.log(HELP); process.exit(0); }
      else if (a[i] === '--global') o.global = true;
      else if (a[i] === '--dry-run') o.dryRun = true;
      else if (a[i] === '--target' || a[i] === '--agent') { if (!a[i + 1] || a[i + 1].startsWith('--')) throw new Error(`${a[i]} needs a value`); o[a[i].slice(2)] = a[++i]; }
      else throw new Error(`unknown option "${a[i]}"`);
    }
    if (o.global && o.target) throw new Error('use --global or --target, not both');
    const target = o.global ? homedir() : resolve(o.target ?? '.');
    if (o.target && !existsSync(target)) throw new Error(`there is no folder ${target}`);
    for (const r of install({ target, agent: o.agent, dryRun: o.dryRun })) {
      console.log(`${o.dryRun ? 'Would install' : r.updating ? 'Updated' : 'Installed'} ${r.files} files in ${r.dir}`);
      if (r.removed.length) console.log(`  removed ${r.removed.length} file(s) the skill no longer has`);
      r.backups.forEach((b) => console.log(`  kept your changed copy: ${b}`));
    }
    if (!o.dryRun) console.log('\nNow ask your agent, for example:\n  /create a 20 second vertical launch video for our folding bike\n\nYou also need ffmpeg. Videos are built with Remotion.');
  } catch (e) { console.error(`${e.message}\nTry --help`); process.exit(2); }
}
