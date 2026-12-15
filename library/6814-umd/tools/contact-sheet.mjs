// Contact sheet (uses only the frames of this run, even in a reused folder): frames at chosen times, tiled, with an index the agent can read. Works on any video file.
import { mkdirSync, readFileSync, writeFileSync, existsSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run, ffprobeJson } from './lib/run.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const round = (n) => Math.round(n * 1000) / 1000;

async function hasDrawtext() {
  const r = await run('ffmpeg', ['-hide_banner', '-filters']);
  return /\sdrawtext\s/.test(r.stdout);
}

function overlayFilter(safeArea) {
  if (!safeArea) return '';
  const a = JSON.parse(readFileSync(join(here, 'platforms.json'), 'utf8')).safeAreas[safeArea];
  if (!a) throw new Error(`unknown safe area: ${safeArea}`);
  const [cw, ch] = a.canvas;
  const boxes = [];
  if (a.top) boxes.push(`drawbox=x=0:y=0:w=iw:h=ih*${a.top}/${ch}:color=red@0.35:t=fill`);
  if (a.bottom) boxes.push(`drawbox=x=0:y=ih-ih*${a.bottom}/${ch}:w=iw:h=ih*${a.bottom}/${ch}:color=red@0.35:t=fill`);
  if (a.left) boxes.push(`drawbox=x=0:y=0:w=iw*${a.left}/${cw}:h=ih:color=red@0.35:t=fill`);
  if (a.right) boxes.push(`drawbox=x=iw-iw*${a.right}/${cw}:y=0:w=iw*${a.right}/${cw}:h=ih:color=red@0.35:t=fill`);
  return boxes.join(',');
}

export async function contactSheet({ input, outDir, times, range = null, cols: wantCols = 4, count = 8, safeArea = null, squint = false, timecode = true }) {
  const probe = await ffprobeJson(input);
  const v = probe.streams.find((s) => s.codec_type === 'video');
  if (!v) throw new Error(`no video stream in ${input}`);
  const [n, d] = String(v.avg_frame_rate || v.r_frame_rate || '30/1').split('/').map(Number);
  const fps = d ? n / d || 30 : 30;
  const duration = Math.max(Number(probe.format.duration) || 0, 1 / fps);
  const lastT = Math.max(0, duration - 1.5 / fps);
  if (range && !(range.length === 2 && range.every(Number.isFinite) && range[0] >= 0 && range[1] > range[0])) throw new Error('--range needs start-end in seconds, for example 4.9-5.9');
  if (range && range[0] >= duration) throw new Error(`range starts after the end of the clip (${round(duration)}s)`);
  if (!Number.isInteger(wantCols) || wantCols < 1) throw new Error('--cols needs a whole number of 1 or more');
  // a range gives evenly spaced frames including both ends: a strip for reading one join
  const wanted = times && times.length ? times : range ? Array.from({ length: count }, (_, i) => range[0] + (count > 1 ? (i / (count - 1)) * (Math.min(range[1], duration) - range[0]) : 0)) : Array.from({ length: count }, (_, i) => ((i + 0.5) / count) * duration);
  const ts = wanted.map((t) => round(Math.min(Math.max(0, t), lastT)));
  mkdirSync(outDir, { recursive: true });

  const drawtext = timecode && (await hasDrawtext());
  const frames = [];
  for (let i = 0; i < ts.length; i++) {
    const path = join(outDir, `frame-${String(i).padStart(3, '0')}.png`);
    const filters = [];
    const ov = overlayFilter(safeArea);
    if (ov) filters.push(ov);
    if (drawtext) filters.push(`drawtext=text='${ts[i].toFixed(2)}s  f${Math.round(ts[i] * fps)}':x=6:y=6:fontsize=h/14:fontcolor=white:box=1:boxcolor=black@0.6`);
    const base = ['-y', '-v', 'error', '-ss', String(ts[i]), '-i', input, '-frames:v', '1'];
    let r = await run('ffmpeg', [...base, ...(filters.length ? ['-vf', filters.join(',')] : []), path]);
    if (r.code !== 0 || !existsSync(path) || statSync(path).size === 0) {
      r = await run('ffmpeg', ['-y', '-v', 'error', '-i', input, '-frames:v', '1', path]);
      if (r.code !== 0) throw new Error(`could not extract frame at ${ts[i]}s: ${r.stderr}`);
    }
    frames.push({ index: i, timeSec: ts[i], frame: Math.round(ts[i] * fps), path });
  }

  const cols = Math.min(frames.length, wantCols);
  const rows = Math.ceil(frames.length / cols);
  const sheetPath = join(outDir, 'sheet.png');
  const r = await run('ffmpeg', ['-y', '-v', 'error', '-framerate', '1', '-i', join(outDir, 'frame-%03d.png'),
    '-vf', `trim=end_frame=${frames.length},scale=${cols > 4 ? 320 : 480}:-2,tile=${cols}x${rows}:padding=4:color=black`, '-frames:v', '1', sheetPath]);
  if (r.code !== 0) throw new Error(`could not tile sheet: ${r.stderr}`);

  // Squint view: small, blurred, grayscale. If the focal point and groups are not obvious here, hierarchy has failed.
  let squintPath;
  if (squint) {
    squintPath = join(outDir, 'sheet-squint.png');
    const q = await run('ffmpeg', ['-y', '-v', 'error', '-i', sheetPath, '-vf', 'scale=iw/6:-2,gblur=sigma=1.2,format=gray', squintPath]);
    if (q.code !== 0) throw new Error(`could not write squint sheet: ${q.stderr}`);
  }

  const indexPath = join(outDir, 'index.json');
  writeFileSync(indexPath, JSON.stringify({ input: resolve(input), fps, duration, burnedTimecode: drawtext, safeArea, frames: frames.map(({ index, timeSec, frame, path }) => ({ index, timeSec, frame, path })) }, null, 2));
  return { sheetPath, frames, indexPath, burnedTimecode: drawtext, ...(squintPath ? { squintPath } : {}) };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const opt = (k) => { const i = a.indexOf(k); return i >= 0 ? a[i + 1] : undefined; };
  const input = a.find((x) => !x.startsWith('--') && a[a.indexOf(x) - 1] !== '--out' && !['--times', '--count', '--safe', '--range', '--cols'].includes(a[a.indexOf(x) - 1]));
  if (!input || !opt('--out')) { console.error('usage: contact-sheet.mjs <input> --out <dir> [--times 1.5,3] [--range 4.9-5.9] [--count 8] [--cols 4] [--safe reels] [--squint]'); process.exit(2); }
  try {
    const r = await contactSheet({ input, outDir: opt('--out'), times: opt('--times')?.split(',').map(Number), range: opt('--range')?.split('-').map(Number), cols: opt('--cols') ? Number(opt('--cols')) : 4, count: opt('--count') ? Number(opt('--count')) : 8, safeArea: opt('--safe') ?? null, squint: a.includes('--squint') });
    console.log(JSON.stringify({ sheet: r.sheetPath, index: r.indexPath, frames: r.frames.length, burnedTimecode: r.burnedTimecode, squint: r.squintPath }));
  } catch (e) { console.error(e.message); process.exit(1); }
}
