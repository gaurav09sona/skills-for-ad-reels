// Environment check. Prints PASS/FAIL per item and what to do about failures.
import './src/fatal.mjs';
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
const ROOT = path.dirname(fileURLToPath(import.meta.url));
let failed = 0;
const ok = (m) => console.log('PASS  ' + m);
const bad = (m, fix) => { failed++; console.log('FAIL  ' + m + (fix ? '\n      fix: ' + fix : '')); };

const major = +process.versions.node.split('.')[0];
major >= 18 ? ok(`Node ${process.versions.node}`) : bad(`Node ${process.versions.node} is too old`, 'install Node 18 or newer (free, nodejs.org)');

let canvasMod = null;
try { canvasMod = await import('@napi-rs/canvas'); ok('@napi-rs/canvas loads'); } catch (e) { bad('@napi-rs/canvas missing: ' + e.message, 'run "npm install" inside this folder'); }

try {
  const { runFfmpeg, ffmpegPath } = await import('./src/ffmpeg.mjs');
  const bin = await ffmpegPath();
  const v = await runFfmpeg(['-version']);
  const first = (v.stdout || '').split('\n')[0];
  if (v.status !== 0) throw new Error('ffmpeg did not run');
  ok(`ffmpeg: ${first} (${bin === 'ffmpeg' ? 'system' : 'bundled ffmpeg-static'})`);
  const enc = (await runFfmpeg(['-encoders'])).stdout, fil = (await runFfmpeg(['-filters'])).stdout;
  for (const [name, hay, key] of [['libx264 encoder', enc, 'libx264'], ['aac encoder', enc, ' aac '], ['loudnorm filter', fil, 'loudnorm'], ['sidechaincompress filter', fil, 'sidechaincompress'], ['silenceremove filter', fil, 'silenceremove'], ['amix filter', fil, 'amix']]) hay.includes(key) ? ok(name) : bad(name + ' missing in this ffmpeg', 'run "npm install" to get the bundled ffmpeg-static, or install a full ffmpeg build');
} catch (e) { bad(e.message, 'run "npm install" inside this folder, or install ffmpeg 4.4+ and add it to PATH'); }

if (canvasMod) {
  const { loadProject, loadAssets } = await import('./src/config.mjs');
  const { registerFonts } = await import('./src/fonts.mjs');
  const { drawFrame } = await import('./src/draw/frame.mjs');
  try {
    const P = loadProject(ROOT, 'reel.json');
    const w = registerFonts(ROOT, P);
    w.length ? bad(w.join('; '), 'restore the fonts/ folder from the download') : ok('fonts registered: ' + canvasMod.GlobalFonts.families.map((f) => f.family).filter((n) => /Poppins/.test(n)).join(', '));
    await loadAssets(P);
    const c = canvasMod.createCanvas(P.video.width, P.video.height), x = c.getContext('2d');
    drawFrame(x, P.lines[0].start + 1, P);
    const png = c.toBuffer('image/png');
    png.length > 5000 ? ok(`test frame rendered (${png.length} bytes)`) : bad('test frame looks empty');
  } catch (e) { bad('test render failed: ' + e.message); }
}
console.log(failed ? `\n${failed} problem(s). Fix the items above, then run "npm run doctor" again.` : '\nAll good. Next: npm run lint, npm run stills, npm run render');
process.exit(failed ? 1 : 0);
