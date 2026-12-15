// Scaffold a new video project from the skill's template.
// usage: node <skill>/scripts/new-project.mjs <target-folder>
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { spawnSync } from 'node:child_process';
const target = path.resolve(process.argv[2] || '');
if (!process.argv[2]) { console.error('usage: node new-project.mjs <target-folder>'); process.exit(1); }
if (fs.existsSync(target) && fs.readdirSync(target).length) { console.error('target exists and is not empty: ' + target); process.exit(1); }
const tpl = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'template');
fs.cpSync(tpl, target, { recursive: true });
fs.mkdirSync(path.join(target, 'out'), { recursive: true });
const r = spawnSync('npm install --no-audit --no-fund', { cwd: target, stdio: 'inherit', shell: true });
console.log(r.status === 0 ? `\nready: ${target}\nnext: write script.txt -> python tools/vo.py script.txt -> python tools/words.py -> edit film.js -> node tools/render.mjs --sheet` : 'npm install failed');
