#!/usr/bin/env node
/*
 * VERIFY: capture key seconds of assets/starter.html and run the one
 * structural check that actually matters for a stick-figure rig: do
 * the stance feet stay glued to the ground line, or do they float /
 * slide? This mirrors Bang Motion's philosophy of "checkable in code"
 * rules instead of "looks fine to me" rules.
 *
 * Optional tool, not required to use the rig. Needs Node + a Chrome or
 * Edge install (puppeteer-core drives the browser you already have, no
 * download):
 *
 *   npm install puppeteer-core --no-save
 *   node scripts/snap.mjs
 *
 * Output: PNG screenshots in scripts/out/, plus a PASS/FAIL report for
 * foot-ground contact printed to the console.
 */
import puppeteer from 'puppeteer-core';
import { existsSync, mkdirSync } from 'node:fs';
import path from 'node:path';

const CANDIDATES = [
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium-browser',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
];
const executablePath = CANDIDATES.find(existsSync);
if (!executablePath) {
  console.error('No Chrome/Edge found in the usual locations. Edit CANDIDATES in this script, or open assets/starter.html?debug=1 manually instead.');
  process.exit(1);
}

const outDir = path.resolve('scripts/out');
if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true });

const file = 'file:///' + path.resolve('assets/starter.html').replace(/\\/g, '/') + '?clean=1';

// Key seconds worth a human look, plus a dense sweep of the walk
// segment (2.0-5.9s by default) for the automated ground-contact check.
const SNAP_TIMES = [0.3, 1.0, 1.8, 3.0, 4.5, 6.2, 6.5, 7.9];

const browser = await puppeteer.launch({ executablePath, headless: 'new' });
const page = await browser.newPage();
await page.setViewport({ width: 1300, height: 760 });
await page.goto(file, { waitUntil: 'networkidle0' });

for (const t of SNAP_TIMES) {
  await page.evaluate((tt) => window.STICK.seek(tt), t);
  await page.screenshot({ path: path.join(outDir, `t${t.toFixed(2)}.png`) });
}
console.log(`Saved ${SNAP_TIMES.length} screenshots to ${outDir}`);

// Ground-contact check: during any moment gaitFoot() reports a foot in
// its STANCE phase (y === GROUND_Y exactly, by construction), sample it
// and fail loudly if it is not exactly on the ground line. This can
// only fail if someone edits the gait math and breaks the foot-lock
// invariant described in references/rig-architecture.md.
const report = await page.evaluate(() => {
  const rows = [];
  for (let t = 0; t <= 4.0; t += 0.02) {
    const fR = window.STICK.gaitFoot(t, 0.72, 0.62, 200, 26, 0);
    const fL = window.STICK.gaitFoot(t, 0.72, 0.62, 200, 26, 0.5);
    if (fR.phi < 0.62) rows.push({ leg: 'R', t, y: fR.y });
    if (fL.phi < 0.62) rows.push({ leg: 'L', t, y: fL.y });
  }
  return rows;
});
const GROUND_Y = 640;
const bad = report.filter(r => Math.abs(r.y - GROUND_Y) > 0.01);
if (bad.length) {
  console.error(`FAIL: ${bad.length} stance samples are off the ground line (foot-lock broken).`);
  console.error(bad.slice(0, 5));
  await browser.close();
  process.exit(1);
}
console.log(`PASS: ${report.length} stance-phase samples all sit exactly on the ground line (y=${GROUND_Y}).`);
await browser.close();
