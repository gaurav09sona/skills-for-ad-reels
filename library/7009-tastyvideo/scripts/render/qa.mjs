// QA a film page before delivery: determinism, frame cost, motion per shot, smoothness, near-blank frames, text framing.
//   node render/qa.mjs <project> [--fps 12] [--skip 0.35] [--band 0.852] [--out <project>/qa] [--size WxH] [--q k=v]
// Works on any page that follows the contract (window.DUR, render(t), READY; TEXTS(t) optional). Pages built with
// lib/shots.js also expose window.SHOT_LIST, so the report is per shot; otherwise it uses 1-second windows.
// Checks (thresholds are rules of thumb; look at the frame before judging):
//   determinism  render t, other times, then t again: pixels must match exactly (else exit 1)
//   cost         ms per frame (includes a 1x1 getImageData so the GPU has finished)
//   motion       share of pixels changing > 12/255 between samples, skipping the first max(--skip, transition) s of each shot.
//                Below ~0.5% the shot reads as a still picture: add a main action + two small loops
//   still pairs  share of sample pairs with < 0.05% change: > 40% reads as stuttering
//   jumps        a pair diff > 6x the shot median and > 3%: a flash, a pop, a re-seeded full-frame texture
//   near-blank   < 0.3% of pixels differ from the frame's dominant colour (white flash, black frame)
//   text         from TEXTS(t): cut by the frame edge, inside the subtitle band (y > band*H), or overlapping another text
// Writes <out>/qa.json and <out>/qa.md. Exit 1 on nondeterminism; 0 otherwise (the rest are leads to look at).
import fs from 'fs'; import path from 'path';
import { openDemo, closeServer, requireDemo, takeSize } from './page.mjs';
const args = process.argv.slice(2), { w: W, h: H } = takeSize(args), opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const dir = args[0]; requireDemo(dir);
const FPS = +opt('--fps', 12), SKIP = +opt('--skip', 0.35), BAND = +opt('--band', 0.852), Q = opt('--q', '');
const out = opt('--out', path.join(dir, 'qa')); fs.mkdirSync(out, { recursive: true });
const { browser, page } = await openDemo(dir, { w: W, h: H, q: Q });
await page.evaluate(() => {
  const sm = document.createElement('canvas'); sm.width = 192; sm.height = 108; const g = sm.getContext('2d', { willReadFrequently: true });
  window.__qaGrab = (t) => {
    const t0 = performance.now(); window.render(t);
    const cv = document.querySelector('canvas'); cv.getContext('2d').getImageData(0, 0, 1, 1);
    const ms = performance.now() - t0;
    g.drawImage(cv, 0, 0, 192, 108); const d = g.getImageData(0, 0, 192, 108).data, gray = new Array(192 * 108);
    for (let i = 0; i < gray.length; i++) gray[i] = (d[i * 4] * 299 + d[i * 4 + 1] * 587 + d[i * 4 + 2] * 114) / 1000 | 0;
    const texts = window.TEXTS ? window.TEXTS(t) : [];
    return { ms, gray, texts };
  };
  window.__qaFull = (t) => { window.render(t); const cv = document.querySelector('canvas'); return cv.toDataURL('image/png'); };
});
const DUR = await page.evaluate(() => window.DUR);
let shots = await page.evaluate(() => window.SHOT_LIST || null);
if (!shots) { shots = []; for (let t = 0; t < DUR; t += 1) shots.push({ id: `t${t}`, t0: t, t1: Math.min(DUR, t + 1), enterDur: 0 }); }
const frac = (a, b, thr = 12) => { let n = 0; for (let i = 0; i < a.length; i++) if (Math.abs(a[i] - b[i]) > thr) n++; return n / a.length; };
const nearBlank = g => { const hist = new Array(256).fill(0); g.forEach(v => hist[v]++); const mode = hist.indexOf(Math.max(...hist)); let n = 0; for (const v of g) if (Math.abs(v - mode) > 24) n++; return n / g.length < 0.003; };
const report = { dur: DUR, fps: FPS, shots: [], determinism: [], text: [], blank: [] };
// determinism: out-of-order renders must give identical pixels
for (const t of [DUR * 0.25, DUR * 0.6].map(x => +x.toFixed(3))) {
  const a = await page.evaluate(t => window.__qaFull(t), t);
  await page.evaluate(t => window.__qaFull(t), +(DUR * 0.9).toFixed(3)); await page.evaluate(() => window.__qaFull(0));
  const b = await page.evaluate(t => window.__qaFull(t), t);
  report.determinism.push({ t, same: a === b });
}
const textIssues = new Map();
const noteText = (kind, txt, t) => { const k = kind + '|' + txt; const o = textIssues.get(k); if (o) o.t1 = t; else textIssues.set(k, { kind, text: txt, t0: t, t1: t }); };
for (const s of shots) {
  const a0 = s.t0 + Math.max(SKIP, s.enterDur || 0), a1 = s.t1 - 1 / FPS; const fr = [];
  for (let t = a0; t <= a1 + 1e-9; t += 1 / FPS) fr.push({ t, ...(await page.evaluate(t => window.__qaGrab(t), +t.toFixed(4))) });
  if (fr.length < 2) { report.shots.push({ id: s.id, note: 'too short to sample' }); continue; }
  const d = []; for (let i = 1; i < fr.length; i++) d.push(frac(fr[i - 1].gray, fr[i].gray));
  const med = [...d].sort((x, y) => x - y)[d.length >> 1] || 0;
  const jumps = d.map((x, i) => ({ x, t: fr[i + 1].t })).filter(o => o.x > 0.03 && o.x > 6 * Math.max(med, 1e-4));
  const ms = fr.map(f => f.ms);
  fr.forEach(f => { if (nearBlank(f.gray)) report.blank.push(+f.t.toFixed(2));
    const T = f.texts || [];
    T.forEach((x, i) => {
      if (x.x0 < 0 || x.y0 < 0 || x.x1 > W || x.y1 > H) noteText('cut by frame edge', x.text, f.t);
      if (BAND > 0 && x.y1 > BAND * H) noteText('in subtitle band', x.text, f.t);
      for (let j = i + 1; j < T.length; j++) { const y = T[j]; const ow = Math.min(x.x1, y.x1) - Math.max(x.x0, y.x0), oh = Math.min(x.y1, y.y1) - Math.max(x.y0, y.y0);
        if (ow > 0 && oh > 0 && x.text !== y.text) noteText('overlapping text', `${x.text} | ${y.text}`, f.t); }
    }); });
  report.shots.push({ id: s.id, t0: +s.t0.toFixed(2), t1: +s.t1.toFixed(2), samples: fr.length,
    motion_pct: +(100 * d.reduce((p, q) => p + q, 0) / d.length).toFixed(2),
    still_pairs_pct: +(100 * d.filter(x => x < 0.0005).length / d.length).toFixed(1),
    jumps: jumps.map(o => +o.t.toFixed(2)), ms_mean: +(ms.reduce((p, q) => p + q, 0) / ms.length).toFixed(1), ms_max: +Math.max(...ms).toFixed(1) });
}
report.text = [...textIssues.values()].map(o => ({ ...o, t0: +o.t0.toFixed(2), t1: +o.t1.toFixed(2) }));
await browser.close(); closeServer();
fs.writeFileSync(path.join(out, 'qa.json'), JSON.stringify(report, null, 1));
const rows = ['| shot | t | motion % | still pairs % | jumps | ms mean/max |', '|---|---|---|---|---|---|'];
for (const s of report.shots) rows.push(s.note ? `| ${s.id} | | ${s.note} | | | |` : `| ${s.id} | ${s.t0}-${s.t1} | ${s.motion_pct} | ${s.still_pairs_pct} | ${s.jumps.join(' ') || '-'} | ${s.ms_mean}/${s.ms_max} |`);
rows.push('', 'determinism: ' + report.determinism.map(x => `${x.t}s ${x.same ? 'ok' : 'DIFFERENT'}`).join(', '));
if (report.blank.length) rows.push('near-blank frames at: ' + report.blank.join(', ') + ' s');
if (report.text.length) rows.push('', 'text leads (look at these frames):', ...report.text.map(x => `- ${x.kind} ${x.t0}-${x.t1}s: "${x.text}"`));
fs.writeFileSync(path.join(out, 'qa.md'), rows.join('\n') + '\n');
console.log(rows.join('\n'));
process.exit(report.determinism.every(x => x.same) ? 0 : 1);
