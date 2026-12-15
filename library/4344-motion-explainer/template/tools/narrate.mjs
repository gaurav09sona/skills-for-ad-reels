#!/usr/bin/env node
// narrate.mjs: a local voice for every scene that has a line to say, plus its word timings.
//
//   node tools/narrate.mjs                 every scene with "say" in scenes.json (skips lines already made)
//   node tools/narrate.mjs --force         remake every line
//   node tools/narrate.mjs --voice bf_emma --speed 1.05
//
// Voice: npx hyperframes tts (Kokoro-82M, runs on this computer, no account, nothing uploaded). Word timing:
// npx hyperframes transcribe (whisper.cpp, also local). Writes assets/vo/s01.wav + s01.json ([{ text, start, end }]
// with the script's own spelling) per scene. build.mjs then stretches each scene to fit its line, lands the headline
// words ON their spoken times and burns in captions when "captions": true.
//
// Kokoro needs Python 3.10+ with two packages. Put them in a virtual environment whose path is SHORT (espeak-ng
// cannot read its data from a path longer than about 140 characters, and fails with "Error processing file
// .../phontab"):
//   python3 -m venv ~/.venvs/kokoro && ~/.venvs/kokoro/bin/pip install kokoro-onnx soundfile
//   export HYPERFRAMES_PYTHON=~/.venvs/kokoro/bin/python        (Windows: set HYPERFRAMES_PYTHON=%USERPROFILE%\.venvs\kokoro\Scripts\python.exe)
// The first run downloads the voice model (about 350 MB) and the transcription model (about 500 MB) once.

import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { hfVersion } from "./chrome.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const opt = (f, d) => { const i = argv.indexOf(f); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const brief = JSON.parse(fs.readFileSync(path.join(ROOT, "scenes.json"), "utf8"));
const N = (brief.audio || {}).narration || {};
const VOICE = opt("--voice", N.voice || "af_heart"), SPEED = opt("--speed", String(N.speed || 1));
const FORCE = argv.includes("--force");
const HF = hfVersion(), win = process.platform === "win32";
const OUT = path.join(ROOT, "assets", "vo");
fs.mkdirSync(OUT, { recursive: true });
const hf = (args) => spawnSync(win ? "npx.cmd" : "npx", ["--yes", `hyperframes@${HF}`, ...args], { encoding: "utf8", shell: win, env: process.env, maxBuffer: 64 * 1024 * 1024 });
const strip = (s) => String(s || "").replace(/\x1b\[[0-9;]*m/g, "");
const norm = (w) => String(w).toLowerCase().replace(/[^a-z0-9']/g, "");

let made = 0, kept = 0;
for (const [i, s] of (brief.scenes || []).entries()) {
  if (!s.say) continue;
  const id = "s" + String(i + 1).padStart(2, "0");
  const wav = path.join(OUT, id + ".wav"), txt = path.join(OUT, id + ".txt"), words = path.join(OUT, id + ".json");
  const line = String(s.say).trim();
  if (!FORCE && fs.existsSync(wav) && fs.existsSync(words) && fs.existsSync(txt) && fs.readFileSync(txt, "utf8") === line + "|" + VOICE + "|" + SPEED) { kept++; continue; }
  let r = hf(["tts", line, "--voice", VOICE, "--speed", SPEED, "--output", wav]);
  if (r.status !== 0 || !fs.existsSync(wav)) {
    const msg = strip(r.stdout + r.stderr);
    console.error(`${id}: the voice failed.\n${msg.split("\n").filter((l) => /fail|error|install|python|kokoro|phontab/i.test(l)).slice(-4).join("\n")}`);
    if (/kokoro|python/i.test(msg)) console.error("Fix: create a Kokoro venv with a short path and point HYPERFRAMES_PYTHON at it (see the top of tools/narrate.mjs).");
    if (/phontab/i.test(msg)) console.error("Fix: your Python venv path is too long for espeak-ng. Make one at ~/.venvs/kokoro and set HYPERFRAMES_PYTHON.");
    process.exit(1);
  }
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "mx-tr-"));
  r = hf(["transcribe", wav, "--dir", tmp, "--json"]);
  const tf = path.join(tmp, "transcript.json");
  if (!fs.existsSync(tf)) { console.error(`${id}: transcription failed: ${strip(r.stdout + r.stderr).split("\n").slice(-3).join(" ")}`); process.exit(1); }
  let W = JSON.parse(fs.readFileSync(tf, "utf8")).map((w) => ({ text: String(w.text).trim(), start: +w.start, end: +w.end })).filter((w) => w.text);
  fs.rmSync(tmp, { recursive: true, force: true });
  // captions use the script's own spelling: walk the script and the transcript together
  const script = line.split(/\s+/).filter(Boolean);
  if (script.length === W.length) W = W.map((w, k) => ({ ...w, text: script[k] }));
  else {
    let j = 0;
    W = W.map((w) => { for (let k = j; k < Math.min(script.length, j + 3); k++) if (norm(script[k]) === norm(w.text)) { j = k + 1; return { ...w, text: script[k] }; } return w; });
  }
  fs.writeFileSync(words, JSON.stringify(W, null, 1));
  fs.writeFileSync(txt, line + "|" + VOICE + "|" + SPEED);
  const dur = W.length ? W[W.length - 1].end : 0;
  console.log(`${id}  ${dur.toFixed(2)}s  ${W.length} words  "${line.slice(0, 60)}${line.length > 60 ? "..." : ""}"`);
  made++;
}
console.log(`narration: ${made} line(s) made, ${kept} kept (voice ${VOICE}). Now: node build.mjs`);
