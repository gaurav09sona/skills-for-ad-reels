// Record a website live (headless Chrome + DevTools screencast) while playing a script of actions.
// Use it when the site's source is available locally: a clean capture beats a screen recording with a camera bubble.
// usage: node --experimental-websocket sitecap.mjs URL OUTDIR SCRIPT.json [--w 1920 --h 1080 --wait 7] [--reduce]
//   SCRIPT.json: [{t, do:'key'|'click'|'wheel'|'move'|'drag'|'end', key, x, y, dy, x2, y2, ms}]  (t = seconds from start)
//   Output: OUTDIR/f_000000.jpg … + frames.json [{f, ts}] (ts in seconds from the first frame). Time the actions to the
//   sentences that describe them ("scroll yaptıkça…" → wheel events on that word).
import { spawn } from 'node:child_process';
import { mkdtempSync, writeFileSync, rmSync, mkdirSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : d; };
const [URL0, OUT, SCRIPT] = args;
const W = +opt('w', 1920), H = +opt('h', 1080), WAIT = +opt('wait', 7);
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(OUT, { recursive: true });
const steps = JSON.parse(readFileSync(SCRIPT, 'utf8'));

const prof = mkdtempSync(join(tmpdir(), 'sitecap-'));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${prof}`, `--window-size=${W},${H}`, '--hide-scrollbars',
  '--mute-audio', '--no-first-run', '--no-default-browser-check', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', 'about:blank'], { stdio: 'ignore' });
process.on('exit', () => { try { chrome.kill('SIGKILL'); } catch (e) {} try { rmSync(prof, { recursive: true, force: true }); } catch (e) {} });
let list = null, PORT = null;
for (let i = 0; i < 200 && !list; i++) {
  await sleep(100);
  if (!PORT) { try { PORT = +readFileSync(join(prof, 'DevToolsActivePort'), 'utf8').split('\n')[0]; } catch (e) {} }
  if (PORT) { try { list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json(); } catch (e) {} }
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
await send('Page.enable');
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
// --reduce: emulate prefers-reduced-motion (stops auto-playing motion that would drift from the script)
if (args.includes('--reduce')) await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });
const loaded = new Promise((r) => listeners.push((m) => { if (m.method === 'Page.loadEventFired') r(); }));
await send('Page.navigate', { url: URL0 });
await loaded;
await sleep(WAIT * 1000);

const frames = []; let t0 = null, n = 0;  // t0 = wall clock when the screencast starts; ts = frame time − t0
listeners.push((m) => {
  if (m.method !== 'Page.screencastFrame') return;
  const ts = m.params.metadata.timestamp;
  const f = `f_${String(n).padStart(6, '0')}.jpg`; n++;
  writeFileSync(join(OUT, f), Buffer.from(m.params.data, 'base64'));
  frames.push({ f, ts: +(ts - t0).toFixed(4) });
  send('Page.screencastFrameAck', { sessionId: m.params.sessionId }).catch(() => {});
});
t0 = Date.now() / 1000;
await send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: W, maxHeight: H, everyNthFrame: 1 });
const start = Date.now();
const mouse = (type, x, y, extra = {}) => send('Input.dispatchMouseEvent', { type, x, y, button: 'left', clickCount: 1, ...extra });
for (const s of steps) {
  const wait = s.t * 1000 - (Date.now() - start); if (wait > 0) await sleep(wait);
  if (s.do === 'key') { await send('Input.dispatchKeyEvent', { type: 'keyDown', key: s.key, code: s.key, windowsVirtualKeyCode: { ArrowRight: 39, ArrowLeft: 37, ArrowDown: 40, ArrowUp: 38, Escape: 27 }[s.key] || 0 }); await send('Input.dispatchKeyEvent', { type: 'keyUp', key: s.key, code: s.key, windowsVirtualKeyCode: { ArrowRight: 39, ArrowLeft: 37, ArrowDown: 40, ArrowUp: 38, Escape: 27 }[s.key] || 0 }); }
  else if (s.do === 'move') await mouse('mouseMoved', s.x, s.y, { button: 'none' });
  else if (s.do === 'click') { await mouse('mouseMoved', s.x, s.y, { button: 'none' }); await sleep(30); await Promise.all([mouse('mousePressed', s.x, s.y), mouse('mouseReleased', s.x, s.y)]); }
  else if (s.do === 'wheel') await send('Input.dispatchMouseEvent', { type: 'mouseWheel', x: s.x ?? W / 2, y: s.y ?? H / 2, deltaX: 0, deltaY: s.dy ?? 120 });
  else if (s.do === 'drag') {
    await mouse('mouseMoved', s.x, s.y, { button: 'none' }); await mouse('mousePressed', s.x, s.y);
    const k = 12; for (let i = 1; i <= k; i++) { await mouse('mouseMoved', s.x + (s.x2 - s.x) * i / k, s.y + (s.y2 - s.y) * i / k, { buttons: 1 }); await sleep((s.ms ?? 400) / k); }
    await mouse('mouseReleased', s.x2, s.y2);
  }
  else if (s.do === 'end') break;
}
await send('Page.stopScreencast');
await sleep(300);
const recDur = (Date.now() - start) / 1000;
writeFileSync(join(OUT, 'frames.json'), JSON.stringify(frames));
writeFileSync(join(OUT, 'meta.json'), JSON.stringify({ dur: recDur, steps }));
const dur = frames.length ? frames[frames.length - 1].ts : 0;
console.log(`${frames.length} frames · ${dur.toFixed(1)} s · ${(frames.length / Math.max(dur, 0.01)).toFixed(1)} fps`);
process.exit(0);
