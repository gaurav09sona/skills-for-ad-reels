/**
 * Stand-in assets so the components that NEED a source image have one before
 * you've sourced anything.
 *
 *   npm i -D @napi-rs/canvas
 *   node scripts/make-placeholder-assets.mjs [outdir]
 *
 * Writes into public/vox-assets/placeholder by default:
 *   cutout.png    transparent silhouette  → PaperizedImage (§7c auto-detects alpha)
 *   document.png  a fake article page     → DocumentCard (§7b)
 *
 * These exist so a fresh clone renders. Delete them the moment you have real
 * material — §0's second law is "show receipts, don't assert", and a receipt
 * you drew yourself is not a receipt.
 *
 * Deterministic: no Math.random anywhere, same as everything else.
 */
import { createCanvas } from '@napi-rs/canvas';
import { writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';

const OUT = path.resolve(process.argv[2] ?? 'public/vox-assets/placeholder');
await mkdir(OUT, { recursive: true });

/* ---------- cutout: transparent bg so PaperizedImage takes the §7c path ----- */
{
  const W = 700, H = 1000;
  const c = createCanvas(W, H);
  const ctx = c.getContext('2d');
  ctx.clearRect(0, 0, W, H);

  // a gradient, not a flat fill — a flat silhouette halftones to one dot size
  // and reads as a sticker rather than newsprint
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#4a4a4a');
  g.addColorStop(0.45, '#8a8a8a');
  g.addColorStop(1, '#d2d2d2');
  ctx.fillStyle = g;

  ctx.beginPath(); ctx.arc(350, 175, 112, 0, Math.PI * 2); ctx.fill();
  ctx.beginPath(); ctx.roundRect(310, 265, 80, 90, 20); ctx.fill();
  ctx.beginPath();
  ctx.moveTo(350, 330);
  ctx.bezierCurveTo(180, 350, 120, 430, 108, 560);
  ctx.lineTo(96, 1000); ctx.lineTo(604, 1000); ctx.lineTo(592, 560);
  ctx.bezierCurveTo(580, 430, 520, 350, 350, 330);
  ctx.closePath(); ctx.fill();

  ctx.fillStyle = 'rgba(20,20,20,0.42)';
  ctx.beginPath();
  ctx.moveTo(350, 340); ctx.lineTo(268, 392); ctx.lineTo(350, 470); ctx.lineTo(432, 392);
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(20,20,20,0.22)';
  ctx.fillRect(338, 470, 24, 530);

  await writeFile(path.join(OUT, 'cutout.png'), await c.encode('png'));
}

/* ---------- document: page-shaped, with a headline block worth pointing at -- */
{
  const W = 1000, H = 620;
  const c = createCanvas(W, H);
  const ctx = c.getContext('2d');
  ctx.fillStyle = '#ffffff';
  ctx.fillRect(0, 0, W, H);

  const bar = (x, y, w, h, fill) => { ctx.fillStyle = fill; ctx.fillRect(x, y, w, h); };

  bar(64, 54, 120, 14, '#c8342a');                    // kicker
  bar(64, 96, 840, 30, '#141414');                    // headline line 1
  bar(64, 140, 700, 30, '#141414');                   // headline line 2
  bar(64, 196, 300, 12, '#8a8a8a');                   // byline
  for (let i = 0; i < 9; i++) {
    const y = 250 + i * 30;
    bar(64, y, i % 3 === 2 ? 600 : 872, 11, '#b4b4b4'); // body, ragged right
  }
  bar(64, 552, 420, 10, '#cccccc');                   // footer

  await writeFile(path.join(OUT, 'document.png'), await c.encode('png'));
}

console.log(`wrote cutout.png (700x1000) and document.png (1000x620) to ${OUT}`);
