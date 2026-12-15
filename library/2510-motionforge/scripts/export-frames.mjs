/* =========================================================
   Render the project to a PNG sequence, frame by frame.

   Not a screen recording: this script SETS the timeline time, waits for the
   browser to finish drawing, then captures. So no frame drops even if one frame
   takes 300 ms. Only run this when the user asks for an MP4.

   Prerequisites:
     npm i puppeteer
     python scripts/serve.py            (in the project folder, another window)

   Use:
     node scripts/export-frames.mjs
     ffmpeg -framerate 60 -i frames/f%05d.png -c:v libx264 -pix_fmt yuv420p -crf 16 out.mp4
     # looping GIF (540 wide, 24 fps, palette):
     ffmpeg -i out.mp4 -vf "fps=24,scale=540:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=192:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=4" -loop 0 out.gif

   If launch fails with "spawn Unknown system error -88" (macOS EBADMACHO), the
   Chrome in ~/.cache/puppeteer is corrupt (a blocked postinstall). Point
   puppeteer at a healthy browser instead of re-downloading:
     PUPPETEER_EXECUTABLE_PATH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" node scripts/export-frames.mjs
   Env: URL, FPS (60), OUT (frames), SCALE (1).
   ========================================================= */
import puppeteer from 'puppeteer';
import { mkdir } from 'node:fs/promises';

const URL   = process.env.URL   || 'http://127.0.0.1:5178/index.html?clean=1';
const FPS   = Number(process.env.FPS   || 60);
const OUT   = process.env.OUT   || 'frames';
const SCALE = Number(process.env.SCALE || 1);

await mkdir(OUT, { recursive: true });

const browser = await puppeteer.launch({ headless: 'new', args: ['--enable-gpu', '--use-gl=angle', '--enable-webgl', '--ignore-gpu-blocklist'] });
const page = await browser.newPage();
await page.goto(URL, { waitUntil: 'networkidle0' });
await page.waitForFunction('window.OPENER && window.OPENER.ready && (!window.OPENER.clipsReady || window.OPENER.clipsReady())', { timeout: 120000 });
await page.evaluate(() => document.fonts.ready);
const { W, H } = await page.evaluate(() => ({ W: window.OPENER.W || 1920, H: window.OPENER.H || 1080 }));
await page.setViewport({ width: W, height: H, deviceScaleFactor: SCALE });
await page.evaluate(() => { window.OPENER.tl.pause(0); });

const DURATION = await page.evaluate(() => window.OPENER.DURATION);
const total = Math.ceil(DURATION * FPS);
console.log(`${total} frames @ ${FPS} fps (${DURATION}s) -> ${OUT}/`);

for (let i = 0; i < total; i++) {
  const t = i / FPS;
  await page.evaluate(async (time) => {
    if (window.OPENER.seekFrame) await window.OPENER.seekFrame(time);   // has video clips: wait for its frame
    else (window.OPENER.seek || window.OPENER.tl.time.bind(window.OPENER.tl))(time);
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
  }, t);
  await page.screenshot({ path: `${OUT}/f${String(i).padStart(5, '0')}.png`, clip: { x: 0, y: 0, width: W, height: H }, optimizeForSpeed: true });
  if (i % FPS === 0) process.stdout.write(`\r${i}/${total}  ${t.toFixed(1)}s`);
}

console.log(`\ndone — ${total} frames in ${OUT}/`);
await browser.close();
