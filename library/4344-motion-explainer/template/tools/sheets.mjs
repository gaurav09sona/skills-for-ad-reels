#!/usr/bin/env node
// sheets.mjs: labelled contact sheets from a folder of frames (many ffmpeg builds have no drawtext, so the
// labels are drawn by Chrome instead).
//
//   node tools/sheets.mjs <frames dir> <out dir> [--fps 2] [--per 20] [--prefix sheet] [--labels labels.json]
//
// Frames are the files in <frames dir> in name order; tile k is labelled k / fps seconds (or with the text from
// --labels, a JSON array with one label per frame). Landscape frames tile 5 across, portrait frames 10 across.
// Exit code 3 when Chrome or puppeteer-core is missing, so a shell script can fall back to an unlabelled tile.

import fs from "node:fs";
import path from "node:path";
import { launch } from "./chrome.mjs";

const argv = process.argv.slice(2);
const opt = (f, d) => { const i = argv.indexOf(f); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const [DIR, OUT] = argv.filter((a, i) => !a.startsWith("--") && !(i > 0 && argv[i - 1].startsWith("--")));
if (!DIR || !OUT) { console.error("usage: node tools/sheets.mjs <frames dir> <out dir> [--fps 2] [--per 20] [--prefix sheet] [--labels labels.json]"); process.exit(2); }
const FPS = +opt("--fps", 2), PER = +opt("--per", 20), PREFIX = opt("--prefix", "sheet");
const LABELS = opt("--labels", null) ? JSON.parse(fs.readFileSync(opt("--labels"), "utf8")) : null;
const frames = fs.readdirSync(DIR).filter((f) => /\.(jpe?g|png)$/i.test(f)).sort();
if (!frames.length) { console.error("no frames in " + DIR); process.exit(1); }
fs.mkdirSync(OUT, { recursive: true });

let browser;
try { browser = await launch(); } catch (e) { console.error(e.message); process.exit(3); }
const page = await browser.newPage();
// the first frame's size decides the grid
const probe = await page.evaluate(async (src) => { const i = new Image(); i.src = src; await i.decode(); return [i.naturalWidth, i.naturalHeight]; },
  "data:image/jpeg;base64," + fs.readFileSync(path.join(DIR, frames[0])).toString("base64"));
const [fw, fh] = probe, cols = Math.min(fw >= fh ? 5 : 10, frames.length), lab = 26, gap = 4;
// the label font shrinks until the longest label fits one line of a tile (a monospace glyph is about 0.6 em)
const longest = Math.max(...frames.map((_, k) => String(LABELS ? LABELS[k] : `${(k / FPS).toFixed(1)}s`).length));
const lfs = Math.max(9, Math.min(17, Math.floor((fw - 14) / (longest * 0.62))));
const written = [];
for (let s = 0; s < frames.length; s += PER) {
  const chunk = frames.slice(s, s + PER), rows = Math.ceil(chunk.length / cols);
  const Wd = cols * fw + (cols - 1) * gap, Hd = rows * (fh + lab) + (rows - 1) * gap;
  const tiles = chunk.map((f, i) => {
    const k = s + i, label = LABELS ? LABELS[k] : `${(k / FPS).toFixed(1)}s`;
    const b64 = fs.readFileSync(path.join(DIR, f)).toString("base64"), mime = /png$/i.test(f) ? "image/png" : "image/jpeg";
    return `<div class="t" style="left:${(i % cols) * (fw + gap)}px;top:${Math.floor(i / cols) * (fh + lab + gap)}px"><b>${String(label).replace(/</g, "&lt;")}</b><img src="data:${mime};base64,${b64}"></div>`;
  }).join("");
  await page.setViewport({ width: Wd, height: Hd, deviceScaleFactor: 1 });
  await page.setContent(`<html><head><style>html,body{margin:0;background:#fff;width:${Wd}px;height:${Hd}px;overflow:hidden}
    .t{position:absolute;width:${fw}px;height:${fh + lab}px}.t b{display:block;height:${lab}px;line-height:${lab}px;padding-left:8px;background:#000;color:#D4FF3B;
    white-space:nowrap;overflow:hidden;font:600 ${lfs}px ui-monospace,Menlo,Consolas,monospace}.t img{display:block;width:${fw}px;height:${fh}px}</style></head><body>${tiles}</body></html>`, { waitUntil: "load" });
  const a = LABELS ? s : Math.round(s / FPS), bb = LABELS ? s + chunk.length - 1 : Math.round((s + chunk.length) / FPS);
  const name = path.join(OUT, LABELS ? `${PREFIX}_${String(s + 1).padStart(3, "0")}.jpg` : `${PREFIX}_${String(a).padStart(3, "0")}-${String(bb).padStart(3, "0")}s.jpg`);
  await page.screenshot({ path: name, type: "jpeg", quality: 84, clip: { x: 0, y: 0, width: Wd, height: Hd } });
  written.push(name);
}
await browser.close();
console.log(`${written.length} sheet(s): ${written.map((w) => path.basename(w)).join(", ")}`);
