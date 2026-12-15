#!/usr/bin/env node
// fetch-font.mjs: bring a brand's display font into the project, from Google Fonts only (open licences).
//
//   node tools/fetch-font.mjs "Anton"                    every weight the family has, latin + latin-ext
//   node tools/fetch-font.mjs "Space Grotesk" 700        one weight (or a range, 300..700, for a variable family)
//
// Writes fonts/<Family>-<style>-<subset>.woff2, appends the @font-face rules to fonts/brand-fonts.css (build.mjs
// splices that file into the page) and saves the family's licence into fonts/licenses/. Then set
// "brand": { "font": { "display": "Anton" } } in scenes.json and use the "brand" look.
// A family that is not on Google Fonts is usually not yours to redistribute: keep the look's own fonts instead.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const FAM = process.argv[2];
const WGT = process.argv[3] || null;
if (!FAM) { console.error('usage: node tools/fetch-font.mjs "Family Name" [weight | 300..700]'); process.exit(2); }
const UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36";
const q = FAM.trim().replace(/ /g, "+");
const tries = WGT ? [`${q}:wght@${WGT}`] : [`${q}:ital,wght@0,100..900;1,100..900`, `${q}:wght@100..900`, `${q}:wght@400;700`, q];
let css = null;
for (const t of tries) {
  const r = await fetch(`https://fonts.googleapis.com/css2?family=${t}&display=block`, { headers: { "user-agent": UA } }).catch(() => null);
  if (r && r.ok) { css = await r.text(); break; }
}
if (!css) { console.error(`"${FAM}" is not on Google Fonts (or you are offline). Use the look's own fonts; never ship a font you do not have the rights to.`); process.exit(1); }
const dir = path.join(ROOT, "fonts");
fs.mkdirSync(path.join(dir, "licenses"), { recursive: true });
const base = FAM.replace(/[^A-Za-z0-9]/g, "");
const rules = [];
const re = /\/\* ([a-z-]+) \*\/\s*@font-face\s*\{([^}]*)\}/g;
let m, n = 0;
while ((m = re.exec(css))) {
  if (m[1] !== "latin" && m[1] !== "latin-ext") continue;
  const b = m[2];
  const style = (/font-style:\s*([a-z]+)/.exec(b) || [])[1] || "normal";
  const weight = (/font-weight:\s*([^;]+);/.exec(b) || [])[1] || "400";
  const range = (/unicode-range:\s*([^;]+);/.exec(b) || [])[1] || "";
  const url = (/url\(([^)]+)\)/.exec(b) || [])[1];
  if (!url) continue;
  const file = `${base}-${style}-${weight.replace(/\s+/g, "_")}-${m[1]}.woff2`;
  const buf = Buffer.from(await (await fetch(url, { headers: { "user-agent": UA } })).arrayBuffer());
  fs.writeFileSync(path.join(dir, file), buf);
  rules.push(`@font-face { font-family: "${FAM}"; src: url("fonts/${file}") format("woff2"); font-weight: ${weight}; font-style: ${style}; font-display: block; unicode-range: ${range}; }`);
  n++;
}
if (!n) { console.error("no latin files in the Google Fonts response"); process.exit(1); }
const cssFile = path.join(dir, "brand-fonts.css");
const prev = fs.existsSync(cssFile) ? fs.readFileSync(cssFile, "utf8").split("\n").filter((l) => l && !l.includes(`font-family: "${FAM}"`)) : [];
fs.writeFileSync(cssFile, [...prev, ...rules].join("\n") + "\n");
// the licence, from the Google Fonts repository
const slug = FAM.toLowerCase().replace(/[^a-z0-9]/g, "");
let lic = null;
for (const p of [`ofl/${slug}/OFL.txt`, `apache/${slug}/LICENSE.txt`, `ufl/${slug}/UFL.txt`]) {
  const r = await fetch(`https://raw.githubusercontent.com/google/fonts/main/${p}`).catch(() => null);
  if (r && r.ok) { lic = await r.text(); fs.writeFileSync(path.join(dir, "licenses", `${base}-${path.basename(p)}`), lic); break; }
}
console.log(`${FAM}: ${n} file(s) in fonts/, rules in fonts/brand-fonts.css${lic ? ", licence in fonts/licenses/" : " (licence not found: check fonts.google.com before you publish)"}`);
console.log(`next: "brand": { "font": { "display": "${FAM}" } } in scenes.json, look "brand", then node build.mjs`);
