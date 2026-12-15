// Render a reel frame by frame (headless Chrome + DevTools, no npm dependencies) and add the mixed audio.
// usage: node --experimental-websocket render.mjs REEL OUT.mp4 [--project .] [--port 5600] [--workers 4]
//        node --experimental-websocket render.mjs REEL --stills DIR --at 0.5,3,12   (check frames as JPEGs)
//        node --experimental-websocket render.mjs REEL --sheet DIR [--fps 2]        (whole reel as numbered stills, for a contact sheet)
// The page opens as http://127.0.0.1:PORT/REEL/?still; every frame is window.__scene.render(t) + __sceneReady().
// Serve the PROJECT folder (serve.py) so REEL/ and shared/ resolve. Output: H.264 High 1080×1920, 30 fps, BT.709 tv range,
// AAC 320k — what Instagram Reels, TikTok and YouTube Shorts expect.
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, rmSync, existsSync, mkdirSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : d; };
const REEL = args[0], OUT = args[1] && !args[1].startsWith('--') ? resolve(args[1]) : null;
const PROJECT = resolve(opt('project', '.'));
const HERE = dirname(fileURLToPath(import.meta.url));
const FPS = 30, W = +opt('workers', 4), WORKER = opt('worker', null), PORT = opt('port', '5600');
const STILLS = opt('stills', null), AT = opt('at', ''), SHEET = opt('sheet', null);
const URL0 = `http://127.0.0.1:${PORT}/${REEL}/?still`;
const CHROME = process.env.CHROME || (process.platform === 'darwin' ? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' : 'google-chrome');
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function openPage() {
  const prof = mkdtempSync(join(tmpdir(), 'reel-render-'));
  const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--window-size=1080,1920',
    '--hide-scrollbars', '--mute-audio', '--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', 'about:blank'], { stdio: 'ignore' });
  process.on('exit', () => { try { chrome.kill('SIGKILL'); } catch (e) {} try { rmSync(prof, { recursive: true, force: true }); } catch (e) {} });
  let list = null, port = null;
  for (let i = 0; i < 200 && !list; i++) {
    await sleep(100);
    if (!port) { try { port = +readFileSync(join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch (e) {} }
    if (port) { try { list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json(); } catch (e) {} }
  }
  const ws = new WebSocket(list.find((t) => t.type === 'page').webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r, { once: true }));
  let seq = 0; const waiting = new Map(), listeners = [];
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && waiting.has(m.id)) { const { res, rej } = waiting.get(m.id); waiting.delete(m.id); m.error ? rej(new Error(m.error.message)) : res(m.result); }
    else if (m.method) listeners.forEach((f) => f(m));
  });
  const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; waiting.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
  const evaluate = async (expression) => {
    const r = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  await send('Page.enable'); await send('Runtime.enable');
  await send('Emulation.setDeviceMetricsOverride', { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
  const loaded = new Promise((r) => listeners.push((m) => { if (m.method === 'Page.loadEventFired') r(); }));
  await send('Page.navigate', { url: URL0 });
  await loaded;
  for (let i = 0; i < 300; i++) { if (await evaluate('!!(window.__scene && window.__sceneReady)')) break; await sleep(100); }
  await evaluate('document.fonts ? document.fonts.ready.then(() => 1) : 1');
  const frameAt = async (t) => {
    await evaluate(`(async () => { window.__scene.render(${t.toFixed(5)}); await window.__sceneReady();
      await new Promise((r) => { let n = 0; const k = () => (++n >= 2 ? r() : requestAnimationFrame(k)); requestAnimationFrame(k); setTimeout(r, 400); }); return 1; })()`);
    const shot = await send('Page.captureScreenshot', { format: 'jpeg', quality: 96, fromSurface: true });
    return Buffer.from(shot.data, 'base64');
  };
  return { evaluate, frameAt, close: () => ws.close() };
}

if (STILLS || SHEET) {
  const dir = resolve(STILLS || SHEET); mkdirSync(dir, { recursive: true });
  const p = await openPage();
  const missing = await p.evaluate('window.__missing || []');
  if (missing.length) console.warn('words not found by at():', missing.join(', '));
  let times = AT.split(',').filter(Boolean).map(Number);
  if (SHEET) { const end = await p.evaluate('window.__scene.end'); const step = 1 / +opt('fps', 2); times = []; for (let t = 0; t < end; t += step) times.push(+t.toFixed(3)); }
  for (const [i, s] of times.entries()) {
    writeFileSync(join(dir, SHEET ? `${String(i).padStart(4, '0')}.jpg` : `${REEL}_${s.toFixed(2)}.jpg`), await p.frameAt(s));
  }
  console.log(`${times.length} stills → ${dir}`);
  process.exit(0);
}

const tmpDir = OUT + '.parts'; mkdirSync(tmpDir, { recursive: true });
if (WORKER === null) {
  const p = await openPage();
  const END = await p.evaluate('window.__scene.end');
  const missing = await p.evaluate('window.__missing || []');
  if (missing.length) console.warn('words not found by at():', missing.join(', '));
  writeFileSync(join(PROJECT, REEL, 'sfx.json'), JSON.stringify(await p.evaluate('window.__scene.SFX || []')));
  p.close();
  const py = process.env.PYTHON || 'python3';
  await new Promise((r) => spawn(py, [join(HERE, 'mix.py'), join(PROJECT, REEL), String(END), '--sfx', join(PROJECT, 'shared', 'sfx')], { stdio: 'inherit' }).on('close', r));
  const N = Math.round(END * FPS);
  writeFileSync(join(tmpDir, 'plan.json'), JSON.stringify({ N, END }));
  console.log(`${REEL}: ${N} frames (${END.toFixed(2)} s), ${W} workers`);
  const t0 = Date.now();
  const codes = await Promise.all([...Array(W).keys()].map((i) => new Promise((res) => {
    spawn(process.execPath, ['--experimental-websocket', fileURLToPath(import.meta.url), REEL, OUT, '--worker', String(i), '--workers', String(W), '--port', PORT, '--project', PROJECT], { stdio: 'inherit' }).on('close', res);
  })));
  if (codes.some((c) => c)) { console.error('worker failed', codes); process.exit(1); }
  const lst = join(tmpDir, 'l.txt');
  writeFileSync(lst, [...Array(W).keys()].map((i) => `file '${resolve(tmpDir, `p${i}.mp4`)}'\n`).join(''));
  const aud = existsSync(join(PROJECT, REEL, 'mix.wav')) ? join(PROJECT, REEL, 'mix.wav') : join(PROJECT, REEL, 'audio.wav');
  await new Promise((r) => spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', aud,
    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'apad', '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-shortest',
    '-movflags', '+faststart', OUT], { stdio: 'inherit' }).on('close', r));
  rmSync(tmpDir, { recursive: true, force: true });
  console.log(`done: ${OUT} · ${((Date.now() - t0) / 60000).toFixed(1)} min`);
  process.exit(0);
}

// worker: renders its share of frames straight into an H.264 part (no frames on disk)
const { N } = JSON.parse(readFileSync(join(tmpDir, 'plan.json'), 'utf8'));
const wi = +WORKER, per = Math.ceil(N / W), f0 = wi * per, f1 = Math.min(N, f0 + per);
const p = await openPage();
const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
  '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-profile:v', 'high', '-level', '4.2', '-g', '30', '-bf', '2',
  '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-r', String(FPS), '-an',
  join(tmpDir, `p${wi}.mp4`)], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let f = f0; f < f1; f++) {
  const buf = await p.frameAt(f / FPS + 0.0005);
  if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
  if ((f - f0) % 150 === 0) console.log(`worker ${wi}: ${f - f0}/${f1 - f0} · ${((f - f0 + 1) / ((Date.now() - t0) / 1000)).toFixed(1)} fps`);
}
ff.stdin.end();
await new Promise((r) => ff.on('close', r));
process.exit(0);
