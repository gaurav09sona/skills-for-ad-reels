// render.mjs — one tool for every look at the film.
//   node tools/render.mjs --sheet [--from 0 --to 5 --step 0.2 --cols 6 --scale 0.2]   contact sheet (review tool)
//   node tools/render.mjs --strip 4.6 [--span 0.8]                                     every frame around a cut
//   node tools/render.mjs --still 3.2                                                  one full-res frame
//   node tools/render.mjs --scale 0.5 --out out/preview.mp4                            fast preview with sound
//   node tools/render.mjs --out out/final.mp4                                          final render
//   node tools/render.mjs --serve                                                      scrub it live in a browser
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { chromium } from 'playwright-core';

const root = process.cwd();
const A = process.argv.slice(2);
const has = k => A.includes('--' + k);
const arg = (k, d) => { const i = A.indexOf('--' + k); return i >= 0 && A[i + 1] !== undefined && !A[i + 1].startsWith('--') ? A[i + 1] : d; };
const num = (k, d) => Number(arg(k, d));

const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.wav': 'audio/wav', '.mp3': 'audio/mpeg', '.mp4': 'video/mp4', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.otf': 'font/otf', '.glb': 'model/gltf-binary' };
const server = http.createServer((req, res) => {
  const p = path.normalize(path.join(root, decodeURIComponent(req.url.split('?')[0])));
  if (!p.startsWith(root)) { res.writeHead(403); return res.end(); }
  const f = fs.existsSync(p) && fs.statSync(p).isDirectory() ? path.join(p, 'index.html') : p;
  fs.readFile(f, (e, buf) => {
    if (e) { res.writeHead(404); return res.end('not found'); }
    res.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); res.end(buf);
  });
});
const port = await new Promise(r => server.listen(has('serve') ? num('port', 5177) : 0, '127.0.0.1', () => r(server.address().port)));
const base = `http://127.0.0.1:${port}`;
if (has('serve')) { console.log(`scrub the film at ${base}/index.html   (ctrl+c to stop)`); await new Promise(() => {}); }

async function launch() {
  const args = ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-background-timer-throttling'];
  for (const channel of ['chrome', 'msedge', undefined]) {
    try { return await chromium.launch({ channel, headless: true, args }); } catch (e) { /* try next */ }
  }
  throw new Error('No Chrome/Edge found. Install Chrome, or run: npx playwright install chromium');
}
const browser = await launch();
const page = await browser.newPage({ viewport: { width: 800, height: 450 } });
const errors = [];
page.on('pageerror', e => errors.push(String(e.stack || e)));
page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
await page.goto(`${base}/index.html?render=1`);
try { await page.waitForFunction('window.__ready === true', null, { timeout: 30000 }); }
catch (e) { console.error('film failed to load:\n' + errors.join('\n')); await browser.close(); process.exit(1); }
const info = await page.evaluate(() => window.__film.info);
const grab = async (t, o) => Buffer.from((await page.evaluate(([t, o]) => window.__film.jpeg(t, o), [t, o])).split(',')[1], 'base64');
const done = async code => { await browser.close(); server.close(); if (errors.length) console.error('page errors:\n' + [...new Set(errors)].join('\n')); process.exit(code); };
fs.mkdirSync(path.join(root, 'out'), { recursive: true });

function ffmpeg(args, input) {
  return new Promise((res, rej) => {
    const p = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { stdio: ['pipe', 'inherit', 'inherit'] });
    p.on('close', c => (c === 0 ? res() : rej(new Error('ffmpeg exit ' + c))));
    if (input) input(p.stdin); else p.stdin.end();
  });
}
const write = (stream, buf) => new Promise(r => (stream.write(buf) ? r() : stream.once('drain', r)));

// ---- contact sheet / strip ----
if (has('sheet') || has('strip')) {
  let from, to, step, cols = num('cols', 6), scale = num('scale', 0.2);
  if (has('strip')) { const c = num('strip'), span = num('span', 0.8); from = Math.max(0, c - span / 2); to = c + span / 2; step = 1 / info.fps; cols = num('cols', 6); }
  else { from = num('from', 0); to = Math.min(num('to', info.duration), info.duration); step = num('step', 0.25); }
  const times = []; for (let t = from; t < to - 1e-6; t += step) times.push(t);
  const rows = Math.ceil(times.length / cols);
  const out = arg('out', `out/${has('strip') ? 'strip' : 'sheet'}_${from.toFixed(1)}-${to.toFixed(1)}.jpg`);
  await ffmpeg(['-f', 'image2pipe', '-c:v', 'mjpeg', '-i', '-', '-vf', `tile=${cols}x${rows}:padding=4:color=black`, '-frames:v', '1', '-q:v', '3', out],
    async stdin => { for (const t of times) await write(stdin, await grab(t, { scale, stamp: true, q: 0.9 })); stdin.end(); });
  console.log(`${out}  (${times.length} frames, ${from.toFixed(2)}s to ${to.toFixed(2)}s, every ${step.toFixed(3)}s)`);
  await done(0);
}

// ---- many stills in one browser session (storyboards): --stills 1.2,5,9.8 [--scale 0.4] [--dir out/sb] ----
if (has('stills')) {
  const dir = arg('dir', 'out/sb'); fs.mkdirSync(path.join(root, dir), { recursive: true });
  for (const t of String(arg('stills')).split(',').map(Number)) {
    const out = path.join(dir, `still_${t.toFixed(2).padStart(7, '0')}.jpg`);
    fs.writeFileSync(out, await grab(t, { scale: num('scale', 0.4), q: 0.92 })); console.log(out);
  }
  await done(0);
}

// ---- single still ----
if (has('still')) {
  const t = num('still'), out = arg('out', `out/still_${t.toFixed(2)}.jpg`);
  fs.writeFileSync(out, await grab(t, { scale: num('scale', 1), q: 0.95 })); console.log(out); await done(0);
}

// ---- video ----
const from = num('from', 0), to = Math.min(num('to', info.duration), info.duration);
const fps = num('fps', info.fps), scale = num('scale', 1), out = arg('out', 'out/final.mp4');
const n = Math.round((to - from) * fps), silent = path.join(root, 'out', '_video.mp4');
const t0 = Date.now();
await ffmpeg(['-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(fps), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', scale < 1 ? '22' : '16', '-preset', 'medium', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', silent],
  async stdin => {
    for (let i = 0; i < n; i++) {
      await write(stdin, await grab(from + i / fps, { scale, q: 0.95 }));
      if (i % 30 === 0) process.stdout.write(`\rframe ${i}/${n}`);
    }
    stdin.end();
  });
console.log(`\rrendered ${n} frames in ${((Date.now() - t0) / 1000).toFixed(1)}s`);

// ---- sound: voiceover + every cue the film declares, mixed to -14 LUFS ----
let audio = null;
if (!has('no-audio')) {
  const cues = await page.evaluate(() => window.__film.cues());
  fs.writeFileSync(path.join(root, 'out', 'cues.json'), JSON.stringify(cues, null, 1));
  // One input per distinct file (asplit for repeats), filter graph written to a script file, so a film
  // with hundreds of cues stays under the Windows command-line limit.
  const uses = [];                                     // { file, delay, gain }
  const vo = ['assets/vo.mp3', 'assets/vo.wav'].find(f => fs.existsSync(path.join(root, f)));
  if (vo) uses.push({ file: vo, delay: 0, gain: 1.0 });
  const music = ['assets/music.mp3', 'assets/music.wav'].find(f => fs.existsSync(path.join(root, f)));
  if (music) uses.push({ file: music, delay: 0, gain: 0.16 });
  const missing = new Set();
  for (const c of cues) { const f = [`assets/sfx/${c.name}.wav`, `assets/sfx/${c.name}.mp3`].find(x => fs.existsSync(path.join(root, x))); if (f) uses.push({ file: f, delay: c.t, gain: c.gain }); else missing.add(c.name); }
  if (missing.size) console.warn('missing sfx (run: python tools/sfx.py):', [...missing].join(', '));
  if (uses.length) {
    audio = path.join(root, 'out', 'audio.wav');
    const files = [...new Set(uses.map(u => u.file))], ins = [], filters = [], labels = [];
    files.forEach((f, i) => {
      ins.push('-i', f); const mine = uses.filter(u => u.file === f);
      const outs = mine.map((_, k) => `[s${i}_${k}]`);
      filters.push(`[${i}:a]aresample=48000,aformat=channel_layouts=stereo${mine.length > 1 ? `,asplit=${mine.length}` : ''}${outs.join('')}`);
      mine.forEach((u, k) => { filters.push(`[s${i}_${k}]adelay=${Math.round(u.delay * 1000)}:all=1,volume=${u.gain}[m${i}_${k}]`); labels.push(`[m${i}_${k}]`); });
    });
    filters.push(`${labels.join('')}amix=inputs=${labels.length}:normalize=0:duration=longest,apad,atrim=0:${info.duration},loudnorm=I=-14:TP=-1.5:LRA=11[m]`);
    const script = path.join(root, 'out', 'mix_graph.txt'); fs.writeFileSync(script, filters.join(';\n'));
    await ffmpeg([...ins, '-filter_complex_script', script, '-map', '[m]', '-ar', '48000', audio]);
  }
}
if (audio) await ffmpeg(['-i', silent, '-ss', String(from), '-i', audio, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out]);
else fs.copyFileSync(silent, out);
fs.rmSync(silent, { force: true });
const pr = spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration:stream=codec_name,width,height', '-of', 'csv=p=0', out], { encoding: 'utf8' });
console.log(out, '\n' + pr.stdout.trim());
await done(0);
