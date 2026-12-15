// Cuts the subject out of one image into a new transparent PNG. Uses an installed background remover if there is one,
// clears plain backgrounds with ImageMagick, and otherwise says a person has to do it. The source is never changed.
import { existsSync, mkdirSync } from 'node:fs';
import { basename, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { hasBinary, run } from './lib/run.mjs';
import { findRemover, readBackground } from './lib/remover.mjs';

export async function cutout({ input, outDir, remover, allowDownload = false }) {
  if (!existsSync(input)) throw new Error(`no image at ${input}`);
  const name = basename(input);
  const ask = (why) => ({ status: 'ask-user', message: `${name}: ${why} Ask the user for a cut-out: say what to keep, what to remove, and to save it as a transparent PNG in assets/cutouts/${basename(input, extname(input))}.png.` });
  const tool = remover ?? (await findRemover());
  const { background, ground } = await readBackground(input);
  if (background === 'none') return { status: 'already-clear', file: input, message: `${name} already has a transparent background.` };
  if (background === 'unreadable') return ask('cannot be read.');
  mkdirSync(outDir, { recursive: true });
  const file = join(outDir, `${basename(input, extname(input))}-cutout.png`);
  if (resolve(file) === resolve(input)) throw new Error('the output would overwrite the source');

  let how;
  if (tool.name && !tool.modelReady && !allowDownload) return { status: 'ask-download', message: `${tool.name} is installed but may download its model first. Ask the user, then run again with --allow-download.` };
  if (tool.name) {
    const r = await run(tool.name, tool.name === 'rembg' ? ['i', input, file] : ['-i', input, '-o', file], { timeoutMs: 600000 });
    if (r.code !== 0) return ask(`${tool.name} failed (${r.stderr.trim().split('\n').pop()?.slice(0, 120)}).`);
    how = tool.name;
  } else if (background === 'plain' && (await hasBinary('magick'))) {
    const bg = `rgb(${ground.join(',')})`;
    const r = await run('magick', [input, '-alpha', 'set', '-bordercolor', bg, '-border', '1', '-fuzz', '7%', '-fill', 'none', '-floodfill', '+0+0', bg, '-shave', '1x1', '-channel', 'A', '-blur', '0x0.6', '-level', '40%,100%', '+channel', file]);
    if (r.code !== 0) return ask(`ImageMagick failed (${r.stderr.trim().slice(0, 120)}).`);
    how = 'plain background cleared with ImageMagick';
  } else return ask('no background remover is installed and its background is not plain.');

  const { clearShare } = await readBackground(file);
  if (clearShare < 0.03 || clearShare > 0.97) return ask(`the result is ${clearShare < 0.5 ? 'still solid' : 'almost empty'}.`);
  // on a loud ground, so leftovers and missing pieces are easy to see
  const preview = join(outDir, `${basename(input, extname(input))}-check.png`);
  await run('ffmpeg', ['-y', '-v', 'error', '-i', file, '-filter_complex', "[0]format=rgba,split[a][b];[a]geq=r=255:g=0:b=255:a=255[m];[m][b]overlay=format=auto,scale='min(1000,iw)':-2", '-frames:v', '1', preview]);
  return { status: 'done', how, file, preview, clearShare: Math.round(clearShare * 100) / 100, message: `Open ${preview}: check hair, holes, soft shadows and parts that share the background's colour.` };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const oi = a.indexOf('--out');
  const inputs = a.filter((x, i) => !x.startsWith('--') && a[i - 1] !== '--out');
  if (!inputs.length || oi < 0) { console.error('usage: cutout.mjs <image> [more images] --out <dir> [--allow-download]'); process.exit(2); }
  let ok = true;
  for (const input of inputs) {
    try { const r = await cutout({ input, outDir: a[oi + 1], allowDownload: a.includes('--allow-download') }); ok &&= ['done', 'already-clear'].includes(r.status); console.log(`${r.status.toUpperCase()}: ${r.file ? `${r.file} ` : ''}${r.message}`); }
    catch (e) { ok = false; console.error(e.message); }
  }
  process.exit(ok ? 0 : 3);
}
