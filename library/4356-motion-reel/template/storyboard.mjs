// Storyboard for the review player: start / middle / end stills of every shot, rendered straight from the project.
//   node storyboard.mjs v1 ["status"]   -> ../storyboard/v1/sNN_a|b|c.jpg + storyboard.json, and v1 added to ../storyboard/index.json
import {bundle} from '@remotion/bundler';
import {renderStill, selectComposition} from '@remotion/renderer';
import fs from 'fs';
import path from 'path';

const [ver, status = 'Storyboard'] = process.argv.slice(2);
if (!/^v\d+$/.test(ver || '')) throw new Error('usage: node storyboard.mjs vN ["status"]');
const P = path.resolve('..');
const out = path.join(P, 'storyboard', ver);
if (fs.existsSync(out)) throw new Error(`${ver} exists. Every storyboard is a new version: use the next number.`);
fs.mkdirSync(out, {recursive: true});

const shots = JSON.parse(fs.readFileSync('src/shots.json', 'utf8'));
const words = JSON.parse(fs.readFileSync('src/words.json', 'utf8'));
const dur = JSON.parse(fs.readFileSync('src/video.json', 'utf8')).dur;
shots.forEach((s, i) => {
  if (i && Math.abs(s.t0 - shots[i - 1].t1) > 0.02) throw new Error(`gap or overlap before shot ${s.id}`);
});

const serveUrl = await bundle({entryPoint: 'src/index.tsx'});
const composition = await selectComposition({serveUrl, id: 'Reel'});
const KIND = {split: 'split', graphics: 'graphics', broll: 'broll', face: 'face'};
const data = [];
for (const [i, s] of shots.entries()) {
  const d = s.t1 - s.t0;
  const times = [0.25, 0.6, 0.94].map((f) => Math.round((s.t0 + d * f) * 30) / 30);
  const imgs = [];
  for (const [j, tt] of times.entries()) {
    const rel = `storyboard/${ver}/s${String(i).padStart(2, '0')}_${'abc'[j]}.jpeg`;
    await renderStill({composition, serveUrl, frame: Math.min(composition.durationInFrames - 1, Math.round(tt * 30)), scale: 0.5, imageFormat: 'jpeg', jpegQuality: 82, output: path.join(P, rel)});
    imgs.push(rel);
  }
  const said = words.filter((w) => s.t0 <= (w.s + w.e) / 2 && (w.s + w.e) / 2 < s.t1).map((w) => w.w.trim()).join(' ');
  data.push({id: s.id, t0: s.t0, t1: s.t1, kind: KIND[s.mode] || 'graphics', desc: s.desc, words: said, times, imgs, img: imgs[1]});
  console.log(`shot ${i + 1}/${shots.length} ${s.id}`);
}
const mix = Object.fromEntries(Object.keys(KIND).map((k) => [k, Math.round((data.filter((s) => s.kind === k).reduce((a, s) => a + s.t1 - s.t0, 0) / dur) * 100)]));
fs.writeFileSync(path.join(out, 'storyboard.json'), JSON.stringify({version: ver, dur, mix, shots: data}, null, 1));

const idxPath = path.join(P, 'storyboard', 'index.json');
const idx = (fs.existsSync(idxPath) ? JSON.parse(fs.readFileSync(idxPath, 'utf8')) : []).filter((v) => v.version !== ver);
const now = new Date().toLocaleString('en-AU', {day: 'numeric', month: 'short', year: 'numeric', hour: 'numeric', minute: '2-digit'});
idx.push({version: ver, status, updated: now});
idx.sort((a, b) => +b.version.slice(1) - +a.version.slice(1));
fs.writeFileSync(idxPath, JSON.stringify(idx, null, 1));
console.log(`storyboard ${ver}: ${data.length} shots, mix ${JSON.stringify(mix)}`);
