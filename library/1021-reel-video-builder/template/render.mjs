// Usage:
//   node render.mjs                 full render -> out/<name>.mp4 (uses out/<name>.audio.wav if present)
//   node render.mjs stills          one PNG per line + contact sheet -> stills/<name>/
//   node render.mjs frame 1.5 6.2   PNG at the given seconds -> stills/<name>/t<sec>.png
// Options: --spec file.json  --crf 18  --preset medium
import './src/fatal.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createCanvas } from '@napi-rs/canvas';
import { loadProject, loadAssets, validate, parseArgs } from './src/config.mjs';
import { registerFonts } from './src/fonts.mjs';
import { drawFrame } from './src/draw/frame.mjs';
import { ffmpegPath } from './src/ffmpeg.mjs';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const args = parseArgs(process.argv.slice(2));
const mode = args._[0] || 'full';
const spec = args.flags.spec || 'reel.json';

const P = loadProject(ROOT, spec);
const v = validate(P);
v.warnings.forEach((w) => console.warn('warning:', w));
v.notes.forEach((n) => console.warn(n));
if (v.errors.length) { v.errors.forEach((e) => console.error('error:', e)); process.exit(1); }
registerFonts(ROOT, P).forEach((w) => console.warn('warning:', w));
await loadAssets(P);

const { width: W, height: H, fps } = P.video;
const canvas = createCanvas(W, H);
const ctx = canvas.getContext('2d');
const pngAt = (t) => { drawFrame(ctx, t, P); return canvas.toBuffer('image/png'); };

if (mode === 'stills' || mode === 'frame') {
  fs.mkdirSync(P.names.stills, { recursive: true });
  if (mode === 'frame') {
    for (const s of args._.slice(1)) { const t = Number(s); fs.writeFileSync(path.join(P.names.stills, `t${t}.png`), pngAt(t)); }
    console.log('Frames written to', path.relative(ROOT, P.names.stills));
  } else {
    const cols = Math.min(6, P.lines.length), cw = 270, ch = 480, g = 12;
    const rows = Math.ceil(P.lines.length / cols);
    const sheet = createCanvas(cols * (cw + g) + g, rows * (ch + g) + g);
    const sctx = sheet.getContext('2d');
    sctx.fillStyle = '#222'; sctx.fillRect(0, 0, sheet.width, sheet.height);
    P.lines.forEach((l, i) => {
      const t = l.start + Math.min((l.end - l.start) * 0.7, 3);
      fs.writeFileSync(path.join(P.names.stills, `${String(i + 1).padStart(2, '0')}.png`), pngAt(t));
      sctx.drawImage(canvas, g + (i % cols) * (cw + g), g + Math.floor(i / cols) * (ch + g), cw, ch);
    });
    fs.writeFileSync(path.join(P.names.stills, 'contact.png'), sheet.toBuffer('image/png'));
    console.log(`Stills and contact.png written to ${path.relative(ROOT, P.names.stills)} (timing: ${P.timingSource})`);
  }
  process.exit(0);
}

// ---- full render: frames are piped straight into ffmpeg, nothing is written to disk ----
fs.mkdirSync(path.join(ROOT, 'out'), { recursive: true });
const outFile = `${P.names.out}.mp4`;
const audioFile = `${P.names.out}.audio.wav`;
const useAudio = fs.existsSync(audioFile) && P.timingSource === 'audio';
if (fs.existsSync(audioFile) && !useAudio) console.warn(`warning: ${path.basename(audioFile)} exists but timings are "${P.timingSource}"; rendering silent. Run "npm run sync" to match them.`);
const crf = String(args.flags.crf || 18), preset = String(args.flags.preset || 'medium');
const n = Math.ceil(P.duration * fps);

const ffArgs = ['-hide_banner', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-framerate', String(fps), '-i', 'pipe:0'];
if (useAudio) ffArgs.push('-i', audioFile);
ffArgs.push('-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
  '-c:v', 'libx264', '-preset', preset, '-crf', crf, '-profile:v', 'high', '-r', String(fps),
  '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart');
if (useAudio) ffArgs.push('-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-af', 'apad'); else ffArgs.push('-an');
ffArgs.push('-t', P.duration.toFixed(3), outFile);

const ff = spawn(await ffmpegPath(), ffArgs, { stdio: ['pipe', 'inherit', 'pipe'] });
let errTail = '';
ff.stderr.on('data', (d) => { errTail = (errTail + d).slice(-3000); });
ff.stdin.on('error', () => {});
const closed = new Promise((res) => ff.on('close', res));
ff.on('error', (e) => { console.error('Cannot start ffmpeg:', e.message, '\nRun "npm install" or install ffmpeg 4.4+.'); process.exit(1); });

const t0 = Date.now();
console.log(`Rendering ${n} frames (${P.duration.toFixed(1)} s, ${W}x${H}, ${fps} fps, audio: ${useAudio ? 'yes' : 'no'}, timing: ${P.timingSource})`);
for (let i = 0; i < n; i++) {
  drawFrame(ctx, i / fps, P);
  if (!ff.stdin.write(canvas.data())) await once(ff.stdin, 'drain');
  if (i % 150 === 0 && i) console.log(`  frame ${i}/${n}`);
}
ff.stdin.end();
const code = await closed;
if (code !== 0) { console.error('ffmpeg failed:\n' + errTail); process.exit(1); }
const cover = P.lines[0].start + Math.min(1.6, (P.lines[0].end - P.lines[0].start) * 0.9);
fs.writeFileSync(`${P.names.out}.cover.png`, pngAt(cover));
console.log(`Done in ${((Date.now() - t0) / 1000).toFixed(1)} s -> ${path.relative(ROOT, outFile)} (+ cover.png)`);
