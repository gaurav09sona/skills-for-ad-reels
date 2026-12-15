/* =========================================================
   VISUAL VERIFICATION: screenshot a few key seconds, not a full render.

   An AI cannot watch a video — it can only SEE frames. This script freezes the
   timeline at the requested seconds (OPENER.seek), waits for the browser to
   finish drawing, then captures. 6-20 frames are enough to judge one project;
   do NOT render every frame just to check (that is export-frames.mjs, and only
   when the user asks for an MP4).

   Prerequisite (optional — without Node, verify manually via ?debug=1):
     npm i puppeteer

   Use (from the project folder, no server; the file opens via file://):
     node <path>/snap.mjs shots 1 3.5 8 12
     URL="file:///abs/path/index.html?clean=1" node <path>/snap.mjs shots 1 3.5 8
   Result: shots/t1_00.png, ... — assemble a contact sheet and JUDGE with your
   eyes: text clipped? overlapping? text before the camera settles? still slides?

   The page must expose window.OPENER = { W, H, ready, seek(t) } — the MotionForge
   starter does. ?clean=1 holds autoplay & the panel.
   ========================================================= */
import puppeteer from 'puppeteer';
import { pathToFileURL } from 'node:url';
import { mkdir } from 'node:fs/promises';

const [outDir, ...times] = process.argv.slice(2);
if (!outDir || !times.length) { console.log('use: node snap.mjs <out-folder> <second> [<second> ...]'); process.exit(1); }
const URL = process.env.URL || pathToFileURL(process.cwd()).href + '/index.html?clean=1';
await mkdir(outDir, { recursive: true });
const browser = await puppeteer.launch({ headless: 'new', args: ['--enable-gpu', '--use-gl=angle', '--enable-webgl', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
const page = await browser.newPage();
page.on('pageerror', e => console.log('PAGEERROR', e.message));
await page.goto(URL, { waitUntil: 'networkidle0' });
await page.waitForFunction('window.OPENER && window.OPENER.ready && (!window.OPENER.clipsReady || window.OPENER.clipsReady())', { timeout: 60000 });
const { W, H } = await page.evaluate(() => ({ W: window.OPENER.W || 1920, H: window.OPENER.H || 1080 }));
await page.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
for (const ts of times) {
  const t = Number(ts);
  await page.evaluate(async (time) => {
    if (window.OPENER.seekFrame) { await window.OPENER.seekFrame(time); window.OPENER.seek(time); }   // has video clips
    else {
      window.OPENER.seek(time);
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      window.OPENER.seek(time);   // twice: GSAP writes styles, then the render loop draws
    }
  }, t);
  await page.screenshot({ path: `${outDir}/t${t.toFixed(2).replace('.', '_')}.png`, clip: { x: 0, y: 0, width: W, height: H } });
  process.stdout.write(`${t} `);
}
await browser.close(); console.log('\ndone');
