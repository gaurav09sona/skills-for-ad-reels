#!/usr/bin/env node
// brand.mjs: turn a `npx hyperframes capture` folder into brand.json, a short brief you can check by eye.
//
//   npx hyperframes capture https://example.com -o capture --skip-vision
//   node tools/brand.mjs                    reads ./capture, writes ./brand.json and prints a summary
//   node tools/brand.mjs other-capture      a capture folder somewhere else
//
// brand.json holds: name, url, description; colours with a suggested role each (bg, ink, accent, accent2, alarm) and
// every colour the page uses with how it is used; fonts (display, body, mono) and whether each one is on Google Fonts
// (open-licensed, so tools/fetch-font.mjs can fetch it for the Brand look); logo candidates; and the site's own words:
// the h1, section headings, calls to action and every sentence with a number in it ("claims"). Every word in the film
// must come from this file or from the capture's visible text. Nothing here is invented: when a role is a guess, the
// file says so, and you (or the user) decide.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CAP = path.resolve(ROOT, process.argv[2] || "capture");
const tokF = path.join(CAP, "extracted", "tokens.json");
if (!fs.existsSync(tokF)) { console.error(`no ${path.relative(ROOT, tokF)}: run  npx hyperframes capture <url> -o capture --skip-vision  first`); process.exit(1); }
const tok = JSON.parse(fs.readFileSync(tokF, "utf8"));
const text = fs.existsSync(path.join(CAP, "extracted", "visible-text.txt")) ? fs.readFileSync(path.join(CAP, "extracted", "visible-text.txt"), "utf8") : "";
const shots = fs.existsSync(path.join(ROOT, "captures", "shots.json")) ? JSON.parse(fs.readFileSync(path.join(ROOT, "captures", "shots.json"), "utf8")) : null;

const hx = (c) => { let s = c.replace("#", ""); if (s.length === 3) s = s.split("").map((x) => x + x).join(""); return [0, 2, 4].map((i) => parseInt(s.slice(i, i + 2), 16)); };
const lum = (c) => { const v = hx(c).map((x) => x / 255).map((x) => (x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4)); return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
function hsv(c) { const [r, g, b] = hx(c).map((x) => x / 255), mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0; if (d) h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4; return { h: (h * 60 + 360) % 360, s: mx ? d / mx : 0, v: mx }; }

// ---- colours: area decides the background, text count the ink, saturated interactive colours the accents
const stats = (tok.colorStats || []).filter((c) => /^#[0-9A-F]{6}$/i.test(c.hex));
const all = stats.length ? stats : (tok.colors || []).map((hex, i) => ({ hex, count: 100 - i, bgCount: 0, textCount: 0, maxArea: 0, interactiveBg: 0 }));
const byArea = [...all].sort((a, b) => (b.maxArea || 0) - (a.maxArea || 0));
const bg = (byArea[0] || { hex: "#FFFFFF" }).hex.toUpperCase();
const inks = [...all].filter((c) => contrast(c.hex, bg) >= 4.5).sort((a, b) => (b.textCount || 0) - (a.textCount || 0));
const ink = (inks[0] || { hex: lum(bg) > 0.4 ? "#000000" : "#FFFFFF" }).hex.toUpperCase();
const vivid = all.filter((c) => { const q = hsv(c.hex); return q.s > 0.35 && q.v > 0.25 && c.hex.toUpperCase() !== bg && c.hex.toUpperCase() !== ink; });
const isRed = (c) => { const q = hsv(c.hex); return (q.h < 16 || q.h > 340) && q.s > 0.5; };
const score = (c) => (c.interactiveBg || 0) * 4 + (c.bgCount || 0) * 2 + (c.count || 0) * 0.2;
const accents = vivid.filter((c) => !isRed(c)).sort((a, b) => score(b) - score(a));
const reds = vivid.filter(isRed).sort((a, b) => score(b) - score(a));
const accent = (accents[0] || reds[0] || { hex: "#2232F5" }).hex.toUpperCase();
const accent2 = (accents[1] || { hex: null }).hex;
const alarm = (reds[0] || { hex: "#E3261B" }).hex.toUpperCase();
const defaults = [!accents[0] && !reds[0] ? "accent" : null, reds[0] ? null : "alarm"].filter(Boolean);

// ---- fonts: the CSS variables first, then the families the page loaded
const cssv = tok.cssVariables || {};
const firstFamily = (v) => (v ? String(v).split(",")[0].replace(/['"]/g, "").trim() : null);
const families = (tok.fonts || []).map((f) => f.family).filter((f) => !/^(arial|helvetica|system-ui|sans-serif|serif|monospace|times)/i.test(f));
const display = firstFamily(cssv["--font-display"] || cssv["--font-heading"] || cssv["--font-head"]) || families[0] || null;
const body = firstFamily(cssv["--font-body"] || cssv["--font-sans"] || cssv["--font-text"]) || families.find((f) => f !== display) || null;
const mono = firstFamily(cssv["--font-mono"] || cssv["--font-code"]) || families.find((f) => /mono|code/i.test(f)) || null;
async function onGoogle(fam) {
  if (!fam) return false;
  try { const r = await fetch(`https://fonts.googleapis.com/css2?family=${encodeURIComponent(fam).replace(/%20/g, "+")}`, { headers: { "user-agent": "Mozilla/5.0 Chrome/140" } }); return r.ok; }
  catch (e) { return null; }
}
const google = {};
for (const f of [display, body, mono]) if (f && !(f in google)) google[f] = await onGoogle(f);

// ---- logo candidates: SVGs flagged as logos, then icons and the social image
const assetDir = path.join(CAP, "assets");
const listFiles = (d) => (fs.existsSync(d) ? fs.readdirSync(d).map((f) => path.join(d, f)) : []);
const svgs = listFiles(path.join(assetDir, "svgs")).filter((f) => f.endsWith(".svg"));
const icons = listFiles(assetDir).filter((f) => /(logo|icon|favicon|apple-touch)/i.test(path.basename(f)) && /\.(svg|png|webp|jpg)$/i.test(f));
// ranked: files named logo, SVGs the capture flagged as a logo, the touch icon (a square mark, 180px), the favicon,
// other icons, then any SVG (often UI icons: check them on assets/svgs/contact-sheet.jpg)
const rank = (f) => { const b = path.basename(f).toLowerCase(); return /logo/.test(b) ? 0 : /apple-touch/.test(b) ? 2 : /favicon/.test(b) ? 3 : /icon/.test(b) ? 4 : 5; };
const flagged = (tok.svgs || []).filter((s) => s.isLogo && s.file).map((s) => path.join(CAP, s.file));
const logos = [...new Set([...flagged, ...icons.sort((a, b) => rank(a) - rank(b)), ...svgs])].map((f) => (path.isAbsolute(f) ? path.relative(ROOT, f) : f));

// ---- the site's own words
const lines = text.split(/\r?\n/).map((l) => l.trim()).filter(Boolean);
const clean = (l) => l.replace(/^\[[a-z0-9]+\]\s*/i, "").trim();
const h1 = (tok.headings || []).filter((h) => h.level === 1).map((h) => h.text)[0] || lines.filter((l) => l.startsWith("[h1]")).map(clean)[0] || tok.title || "";
const h2 = [...new Set((tok.headings || []).filter((h) => h.level === 2).map((h) => h.text))].slice(0, 12);
const ctas = [...new Set((tok.ctas || []).map((c) => (c.text || "").trim()).filter((t) => t && t.length <= 40))].slice(0, 10);
const sentences = [...new Set(lines.map(clean).filter((l) => l.length > 3))];
const claims = [...new Set([tok.description || "", ...sentences].flatMap((l) => l.split(/(?<=[.!?])\s+/)).map((s) => s.trim())
  .filter((s) => /\d/.test(s) && s.length >= 3 && s.length <= 160))].slice(0, 24);
let host = "";
try { host = new URL(shots?.url || tok.url || tok.ogImage || "https://example.com").hostname.replace(/^www\./, ""); } catch (e) {}
const name = String(tok.title || host).split(/\s[|·\-:]\s|\s[|·]\s?/)[0].trim();

const out = {
  name, url: host, title: tok.title || "", description: tok.description || "",
  colors: { bg, ink, accent, accent2: accent2 ? accent2.toUpperCase() : null, alarm,
    defaults, note: "Roles are a best guess from how much area, text and interactive use each colour has; a role listed in defaults is not on the site (a neutral stand-in). Check them against the screenshots.",
    all: all.slice(0, 16).map((c) => ({ hex: c.hex.toUpperCase(), text: c.textCount || 0, background: c.bgCount || 0, buttons: c.interactiveBg || 0, maxArea: c.maxArea || 0 })) },
  fonts: { display, body, mono, googleFonts: google,
    note: "A family on Google Fonts is open-licensed: node tools/fetch-font.mjs \"<Family>\" fetches it for the Brand look. Anything else: keep the look's own fonts." },
  logo: { candidates: logos.slice(0, 10), note: "Pick one, copy it to assets/brand/logo.svg (or .png) and set brand.logo in scenes.json. Never draw a logo you do not have." },
  copy: { h1, h2, ctas, claims, note: "Every word and number in the film comes from here or from capture/extracted/visible-text.txt. Never invent a stat, price or testimonial." },
};
fs.writeFileSync(path.join(ROOT, "brand.json"), JSON.stringify(out, null, 1));
console.log(`brand.json  ${out.name}  (${out.url})`);
console.log(`colours     bg ${bg}  ink ${ink}  accent ${accent}${accent2 ? "  accent2 " + accent2.toUpperCase() : ""}  alarm ${alarm}${defaults.length ? "  (not on the site: " + defaults.join(", ") + ")" : ""}`);
console.log(`fonts       display ${display || "?"}${display ? (google[display] ? " (Google Fonts)" : google[display] === false ? " (not on Google Fonts)" : "") : ""}  body ${body || "?"}  mono ${mono || "?"}`);
console.log(`logo        ${logos.length ? logos.slice(0, 3).join(", ") : "none found"}`);
console.log(`h1          ${h1}`);
console.log(`ctas        ${ctas.join(" | ")}`);
console.log(`claims      ${claims.length} sentence(s) with numbers: read them in brand.json before you use one`);
