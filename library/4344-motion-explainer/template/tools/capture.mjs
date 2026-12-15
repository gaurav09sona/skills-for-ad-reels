#!/usr/bin/env node
// capture.mjs: real screenshots of a website for the screen scenes, desktop and phone, with measured targets.
//
//   node tools/capture.mjs https://example.com                 hero + up to 4 sections, desktop and phone
//   node tools/capture.mjs https://example.com --sections 6    more sections
//   node tools/capture.mjs https://example.com --only phone    one device (desktop | phone)
//   node tools/capture.mjs https://example.com --hide ".chat-widget,#promo"   hide extra overlays (CSS selectors)
//
// Writes captures/desktop/*.png (1440 x 900 at 2x), captures/phone/*.png (390 x 844 at 3x) and captures/shots.json
// (run it again on another page of the site and its shots are added):
//   { url, desktop: { viewport: { w, h, scale }, shots: { hero: { file, scrollY, heading, targets: { key: { x, y, w, h, text } } } } }, phone: {...} }
// Targets are CSS px inside the viewport of that shot: headings (h1, h2-1...), calls to action (cta-1...), images
// (img-1...). A screen scene in scenes.json names a shot and a target: { "shot": "hero", "zoom": "cta-1", "highlight": "cta-1" }.
//
// Needs puppeteer-core (npm install, once per project) and the Chrome that HyperFrames already uses for rendering
// (found with `npx hyperframes browser path`, or set CHROME=/path/to/chrome). Cookie and consent banners are hidden,
// never accepted. It never fills in or submits a form.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { launch } from "./chrome.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const argv = process.argv.slice(2);
const opt = (f, d) => { const i = argv.indexOf(f); return i >= 0 && i + 1 < argv.length ? argv[i + 1] : d; };
const URL0 = argv.find((a) => /^https?:\/\//.test(a));
if (!URL0) { console.error("usage: node tools/capture.mjs <https://url> [--sections 4] [--only desktop|phone] [--hide selectors] [--out captures]"); process.exit(2); }
const OUT = path.resolve(ROOT, opt("--out", "captures"));
const NSEC = +opt("--sections", 4);
const ONLY = opt("--only", null);
const HIDE = opt("--hide", "");
const DEVICES = {
  desktop: { w: 1440, h: 900, scale: 2, mobile: false, ua: null },
  phone: { w: 390, h: 844, scale: 3, mobile: true, ua: "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 Mobile/15E148 Safari/604.1" },
};
const CONSENT = ["[id*=cookie i]", "[class*=cookie i]", "[id*=consent i]", "[class*=consent i]", "[id*=gdpr i]", "[class*=gdpr i]", "#onetrust-banner-sdk", "#onetrust-consent-sdk",
  ".cc-window", ".cky-consent-container", "#CybotCookiebotDialog", "[aria-label*=cookie i]", "[class*=intercom]", "#hubspot-messages-iframe-container", "iframe[title*=chat i]"];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// a short file name from a heading: whole words, at most 28 characters
const slug = (s) => { const w = String(s).toLowerCase().replace(/[^a-z0-9]+/g, " ").trim().split(" "); let o = ""; for (const x of w) { if ((o + "-" + x).length > 28 && o) break; o = o ? o + "-" + x : x; } return o.slice(0, 28) || "section"; };

let browser;
try { browser = await launch(); } catch (e) { console.error(e.message); process.exit(1); }
const result = fs.existsSync(path.join(OUT, "shots.json")) ? JSON.parse(fs.readFileSync(path.join(OUT, "shots.json"), "utf8")) : {};
result.url = URL0;
const problems = [];
for (const [dev, D] of Object.entries(DEVICES)) {
  if (ONLY && ONLY !== dev) continue;
  const page = await browser.newPage();
  if (D.ua) await page.setUserAgent(D.ua);
  await page.setViewport({ width: D.w, height: D.h, deviceScaleFactor: D.scale, isMobile: D.mobile, hasTouch: D.mobile });
  await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: "reduce" }]);
  try { await page.goto(URL0, { waitUntil: "networkidle2", timeout: 90000 }); }
  catch (e) { problems.push(`${dev}: the page did not settle (${e.message.split("\n")[0]}); capturing what loaded`); }
  await sleep(1200);
  const css = `${CONSENT.join(",")}${HIDE ? "," + HIDE : ""}{display:none!important} *{caret-color:transparent!important} html{scroll-behavior:auto!important}`;
  await page.addStyleTag({ content: css }).catch(() => {});
  // walk the page once so lazy images and scroll reveals load, then back to the top
  const total = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < total; y += Math.round(D.h * 0.8)) { await page.evaluate((y) => window.scrollTo(0, y), y); await sleep(160); }
  await page.evaluate(() => window.scrollTo(0, 0)); await sleep(700);
  await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].filter((i) => !i.complete).map((i) => new Promise((r) => { i.onload = i.onerror = r; setTimeout(r, 3000); }))); });
  // stops: the top, then section headings far enough apart to be different screens
  const stops = await page.evaluate((n, vh) => {
    const out = [{ name: "hero", y: 0, heading: (document.querySelector("h1") || {}).innerText || "" }];
    const hs = [...document.querySelectorAll("h1, h2")].filter((e) => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 40 && r.height > 12 && s.visibility !== "hidden" && s.display !== "none"; });
    let last = 0;
    for (const h of hs) {
      const y = Math.max(0, Math.round(h.getBoundingClientRect().top + window.scrollY - vh * 0.14));
      if (y - last < vh * 0.7) continue;
      out.push({ name: h.innerText.trim(), y, heading: h.innerText.trim() });
      last = y;
      if (out.length > n) break;
    }
    return out;
  }, NSEC, D.h);
  const shots = {};
  const used = new Set();
  for (let k = 0; k < stops.length; k++) {
    const st = stops[k];
    let name = k === 0 ? "hero" : slug(st.name);
    while (used.has(name)) name += "-2";
    used.add(name);
    await page.evaluate((y) => window.scrollTo(0, y), st.y); await sleep(650);
    const file = path.join(OUT, dev, `${name}.png`);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    await page.screenshot({ path: file });
    const sy = await page.evaluate(() => window.scrollY);
    // measure what the film can point at: headings, calls to action, large images (all inside the viewport)
    const targets = await page.evaluate(() => {
      const vw = innerWidth, vh = innerHeight, out = {};
      const R = (e) => { const r = e.getBoundingClientRect(); return { x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1) }; };
      const inView = (r) => r.w > 4 && r.h > 4 && r.x >= -1 && r.y >= -1 && r.x + r.w <= vw + 1 && r.y + r.h <= vh + 1;
      const vis = (e) => { const s = getComputedStyle(e); return s.visibility !== "hidden" && s.display !== "none" && +s.opacity > 0.05; };
      let n = 0;
      for (const e of document.querySelectorAll("h1, h2, h3")) {
        const r = R(e); if (!inView(r) || !vis(e)) continue;
        const key = e.tagName === "H1" ? "h1" : e.tagName.toLowerCase() + "-" + ++n;
        if (!out[key]) out[key] = Object.assign(r, { text: e.innerText.trim().replace(/\s+/g, " ").slice(0, 80) });
      }
      let c = 0;
      for (const e of document.querySelectorAll("a, button, [role=button]")) {
        const t = (e.innerText || "").trim().replace(/\s+/g, " ");
        if (!t || t.length > 40) continue;
        const r = R(e), s = getComputedStyle(e);
        if (!inView(r) || !vis(e) || r.h < 24 || r.w < 60) continue;
        const filled = s.backgroundColor && !/rgba\(0, 0, 0, 0\)|transparent/.test(s.backgroundColor);
        const bordered = parseFloat(s.borderTopWidth) > 0 && s.borderTopStyle !== "none";
        if (!filled && !bordered) continue;
        out["cta-" + ++c] = Object.assign(r, { text: t });
        if (c >= 6) break;
      }
      let m = 0;
      for (const e of document.querySelectorAll("img, video, picture, canvas")) {
        const r = R(e); if (!vis(e) || r.w < vw * 0.25 || r.h < 80) continue;
        const cr = { x: Math.max(0, r.x), y: Math.max(0, r.y), w: Math.min(vw, r.x + r.w) - Math.max(0, r.x), h: Math.min(vh, r.y + r.h) - Math.max(0, r.y) };
        if (cr.w < 60 || cr.h < 60) continue;
        out["img-" + ++m] = Object.assign({ x: +cr.x.toFixed(1), y: +cr.y.toFixed(1), w: +cr.w.toFixed(1), h: +cr.h.toFixed(1) }, { text: (e.getAttribute("alt") || "").slice(0, 60) });
        if (m >= 4) break;
      }
      return out;
    });
    shots[name] = { file: path.relative(ROOT, file).split(path.sep).join("/"), url: URL0, scrollY: sy, heading: st.heading.slice(0, 80), targets };
    console.log(`${dev.padEnd(7)} ${name.padEnd(30)} scrollY ${String(sy).padStart(5)}  ${Object.keys(targets).join(" ") || "(no targets)"}`);
  }
  // a second page of the same site adds its shots (same names are replaced)
  result[dev] = { viewport: { w: D.w, h: D.h, scale: D.scale }, shots: Object.assign({}, (result[dev] || {}).shots, shots) };
  await page.close();
}
await browser.close();
fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, "shots.json"), JSON.stringify(result, null, 1));
console.log(`wrote ${path.relative(process.cwd(), path.join(OUT, "shots.json"))}. Read the PNGs before you script a screen scene.`);
if (problems.length) { console.log(problems.join("\n")); }
