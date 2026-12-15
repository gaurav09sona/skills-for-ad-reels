#!/usr/bin/env node
/*
 * record_gif.js — capture a loop of the diagram as frames, then assemble a
 * high-quality GIF (and an MP4) with ffmpeg. Use for decks / social.
 *
 * Usage:
 *   node record_gif.js <file.html|fragment> [outBasename] [durationSec] [fps]
 *
 * Defaults: 6s at 25fps. Pick durationSec to equal one full animation loop
 * (e.g. a 2s selection cycle * 3 = 6s) so the GIF loops seamlessly.
 *
 * Requires ffmpeg (preinstalled). Chromium at /opt/pw-browsers.
 */
const fs = require('fs');
const path = require('path');
const { execSync } = require('child_process');
const { chromium } = require('playwright');

const inPath = process.argv[2];
if (!inPath) { console.error('usage: node record_gif.js <file> [outBase] [durSec] [fps]'); process.exit(1); }
const outBase = process.argv[3] || path.join(path.dirname(inPath), 'diagram');
const durSec = Number(process.argv[4] || 6);
const fps = Number(process.argv[5] || 25);

let content = fs.readFileSync(inPath, 'utf8').trim();
if (!/<!doctype|<html/i.test(content)) {
  content = '<!DOCTYPE html><html><head><meta charset="utf-8">' +
    '<style>body{margin:0;background:#EEF0F6;padding:30px}</style></head><body>' +
    content + '</body></html>';
}
const tmpHtml = path.join(path.dirname(inPath), '.gif_render.html');
fs.writeFileSync(tmpHtml, content);
const framesDir = path.join(path.dirname(inPath), '.frames');
fs.rmSync(framesDir, { recursive: true, force: true });
fs.mkdirSync(framesDir);

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 620 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(tmpHtml));
  // let the one-time draw-on finish before we start the loop capture
  await p.waitForTimeout(1800);
  const total = Math.round(durSec * fps);
  const interval = 1000 / fps;
  for (let i = 0; i < total; i++) {
    await p.screenshot({ path: path.join(framesDir, 'f' + String(i).padStart(4, '0') + '.png') });
    await p.waitForTimeout(interval);
  }
  await b.close();

  // MP4 (crisp) + GIF (palette for quality)
  const mp4 = outBase + '.mp4', gif = outBase + '.gif';
  execSync(`ffmpeg -y -framerate ${fps} -i ${framesDir}/f%04d.png -c:v libx264 -pix_fmt yuv420p -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2" ${mp4}`, { stdio: 'inherit' });
  execSync(`ffmpeg -y -i ${mp4} -vf "fps=${fps},scale=1000:-1:flags=lanczos,palettegen" ${framesDir}/pal.png`, { stdio: 'inherit' });
  execSync(`ffmpeg -y -i ${mp4} -i ${framesDir}/pal.png -lavfi "fps=${fps},scale=1000:-1:flags=lanczos[x];[x][1:v]paletteuse" ${gif}`, { stdio: 'inherit' });

  fs.rmSync(framesDir, { recursive: true, force: true });
  fs.unlinkSync(tmpHtml);
  console.log('wrote ' + mp4 + ' and ' + gif);
})();
