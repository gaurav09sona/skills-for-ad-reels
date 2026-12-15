#!/usr/bin/env node
/*
 * screenshot.js — render an embed/diagram locally and capture it at several
 * timestamps, so you can verify draw-on, flowing pulses, and any state-cycling
 * (selection) all land. The sandbox cannot reach the live webflow.io site, so
 * this local render of the IDENTICAL block is how you verify before pushing.
 *
 * Usage:
 *   node screenshot.js <file.html|file.min.txt> [outPrefix] [t1,t2,t3...ms]
 *
 * - If given a full .html it loads it directly.
 * - If given a bare embed fragment (.txt/.src.html starting with <div>), it is
 *   wrapped in a minimal light page first.
 * - Default capture times: 1500,3500,5500 ms (covers 1–2 selection cycles).
 *
 * Chromium is preinstalled at /opt/pw-browsers; Playwright finds it.
 */
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const inPath = process.argv[2];
if (!inPath) { console.error('usage: node screenshot.js <file> [outPrefix] [t1,t2,...ms]'); process.exit(1); }
const outPrefix = process.argv[3] || path.join(path.dirname(inPath), 'shot');
const times = (process.argv[4] ? process.argv[4].split(',').map(Number) : [1500, 3500, 5500]);

let content = fs.readFileSync(inPath, 'utf8').trim();
const isFullDoc = /<!doctype|<html/i.test(content);
if (!isFullDoc) {
  content = '<!DOCTYPE html><html><head><meta charset="utf-8">' +
    '<style>body{margin:0;background:#EEF0F6;padding:30px;font-family:sans-serif}</style>' +
    '</head><body>' + content + '</body></html>';
}
const tmp = path.join(path.dirname(inPath), '.sig_render.html');
fs.writeFileSync(tmp, content);

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 620 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(tmp));
  let last = 0;
  for (const t of times) {
    await p.waitForTimeout(Math.max(0, t - last));
    last = t;
    const out = outPrefix + '-' + t + 'ms.png';
    await p.screenshot({ path: out });
    console.log('captured ' + out);
  }
  await b.close();
  fs.unlinkSync(tmp);
})();
