#!/usr/bin/env node
// check-setup.mjs: is this computer ready to make motion explainers? Prints what is missing and the exact fix.
//
//   node scripts/check-setup.mjs                the essentials: Node 22+, ffmpeg, ffprobe, HyperFrames, Chrome
//   node scripts/check-setup.mjs --narration    also the local voice (Kokoro) and word timing (whisper.cpp)
//
// Exit code 0 when the essentials are ready (narration extras only warn).

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const SKILL = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const HF = JSON.parse(fs.readFileSync(path.join(SKILL, "template", "package.json"), "utf8")).config.hyperframes;
const NARR = process.argv.includes("--narration");
const win = process.platform === "win32", mac = process.platform === "darwin";
const run = (cmd, args, o = {}) => spawnSync(cmd, args, { encoding: "utf8", shell: win, timeout: o.timeout || 240000, env: process.env });
const rows = [];
let bad = 0;
const ok = (what, detail) => rows.push(["OK", what, detail]);
const miss = (what, fix, hard = true) => { rows.push([hard ? "MISSING" : "optional", what, fix]); if (hard) bad++; };

// Node
const major = +process.versions.node.split(".")[0];
if (major >= 22) ok("Node.js", "v" + process.versions.node);
else miss("Node.js 22 or newer", `you have v${process.versions.node}. ${mac ? "brew install node   (or the LTS installer from nodejs.org)" : win ? "winget install OpenJS.NodeJS.LTS" : "install Node 22+ from nodejs.org (or nvm install 22); distro packages are often older"}`);

// ffmpeg / ffprobe
for (const b of ["ffmpeg", "ffprobe"]) {
  const r = run(b, ["-version"]);
  if (r.status === 0) ok(b, (r.stdout.split("\n")[0] || "").replace(/ Copyright.*/, ""));
  else miss(b, mac ? "brew install ffmpeg" : win ? "winget install Gyan.FFmpeg   (then open a new terminal)" : "sudo apt install ffmpeg   (or your distro's package)");
}

// HyperFrames CLI (downloads on first use)
const npx = win ? "npx.cmd" : "npx";
const hv = run(npx, ["--yes", `hyperframes@${HF}`, "--version"]);
const hvs = ((hv.stdout || "") + (hv.stderr || "")).replace(/\x1b\[[0-9;]*m/g, "");
if (hv.status === 0 && /\d+\.\d+\.\d+/.test(hvs)) ok("HyperFrames CLI", `hyperframes@${HF} (${(/\d+\.\d+\.\d+/.exec(hvs) || [""])[0]})`);
else miss("HyperFrames CLI", `npx --yes hyperframes@${HF} --version failed. Check your internet connection and Node version, then run it again.`);

// Chrome for rendering (HyperFrames manages its own)
if (hv.status === 0) {
  const b = run(npx, ["--yes", `hyperframes@${HF}`, "browser", "ensure"], { timeout: 600000 });
  const out = ((b.stdout || "") + (b.stderr || "")).replace(/\x1b\[[0-9;]*m/g, "");
  const p = out.split(/\r?\n/).map((l) => l.trim()).reverse().find((l) => fs.existsSync(l.replace(/^[^/A-Za-z]*(?=[/A-Za-z]:?[\\/])/, "")));
  if (b.status === 0) ok("Chrome (render browser)", p ? p.replace(os.homedir(), "~") : "ready");
  else miss("Chrome (render browser)", `npx --yes hyperframes@${HF} browser ensure`);
}

// the official HyperFrames skills are optional but useful (framework rules for hand edits)
const skillDirs = [path.join(os.homedir(), ".claude", "skills", "hyperframes"), path.join(process.cwd(), ".claude", "skills", "hyperframes"), path.join(os.homedir(), ".agents", "skills", "hyperframes")];
if (skillDirs.some((d) => fs.existsSync(d))) ok("HyperFrames skills", "installed");
else miss("HyperFrames skills (optional)", "npx skills add heygen-com/hyperframes   (pick Core Skills), or  npx hyperframes skills update", false);

if (NARR) {
  const py = process.env.HYPERFRAMES_PYTHON || (win ? "python" : "python3");
  const k = run(py, ["-c", "import kokoro_onnx, soundfile, espeakng_loader as e; print(e.get_data_path())"]);
  if (k.status === 0) {
    const dp = k.stdout.trim();
    if (dp.length > 140) miss("Kokoro voice", `your Python environment's path is too long for espeak-ng (${dp.length} characters). Make a venv with a short path: python3 -m venv ~/.venvs/kokoro, pip install kokoro-onnx soundfile, set HYPERFRAMES_PYTHON`, false);
    else ok("Kokoro voice", `${py} has kokoro-onnx`);
  } else miss("Kokoro voice (narration only)", `python3 -m venv ~/.venvs/kokoro && ~/.venvs/kokoro/bin/pip install kokoro-onnx soundfile && export HYPERFRAMES_PYTHON=~/.venvs/kokoro/bin/python${win ? "   (Windows: %USERPROFILE%\\.venvs\\kokoro\\Scripts\\python.exe)" : ""}`, false);
  const w = run(win ? "where" : "which", ["whisper-cli"]);
  if (w.status === 0) ok("whisper.cpp (word timing)", w.stdout.trim().split(/\r?\n/)[0]);
  else miss("whisper.cpp (narration only)", mac ? "brew install whisper-cpp   (npx hyperframes transcribe also tries this itself)" : "npx hyperframes transcribe builds it from source when git and cmake are installed; or see github.com/ggml-org/whisper.cpp", false);
}

const wid = Math.max(...rows.map((r) => r[1].length));
for (const [s, w, d] of rows) console.log(`${s.padEnd(9)} ${w.padEnd(wid)}  ${d}`);
console.log(bad ? `\n${bad} essential(s) missing: fix them, then run this again.` : "\nReady. Make a project: node scripts/new-project.mjs <folder> --name \"Brand\" --url https://example.com");
process.exit(bad ? 1 : 0);
