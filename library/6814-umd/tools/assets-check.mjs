// Intake for /showreel: finds the user's assets/ (or asset/) folder, lists what is in it, and says what is missing.
// No folder or nothing usable: status "cancelled", exit code 3. Reads only; the user's files are never changed.
import { existsSync, mkdirSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, extname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ffprobeJson } from './lib/run.mjs';
import { findRemover, readBackground } from './lib/remover.mjs';

const KINDS = {
  image: /\.(png|jpe?g|webp|tiff?|bmp|avif)$/i,
  vector: /\.svg$/i,
  video: /\.(mp4|mov|m4v|webm|mkv|avi|gif)$/i,
  audio: /\.(wav|mp3|m4a|aac|flac|ogg|aiff?)$/i,
  model: /\.(glb|gltf|obj|fbx|blend|usdz?|stl)$/i,
  font: /\.(ttf|otf|woff2?)$/i,
  text: /\.(txt|md|pdf|docx|pptx|csv|json)$/i,
};
const VISUAL = ['image', 'vector', 'video', 'model'];
const FEW = 8; // fewer distinct pictures than this and a reel repeats itself (starting value)
const SHOT = 1.1; // seconds a shot needs on average, fast runs and breathers together (starting value)

function walk(dir, depth = 0) {
  if (depth > 6) return [];
  return readdirSync(dir, { withFileTypes: true }).filter((e) => !e.name.startsWith('.') && e.name !== 'node_modules')
    .flatMap((e) => (e.isDirectory() ? walk(join(dir, e.name), depth + 1) : e.isFile() ? [join(dir, e.name)] : []));
}

export async function assetsCheck({ dir = '.', remover }) {
  const names = existsSync(dir) ? readdirSync(dir, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name) : [];
  const found = ['assets', 'asset'].map((n) => names.find((x) => x.toLowerCase() === n)).filter(Boolean);
  const cancel = (why) => ({ status: 'cancelled', message: `${why} /showreel only works from your own material. Put your clips, images, logos and one music track in an "assets" folder in ${resolve(dir)}, then run it again.` });
  if (!found.length) return cancel('There is no assets/ or asset/ folder.');
  const root = join(resolve(dir), found[0]);
  const items = [];
  for (const f of walk(root).sort()) {
    const kind = Object.keys(KINDS).find((k) => KINDS[k].test(f)) ?? 'other';
    const it = { file: relative(root, f).split('\\').join('/'), kind, bytes: statSync(f).size };
    if (['image', 'video', 'audio'].includes(kind)) {
      try {
        const p = await ffprobeJson(f);
        const v = p.streams.find((s) => s.codec_type === 'video');
        if (v && kind !== 'audio') Object.assign(it, { width: v.width, height: v.height });
        if (kind !== 'image') it.seconds = Math.round(Number(p.format.duration) * 100) / 100 || null;
        if (kind === 'video') it.hasSound = p.streams.some((s) => s.codec_type === 'audio');
        if (kind === 'image') Object.assign(it, { background: (await readBackground(f)).background });
      } catch { it.problem = 'cannot be read'; }
    }
    items.push(it);
  }
  const usable = items.filter((i) => VISUAL.includes(i.kind) && !i.problem);
  if (!usable.length) return cancel(`"${found[0]}" has no images, clips or 3D models that can be read.`);

  const counts = Object.fromEntries([...Object.keys(KINDS), 'other'].map((k) => [k, items.filter((i) => i.kind === k).length]));
  const warnings = [];
  const ask = [];
  if (found.length > 1) warnings.push('both assets/ and asset/ exist; using assets/');
  for (const i of items.filter((x) => x.problem)) warnings.push(`${i.file} ${i.problem}`);
  for (const i of usable.filter((x) => x.width && Math.max(x.width, x.height) < 1000)) warnings.push(`${i.file} is only ${i.width}x${i.height}: use it small, in a card or a grid`);
  if (!counts.audio) ask.push('No music file was found. Which track should the reel be cut to, and do you have the right to use it?');
  else if (counts.audio > 1) ask.push(`There are ${counts.audio} audio files. Which one is the music, and do you have the right to use it?`);
  else ask.push('Do you have the right to use the music track in public?');
  // a clip can give several shots; a still gives one
  const shots = usable.reduce((n, i) => n + (i.kind === 'video' ? Math.min(6, Math.max(1, Math.floor((i.seconds ?? 2) / 3))) : 1), 0);
  if (usable.length < FEW) warnings.push(`only ${usable.length} pieces of material: too few for a varied reel; make it shorter or add more`);
  return {
    status: 'ready', folder: root, counts, possibleShots: shots,
    suggestedSeconds: Math.max(6, Math.min(60, Math.round(shots * SHOT + 4))), // plus the title and the end card
    remover: remover ?? (await findRemover()), ask, warnings, items,
  };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const oi = a.indexOf('--out');
  const dir = a.find((x, i) => !x.startsWith('--') && a[i - 1] !== '--out') ?? '.';
  try {
    const r = await assetsCheck({ dir });
    if (r.status === 'cancelled') { console.log(`CANCELLED: ${r.message}`); process.exit(3); }
    if (oi >= 0) { mkdirSync(dirname(resolve(a[oi + 1])), { recursive: true }); writeFileSync(a[oi + 1], JSON.stringify(r, null, 2)); }
    console.log(`READY: ${basename(r.folder)}/ ${Object.entries(r.counts).filter(([, n]) => n).map(([k, n]) => `${n} ${k}`).join(', ')}. Up to ${r.possibleShots} shots, about ${r.suggestedSeconds} s.`);
    console.log(`Background removal: ${r.remover.name ?? 'no tool installed; plain backgrounds can still be cleared with ImageMagick, the rest must be asked for'}${r.remover.note ? ` (${r.remover.note})` : ''}`);
    for (const i of r.items) console.log(`- ${i.file} | ${i.kind}${i.width ? ` ${i.width}x${i.height}` : ''}${i.seconds ? ` ${i.seconds}s` : ''}${i.background ? ` | background: ${i.background}` : ''}${i.problem ? ` | ${i.problem}` : ''}`);
    r.warnings.forEach((w) => console.log(`Warning: ${w}`));
    r.ask.forEach((q) => console.log(`Ask the user: ${q}`));
  } catch (e) { console.error(e.message); process.exit(1); }
}
