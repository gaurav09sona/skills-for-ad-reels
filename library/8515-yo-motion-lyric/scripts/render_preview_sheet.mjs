/**
 * Render lightweight PNG preview frames from a Remotion motion-lyric project
 * without running a full MP4 encode.
 *
 * Usage:
 *   node render_preview_sheet.mjs <projectDir> <outDir> <commaSeparatedFrames> [compositionId] [scale]
 *
 * Example:
 *   node render_preview_sheet.mjs "d:\MySong" "C:\tmp\preview" "20,380,540,1200" MotionLirik 0.5
 */

import fs from 'fs';
import path from 'path';
import { createRequire } from 'module';

const [, , projectDirArg, outDirArg, framesArg, compositionId = 'MotionLirik', scaleArg = '0.5'] =
  process.argv;

if (!projectDirArg || !outDirArg || !framesArg) {
  console.error(
    'Usage: node render_preview_sheet.mjs <projectDir> <outDir> <frame1,frame2,...> [compositionId] [scale]'
  );
  process.exit(1);
}

const projectDir = path.resolve(projectDirArg);
const outDir = path.resolve(outDirArg);
const frames = framesArg
  .split(',')
  .map((s) => Number.parseInt(s.trim(), 10))
  .filter((n) => Number.isFinite(n) && n >= 0);
const scale = Number.parseFloat(scaleArg) || 0.5;

if (frames.length === 0) {
  console.error('No valid frame numbers provided.');
  process.exit(1);
}

fs.mkdirSync(outDir, { recursive: true });

const requireFromProject = createRequire(path.join(projectDir, 'package.json'));
const { bundle } = requireFromProject('@remotion/bundler');
const { renderStill, selectComposition } = requireFromProject('@remotion/renderer');

const entryPoint = path.join(projectDir, 'src', 'index.ts');
const serveUrl = await bundle({ entryPoint });
const composition = await selectComposition({ serveUrl, id: compositionId });

const renderedFiles = [];
for (const frame of frames) {
  const clampedFrame = Math.min(Math.max(0, frame), composition.durationInFrames - 1);
  const outFile = path.join(outDir, `f${String(clampedFrame).padStart(4, '0')}.png`);
  await renderStill({
    composition,
    serveUrl,
    frame: clampedFrame,
    output: outFile,
    imageFormat: 'png',
    scale,
  });
  renderedFiles.push(outFile);
  console.log(`Rendered frame ${clampedFrame} -> ${outFile}`);
}

console.log(`Done: ${renderedFiles.length} frames written to ${outDir}`);
