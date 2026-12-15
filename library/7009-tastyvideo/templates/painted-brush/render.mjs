// render.mjs - drive studio.html in headless Chrome (GPU) and write stills, contact sheets, frames or an MP4.
//
//   node render.mjs [--t=0.5] [--out=out/still.png]                          one PNG (renders twice, keeps the warm frame)
//   node render.mjs --sheet=0.5,1,2 [--cols=4] [--w=640] [--out=out/sheet.jpg] contact sheet
//   node render.mjs --frames=0:8 [--fps=24] [--workers=4] [--dir=out/anim]   JPEG frames; re-running skips finished ones
//   node render.mjs --encode [--fps=24] [--dir=out/anim] [--out=out/anim.mp4] frames -> silent MP4
// Options: --chrome=<path to chrome.exe> (or CHROME env), --scene=<name> (passed to the page as ?scene=).
import puppeteer from 'puppeteer-core';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';

const opt = {};
for (const arg of process.argv.slice(2)) {
  const m = /^--([^=]+)(?:=(.*))?$/.exec(arg);
  if (m) opt[m[1]] = m[2] ?? true;
}
const chromePath = opt.chrome || process.env.CHROME || defaultChrome();
const fps = Number(opt.fps || 24);
const frameDir = opt.dir || 'out/anim';
const frameName = i => path.join(frameDir, `f${String(i).padStart(4, '0')}.jpg`);

function defaultChrome() {
  if (process.platform === 'win32') return 'C:/Program Files/Google/Chrome/Application/chrome.exe';
  if (process.platform === 'darwin') return '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  return '/usr/bin/google-chrome';
}
const ensureDirFor = file => fs.mkdirSync(path.dirname(file), { recursive: true });
const dataUrlToBuffer = url => Buffer.from(url.split(',', 2)[1], 'base64');

// ---- encode only: no browser needed ----
if (opt.encode) {
  const out = opt.out || 'out/anim.mp4';
  ensureDirFor(out);
  const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(frameDir, 'f%04d.jpg'),
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out], { stdio: 'inherit' });
  if (r.status !== 0) { console.error('ffmpeg failed'); process.exit(r.status || 1); }
  console.log('wrote ' + out);
  process.exit(0);
}

// ---- browser ----
const chromeArgs = [
  '--allow-file-access-from-files', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--window-size=1920,1080',
  '--disable-renderer-backgrounding', '--disable-background-timer-throttling',
  ...(process.platform === 'win32' ? ['--use-angle=d3d11'] : []),
];
const browser = await puppeteer.launch({ executablePath: chromePath, headless: true, protocolTimeout: 0, args: chromeArgs });
const pageUrl = pathToFileURL(path.resolve('studio.html')).href + '?render' + (opt.scene ? '&scene=' + encodeURIComponent(opt.scene) : '');

async function newStudio(label = '') {
  const page = await browser.newPage();
  page.on('console', msg => { const k = msg.type(); if (k === 'error' || k === 'warn') console.log(`[studio${label}] ${msg.text()}`); });
  page.on('pageerror', err => console.log(`[studio${label} error] ${err.message}`));
  await page.goto(pageUrl, { waitUntil: 'networkidle0' });
  await page.waitForFunction(() => window.ready === true, { timeout: 60000 });
  return page;
}
const grab = async (page, t, type = 'image/png', quality = .92) =>
  dataUrlToBuffer(await page.evaluate((t, type, quality) => window.snapshot(t, type, quality), t, type, quality));

try {
  if (opt.frames) {
    const [from, to] = String(opt.frames).split(':').map(Number);
    const workers = Number(opt.workers || 4);
    fs.mkdirSync(frameDir, { recursive: true });
    const queue = [];
    for (let i = Math.round(from * fps); i < Math.round(to * fps); i++) {
      const f = frameName(i);
      if (!fs.existsSync(f) || fs.statSync(f).size < 1000) queue.push(i);   // missing or truncated
    }
    console.log(`${queue.length} frames to render with ${workers} worker(s)`);
    const started = Date.now(); let finished = 0;
    const worker = async id => {
      const page = await newStudio('#' + id);
      for (let i = queue.shift(); i !== undefined; i = queue.shift()) {
        const f = frameName(i), tmp = f + '.part';
        fs.writeFileSync(tmp, await grab(page, i / fps, 'image/jpeg', .95));
        fs.renameSync(tmp, f);                                              // atomic: a frame file is never half-written
        finished++;
        if (finished % 24 === 0 || queue.length === 0) {
          const sec = (Date.now() - started) / 1000;
          console.log(`${finished} done, ${queue.length} left, ${(sec * 1000 / finished).toFixed(0)} ms/frame, ${sec.toFixed(0)} s`);
        }
      }
    };
    await Promise.all(Array.from({ length: workers }, (_, id) => worker(id)));
  } else if (opt.sheet) {
    const page = await newStudio(), out = opt.out || 'out/sheet.jpg';
    const times = String(opt.sheet).split(',').map(Number);
    const { url, ms } = await page.evaluate((times, cols, w) => window.contactSheet(times, cols, w), times, Number(opt.cols || 4), Number(opt.w || 640));
    ensureDirFor(out); fs.writeFileSync(out, dataUrlToBuffer(url));
    console.log(`${out}  ms/frame: ${ms.join(' ')}`);
  } else {
    const page = await newStudio(), out = opt.out || 'out/still.png', t = Number(opt.t ?? 0.5);
    console.log('GPU:', await page.evaluate(() => window.gpuName()));
    let t0 = Date.now(); await grab(page, t);                               // first frame warms up shaders
    console.log(`cold frame ${Date.now() - t0} ms`);
    t0 = Date.now(); const png = await grab(page, t);
    ensureDirFor(out); fs.writeFileSync(out, png);
    console.log(`${out}  ${Date.now() - t0} ms/frame (warm)`);
  }
} finally {
  await browser.close();
}
