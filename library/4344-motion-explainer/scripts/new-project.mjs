#!/usr/bin/env node
// new-project.mjs: start a motion-explainer project from the template.
//
//   node scripts/new-project.mjs ~/motion/acme --name "Acme" --url https://acme.com
//   node scripts/new-project.mjs ./acme --format 16:9 --no-install
//
// Copies template/ (the generator, the painters, the fonts, the tools) into the folder, turns scenes.example.json
// into scenes.json, writes meta.json, installs puppeteer-core (for the site captures and labelled contact sheets)
// and synthesises the sound-effect kit with ffmpeg. It never overwrites an existing scenes.json or build.mjs
// (pass --force to refresh build.mjs, snippets/ and tools/ in an existing project; scenes.json is always kept).
// --hf <version> pins another HyperFrames CLI version in package.json (default: the tested one).

import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const TPL = path.join(SKILL, "template");
const argv = process.argv.slice(2);
const opt = (f, d) => { const i = argv.indexOf(f); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const WITH_VALUE = new Set(["--name", "--url", "--format", "--hf"]);
let DIR = null;
for (let i = 0; i < argv.length; i++) { if (WITH_VALUE.has(argv[i])) { i++; continue; } if (!argv[i].startsWith("--")) { DIR = argv[i]; break; } }
if (!DIR) { console.error('usage: node scripts/new-project.mjs <folder> [--name "Brand"] [--url https://site] [--format 9:16|16:9|both] [--hf 0.8.81] [--no-install] [--force]'); process.exit(2); }
const OUT = path.resolve(DIR.replace(/^~(?=$|[\\/])/, process.env.HOME || process.env.USERPROFILE || "~"));
const FORCE = argv.includes("--force");
const win = process.platform === "win32";
fs.mkdirSync(OUT, { recursive: true });

const KEEP = new Set(["scenes.json"]);
const REFRESH = new Set(["build.mjs", "snippets", "tools", "fonts", "package.json", "hyperframes.json"]);
function copy(src, dst, top) {
  const st = fs.statSync(src);
  if (st.isDirectory()) { fs.mkdirSync(dst, { recursive: true }); for (const f of fs.readdirSync(src)) copy(path.join(src, f), path.join(dst, f), false); return; }
  if (fs.existsSync(dst) && !(FORCE && [...REFRESH].some((r) => path.relative(OUT, dst).split(path.sep)[0] === r))) return;
  fs.copyFileSync(src, dst);
}
for (const f of fs.readdirSync(TPL)) {
  if (f === "node_modules" || KEEP.has(f)) continue;
  copy(path.join(TPL, f), path.join(OUT, f), true);
}
const scenes = path.join(OUT, "scenes.json");
if (!fs.existsSync(scenes)) {
  const ex = JSON.parse(fs.readFileSync(path.join(TPL, "scenes.example.json"), "utf8"));
  if (opt("--name")) ex.brand.name = opt("--name");
  if (opt("--url")) { try { ex.brand.url = new URL(opt("--url")).hostname.replace(/^www\./, ""); } catch (e) { ex.brand.url = opt("--url"); } }
  if (opt("--format")) ex.format = opt("--format");
  fs.writeFileSync(scenes, JSON.stringify(ex, null, 2) + "\n");
}
const name = opt("--name", path.basename(OUT));
const meta = path.join(OUT, "meta.json");
if (!fs.existsSync(meta)) fs.writeFileSync(meta, JSON.stringify({ id: path.basename(OUT).toLowerCase().replace(/[^a-z0-9]+/g, "-"), name, createdAt: new Date().toISOString() }, null, 2) + "\n");
// pin another CLI version when asked
const HFV = opt("--hf", null);
if (HFV) {
  const pj = path.join(OUT, "package.json");
  const p = JSON.parse(fs.readFileSync(pj, "utf8"));
  const old = p.config.hyperframes;
  p.config.hyperframes = HFV;
  for (const k of Object.keys(p.scripts)) p.scripts[k] = p.scripts[k].split(`hyperframes@${old}`).join(`hyperframes@${HFV}`);
  fs.writeFileSync(pj, JSON.stringify(p, null, 2) + "\n");
}
for (const d of ["assets/music", "assets/brand", "assets/vo", "renders", "qa"]) fs.mkdirSync(path.join(OUT, d), { recursive: true });
if (!argv.includes("--no-install")) {
  console.log("installing puppeteer-core (captures and contact sheets)...");
  const r = spawnSync(win ? "npm.cmd" : "npm", ["install", "--no-audit", "--no-fund", "--loglevel", "error"], { cwd: OUT, stdio: "inherit", shell: win });
  if (r.status !== 0) console.error("npm install failed: run it yourself in the project folder (the build works without it; captures and labelled sheets need it)");
}
const s = spawnSync(process.execPath, [path.join(OUT, "tools", "make-sfx.mjs")], { cwd: OUT, stdio: "inherit" });
if (s.status !== 0) console.error("the sound kit was not made (is ffmpeg installed?): run  node tools/make-sfx.mjs  later");
const hf = JSON.parse(fs.readFileSync(path.join(OUT, "package.json"), "utf8")).config.hyperframes;
console.log(`
project ready: ${OUT}
next, inside that folder:
  npm run hf -- capture <url> -o capture --skip-vision   brand research: text, colours, fonts, assets (HyperFrames ${hf})
  node tools/brand.mjs                                   brand.json: colours, fonts, logo, the site's words
  node tools/capture.mjs <url>                           desktop and phone screenshots with measured targets
  (write scenes.json)  node build.mjs                    build the composition
  npm run lint && npm run check && npm run draft         check it and render a draft`);
