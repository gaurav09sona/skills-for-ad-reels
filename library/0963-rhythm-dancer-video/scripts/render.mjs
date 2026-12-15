// Frame-exact offline render of a stage dir (index.html + stage.json + media) to MP4 with audio.
// usage: node render.mjs STAGE_DIR OUT.mp4 [--secs N] [--fps 30] [--size 1920x1080]
// Needs ffmpeg on PATH and the `playwright` package installed next to this file: `npm i` in scripts/ (once).
// The page exposes window.__render (?render): audio via OfflineAudioContext, frames via a virtual clock,
// so output is exact regardless of machine speed.
let chromium;
try { ({chromium} = await import('playwright')); }
catch { console.error('playwright not installed: run `npm i` in ' + new URL('.', import.meta.url).pathname); process.exit(1); }
import http from 'http'; import fs from 'fs'; import path from 'path'; import os from 'os'; import {spawn} from 'child_process';

const argv = process.argv.slice(2);
const opt = (k, d) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const [ROOT, OUT] = argv.filter((x, i) => !x.startsWith('--') && !(argv[i - 1] || '').startsWith('--'));
if (!ROOT || !OUT) { console.error('usage: node render.mjs STAGE_DIR OUT.mp4 [--secs N] [--fps 30] [--size 1920x1080]'); process.exit(1); }
const FPS = +opt('--fps', 30), SECS = opt('--secs') ? +opt('--secs') : null;
const [W, H] = opt('--size', '1920x1080').split('x').map(Number);

// Prefer a browser already in the Playwright cache, whatever its revision, so npm version drift doesn't matter.
function findChrome() {
  const cache = path.join(os.homedir(), 'Library/Caches/ms-playwright');
  if (!fs.existsSync(cache)) return undefined;
  for (const d of fs.readdirSync(cache).filter(x => /^chromium-\d+$/.test(x)).sort().reverse()) {
    for (const sub of fs.readdirSync(path.join(cache, d))) {
      const p = path.join(cache, d, sub, 'Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing');
      if (fs.existsSync(p)) return p;
      const lin = path.join(cache, d, sub, 'chrome');
      if (fs.existsSync(lin)) return lin;
    }
  }
}

const TYPES = {'.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.mp4': 'video/mp4', '.webm': 'video/webm'};
const srv = http.createServer((q, r) => {
  const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  const st = fs.statSync(f), rg = q.headers.range, ty = TYPES[path.extname(f)] || 'application/octet-stream';
  if (rg) {
    const [a, b] = rg.replace('bytes=', '').split('-'); const s = +a, e = b ? +b : st.size - 1;
    r.writeHead(206, {'Content-Type': ty, 'Content-Range': `bytes ${s}-${e}/${st.size}`, 'Accept-Ranges': 'bytes', 'Content-Length': e - s + 1});
    return fs.createReadStream(f, {start: s, end: e}).pipe(r);
  }
  r.writeHead(200, {'Content-Type': ty, 'Content-Length': st.size, 'Accept-Ranges': 'bytes'}); fs.createReadStream(f).pipe(r);
}).listen(0, '127.0.0.1');
await new Promise(r => srv.on('listening', r));

const b = await chromium.launch({executablePath: findChrome(), args: ['--use-gl=angle', '--use-angle=metal', '--autoplay-policy=no-user-gesture-required']});
const p = await b.newPage({viewport: {width: W, height: H}, deviceScaleFactor: 1});
p.on('pageerror', e => console.error('pageerror', e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?render`);
await p.waitForFunction(() => window.__render);
const info = await p.evaluate(() => __render.ready());
const LOOP = await p.evaluate(() => __render.LEN);
const LEN = SECS ?? LOOP;
console.log('stage ready', JSON.stringify(info), 'loop', LOOP, 's, rendering', LEN, 's');
if (info.isVideo && Math.abs(info.dur - LOOP) > 0.05)
  console.warn(`warning: dancer video is ${info.dur}s but one music loop is ${LOOP}s; it will wrap. Join clips to the loop length.`);

const wavPath = OUT.replace(/\.mp4$/i, '') + '.tmp.wav';
fs.writeFileSync(wavPath, Buffer.from(await p.evaluate(() => __render.audio()), 'base64'));
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-i', wavPath,
  '-t', String(LEN), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
  '-af', 'volume=-3dB,alimiter=limit=0.7:level=false', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT], {stdio: ['pipe', 'inherit', 'inherit']});
const N = Math.round(LEN * FPS), t0 = Date.now();
for (let i = 0; i < N; i++) {
  await p.evaluate(t => __render.frame(t), i / FPS);
  const buf = await p.screenshot({type: 'jpeg', quality: 92});
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (i % 300 === 0) console.log(`frame ${i}/${N}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
ff.stdin.end(); await new Promise(r => ff.on('close', r)); fs.unlinkSync(wavPath);
await b.close(); srv.close();
console.log('done', OUT, ((Date.now() - t0) / 1000).toFixed(0) + 's');
