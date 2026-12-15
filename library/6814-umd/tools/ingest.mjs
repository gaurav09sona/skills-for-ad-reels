// Turns any supplied source (images, video or GIF, PDF, PPTX, DOCX, text) into numbered items:
// an image, the text on it, speaker notes, and for decks the theme colours and fonts. Never edits the source.
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { run, hasBinary, ffprobeJson } from './lib/run.mjs';

const IMG = /\.(png|jpe?g|webp|bmp|tiff?)$/i;
const VID = /\.(mp4|mov|m4v|webm|mkv|avi|gif)$/i;
const natural = (a, b) => a.localeCompare(b, undefined, { numeric: true, sensitivity: 'base' });
const unxml = (t) => t.replace(/&#(x?)([0-9a-f]+);/gi, (_, x, n) => String.fromCodePoint(parseInt(n, x ? 16 : 10))).replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, '&');
const pad = (n) => String(n).padStart(3, '0');

async function sizeOf(file) {
  try {
    const v = (await ffprobeJson(file)).streams.find((s) => s.codec_type === 'video');
    return { width: v?.width, height: v?.height };
  } catch { return {}; }
}
async function zipText(file, entry) {
  const r = await run('unzip', ['-p', file, entry]);
  return r.code === 0 ? r.stdout : null;
}
// line breaks and tabs become a space, so words on two lines do not run together
export const paragraphs = (xml) => xml.split(/<\/a:p>|<\/w:p>/).map((p) => [...p.matchAll(/<(?:a|w):t(?:\s[^>]*)?>([^<]*)<\/(?:a|w):t>|<(?:a|w):(?:br|tab)(?:\s[^>]*)?\/?>/g)].map((m) => (m[1] === undefined ? ' ' : unxml(m[1]))).join('').replace(/ {2,}/g, ' ').trim()).filter((t) => t.trim());

// Draws into an empty folder first, then copies over: a reused output folder may hold pages of another document.
async function freshImages(outDir, name, draw) {
  const work = mkdtempSync(join(tmpdir(), 'umd-ingest-'));
  try {
    if (!(await draw(work))) return null;
    return readdirSync(work).filter((f) => IMG.test(f)).sort(natural).map((f, n) => {
      const to = join(outDir, `${name}-${pad(n + 1)}.png`);
      copyFileSync(join(work, f), to);
      return to;
    });
  } finally { rmSync(work, { recursive: true, force: true }); }
}

async function pdfToImages(pdf, outDir, warnings) {
  if (!(await hasBinary('pdftoppm'))) { warnings.push('pdftoppm not found: pages not rendered'); return null; }
  return freshImages(outDir, 'page', async (work) => {
    const r = await run('pdftoppm', ['-r', '80', '-png', pdf, join(work, 'page')], { timeoutMs: 180000 });
    if (r.code === 0) return true;
    warnings.push(`pdftoppm failed: ${r.stderr.trim().slice(0, 120)}; pages not rendered`);
    return false;
  });
}

export async function ingest({ input, outDir, render = true, maxFrames = 12 }) {
  if (!existsSync(input)) throw new Error(`input not found: ${input}`);
  mkdirSync(outDir, { recursive: true });
  const warnings = [];
  let kind;
  let items = [];
  let theme;
  let rendered = true;
  const abs = resolve(input);
  const ext = extname(input).toLowerCase();

  if (statSync(input).isDirectory()) {
    kind = 'images';
    const files = readdirSync(input).filter((f) => IMG.test(f)).sort(natural).map((f) => join(abs, f));
    if (!files.length) throw new Error(`no images in ${input}`);
    items = files.map((f) => ({ source: f, image: f }));
  } else if (IMG.test(input)) {
    kind = 'images';
    items = [{ source: abs, image: abs }];
  } else if (VID.test(input)) {
    kind = 'video';
    const imgs = await freshImages(outDir, 'frame', async (work) => {
      const r = await run('ffmpeg', ['-y', '-v', 'error', '-i', abs, '-vf', "select='eq(n,0)+gt(scene,0.3)'", '-fps_mode', 'vfr', '-frames:v', String(maxFrames), join(work, 'frame-%03d.png')], { timeoutMs: 300000 });
      if (r.code !== 0) throw new Error(`could not read frames from ${input}: ${r.stderr.trim()}`);
      return true;
    });
    items = imgs.map((f) => ({ source: abs, image: f }));
  } else if (ext === '.pdf') {
    kind = 'pdf';
    const imgs = render ? await pdfToImages(abs, outDir, warnings) : null;
    const n = imgs ? imgs.length : Number((/Pages:\s+(\d+)/.exec((await run('pdfinfo', [abs]).catch(() => ({ stdout: '' }))).stdout) ?? [])[1] || 1);
    if (!imgs) { rendered = false; if (!render) warnings.push('pages not rendered (render off)'); }
    items = Array.from({ length: n }, (_, i) => ({ source: abs, image: imgs ? imgs[i] : null }));
  } else if (['.pptx', '.potx'].includes(ext)) {
    kind = 'pptx';
    const pres = await zipText(abs, 'ppt/presentation.xml');
    const rels = await zipText(abs, 'ppt/_rels/presentation.xml.rels');
    if (!pres || !rels) throw new Error(`${input} is not a readable pptx`);
    const target = Object.fromEntries([...rels.matchAll(/<Relationship\b[^>]*>/g)].map((m) => [/Id="([^"]+)"/.exec(m[0])?.[1], /Target="([^"]+)"/.exec(m[0])?.[1]]));
    const order = [...pres.matchAll(/<p:sldId\b[^>]*r:id="([^"]+)"/g)].map((m) => target[m[1]]).filter(Boolean);
    for (const t of order) {
      const slidePath = `ppt/${t.replace(/^\/?(ppt\/)?/, '')}`;
      const xml = await zipText(abs, slidePath);
      const it = { source: abs, image: null, text: paragraphs(xml ?? '').join('\n') };
      const relXml = await zipText(abs, slidePath.replace('slides/', 'slides/_rels/') + '.rels');
      const notesT = relXml && /Target="\.\.\/notesSlides\/([^"]+)"/.exec(relXml)?.[1];
      if (notesT) it.notes = paragraphs((await zipText(abs, `ppt/notesSlides/${notesT}`)) ?? '').filter((l) => !/^\d+$/.test(l.trim())).join('\n');
      items.push(it);
    }
    const th = await zipText(abs, 'ppt/theme/theme1.xml');
    if (th) {
      const colors = {};
      for (const m of th.matchAll(/<a:(dk1|lt1|dk2|lt2|accent[1-6]|hlink|folHlink)>\s*<a:(?:srgbClr val|sysClr val="[^"]*" lastClr)="([0-9A-Fa-f]{6})"/g)) colors[m[1]] = '#' + m[2].toLowerCase();
      theme = { colors, fonts: { major: /<a:majorFont>\s*<a:latin typeface="([^"]*)"/.exec(th)?.[1], minor: /<a:minorFont>\s*<a:latin typeface="([^"]*)"/.exec(th)?.[1] } };
    }
    if (render) {
      if (!(await hasBinary('soffice'))) { warnings.push('soffice not found: slides not rendered; ask for a PDF export'); rendered = false; }
      else {
        const profile = mkdtempSync(join(tmpdir(), 'umd-soffice-'));
        const r = await run('soffice', [`-env:UserInstallation=file://${profile}`, '--headless', '--convert-to', 'pdf', '--outdir', outDir, abs], { timeoutMs: 240000 });
        const pdf = join(outDir, basename(abs, extname(abs)) + '.pdf');
        const imgs = r.code === 0 && existsSync(pdf) ? await pdfToImages(pdf, outDir, warnings) : null;
        if (!imgs || imgs.length !== items.length) { warnings.push(`slides not rendered${imgs ? ` (got ${imgs.length} pages for ${items.length} slides)` : ''}; ask for a PDF export`); rendered = false; }
        else imgs.forEach((f, i) => { items[i].image = f; });
      }
    } else { rendered = false; warnings.push('slides not rendered (render off)'); }
  } else if (ext === '.docx') {
    kind = 'docx';
    const xml = await zipText(abs, 'word/document.xml');
    if (!xml) throw new Error(`${input} is not a readable docx`);
    items = [{ source: abs, image: null, text: paragraphs(xml).join('\n') }];
    rendered = false;
  } else if (['.txt', '.md', '.markdown'].includes(ext)) {
    kind = 'text';
    items = [{ source: abs, image: null, text: readFileSync(abs, 'utf8') }];
    rendered = false;
  } else {
    throw new Error(`unsupported file type "${ext || basename(input)}": use images, video or GIF, PDF, PPTX, DOCX, or text`);
  }

  for (let i = 0; i < items.length; i++) {
    items[i] = { id: `item-${pad(i + 1)}`, index: i + 1, ...items[i] };
    if (items[i].image) Object.assign(items[i], await sizeOf(items[i].image));
  }
  const out = { kind, input: abs, outDir: resolve(outDir), rendered, items, ...(theme ? { theme } : {}), warnings };
  writeFileSync(join(outDir, 'ingest.json'), JSON.stringify(out, null, 2));
  return out;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const a = process.argv.slice(2);
  const input = a.find((x, i) => !x.startsWith('--') && a[i - 1] !== '--out');
  const oi = a.indexOf('--out');
  if (!input || oi < 0) { console.error('usage: ingest.mjs <file|folder> --out <dir> [--no-render]'); process.exit(2); }
  try {
    const r = await ingest({ input, outDir: a[oi + 1], render: !a.includes('--no-render') });
    console.log(JSON.stringify({ kind: r.kind, items: r.items.length, rendered: r.rendered, theme: r.theme, warnings: r.warnings, out: join(r.outDir, 'ingest.json') }));
  } catch (e) { console.error(e.message); process.exit(1); }
}
