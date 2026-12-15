#!/usr/bin/env node
/**
 * record.mjs — deterministic frame-by-frame MP4 recorder for the
 * Apple Notes Ad template (or any campaign .html built from it).
 *
 * Because the template's renderer is a pure function of time (window.__seek),
 * we don't record wall-clock playback — we step through the exact timeline
 * frame-by-frame, screenshot each frame, then stitch them with ffmpeg. This
 * gives a frame-perfect, jank-free video regardless of machine speed.
 *
 * Usage:
 *   node scripts/record.mjs [--in <html>] [--out ad.mp4] [--fps 60] [--scale 3]
 *
 * Requires:
 *   - the "playwright" package (npm install, then npx playwright install chromium)
 *   - ffmpeg available on PATH
 */

import { existsSync, mkdirSync, rmSync, readdirSync } from 'node:fs';
import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join, resolve, isAbsolute } from 'node:path';
import { spawn } from 'node:child_process';
import { pathToFileURL } from 'node:url';

function parseArgs(argv) {
  const args = { in: 'assets/template.html', out: 'ad.mp4', fps: 60, scale: 3 };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--in') args.in = argv[++i];
    else if (a === '--out') args.out = argv[++i];
    else if (a === '--fps') args.fps = Number(argv[++i]);
    else if (a === '--scale') args.scale = Number(argv[++i]);
    else if (a === '--help' || a === '-h') { printHelp(); process.exit(0); }
    else { console.error(`Unknown argument: ${a}`); printHelp(); process.exit(1); }
  }
  return args;
}

function printHelp() {
  console.log(`Usage: node scripts/record.mjs [--in <html>] [--out ad.mp4] [--fps 60] [--scale 3]

  --in     Path to the ad HTML file (default: assets/template.html)
  --out    Output MP4 path (default: ad.mp4)
  --fps    Frames per second to capture (default: 60)
  --scale  Device scale factor / pixel density multiplier (default: 3)
`);
}

function checkCommandExists(cmd) {
  return new Promise((res) => {
    const p = spawn(process.platform === 'win32' ? 'where' : 'which', [cmd], { stdio: 'ignore' });
    p.on('close', (code) => res(code === 0));
    p.on('error', () => res(false));
  });
}

async function main() {
  const args = parseArgs(process.argv.slice(2));

  let playwright;
  try {
    playwright = await import('playwright');
  } catch (err) {
    console.error(
      'Could not load "playwright". Install it first:\n\n' +
      '  npm install\n' +
      '  npx playwright install chromium\n'
    );
    process.exit(1);
  }

  const hasFfmpeg = await checkCommandExists('ffmpeg');
  if (!hasFfmpeg) {
    console.error(
      'ffmpeg was not found on PATH. Install it and make sure `ffmpeg` runs from a terminal, then retry.'
    );
    process.exit(1);
  }

  const inputPath = isAbsolute(args.in) ? args.in : resolve(process.cwd(), args.in);
  if (!existsSync(inputPath)) {
    console.error(`Input file not found: ${inputPath}`);
    process.exit(1);
  }
  const outputPath = isAbsolute(args.out) ? args.out : resolve(process.cwd(), args.out);
  const fps = args.fps > 0 ? args.fps : 60;
  const scale = args.scale > 0 ? args.scale : 3;

  // file:// URL — handles Windows paths (backslashes, drive letters) and
  // spaces correctly via the WHATWG URL conversion.
  const fileUrl = pathToFileURL(inputPath).href;

  const framesDir = await mkdtemp(join(tmpdir(), 'apple-notes-ad-frames-'));
  console.log(`Frames dir: ${framesDir}`);

  const browser = await playwright.chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 390, height: 844 },
      deviceScaleFactor: scale,
    });

    console.log(`Loading ${fileUrl}`);
    await page.goto(fileUrl, { waitUntil: 'load' });

    // Make sure the engine has booted and reported a duration.
    await page.waitForFunction(() => typeof window.__duration === 'number' && window.__duration > 0, { timeout: 15000 });

    // Pause wall-clock autoplay — we drive time manually via __seek.
    await page.evaluate(() => { if (window.__pause) window.__pause(); });

    // Force the on-screen scale-to-fit transform to 1:1 so the 390x844
    // stage exactly fills our 390x844 viewport (avoids double-scaling
    // artifacts from the template's own responsive fit logic). The template
    // also runs its own defensive re-fit timers shortly after boot
    // (setTimeout(fitStage, 50/250/800)) that would otherwise overwrite this
    // scale(1) mid-capture once wall-clock time crosses those thresholds, so
    // we re-apply scale(1) on every single seek below rather than relying on
    // this one-time reset.
    const forceScale1 = () => {
      const stage = document.getElementById('stage');
      if (stage) stage.style.transform = 'scale(1)';
    };
    await page.evaluate(forceScale1);

    const duration = await page.evaluate(() => window.__duration);
    const frameCount = Math.ceil(duration / (1000 / fps)) + 1;
    console.log(`Duration: ${duration.toFixed(0)}ms  |  fps: ${fps}  |  frames: ${frameCount}  |  scale: ${scale}x`);

    const padWidth = String(frameCount).length;
    for (let i = 0; i < frameCount; i++) {
      const t = Math.min(i * (1000 / fps), duration);
      // Re-force scale(1) alongside every seek: the template's own
      // setTimeout(fitStage, ...) re-fits can fire at any point during the
      // (wall-clock) capture loop and would otherwise clobber the transform
      // back to its responsive scale, causing a visible mid-recording jump.
      await page.evaluate((ms) => {
        window.__seek(ms);
        const stage = document.getElementById('stage');
        if (stage) stage.style.transform = 'scale(1)';
      }, t);
      const name = String(i).padStart(Math.max(6, padWidth), '0') + '.png';
      await page.screenshot({ path: join(framesDir, name) });
      if (i % Math.max(1, Math.round(fps)) === 0 || i === frameCount - 1) {
        process.stdout.write(`\r  captured ${i + 1}/${frameCount} frames`);
      }
    }
    process.stdout.write('\n');

    await encodeVideo(framesDir, outputPath, fps);
    console.log(`Done: ${outputPath}`);
  } finally {
    await browser.close();
    try { rmSync(framesDir, { recursive: true, force: true }); } catch {}
  }
}

function encodeVideo(framesDir, outputPath, fps) {
  return new Promise((res, rej) => {
    const pattern = join(framesDir, '%06d.png');
    const ffArgs = [
      '-y',
      '-framerate', String(fps),
      '-i', pattern,
      '-c:v', 'libx264',
      '-pix_fmt', 'yuv420p',
      '-crf', '18',
      '-movflags', '+faststart',
      outputPath,
    ];
    console.log('Encoding with ffmpeg...');
    const p = spawn('ffmpeg', ffArgs, { stdio: 'inherit' });
    p.on('close', (code) => {
      if (code === 0) res();
      else rej(new Error(`ffmpeg exited with code ${code}`));
    });
    p.on('error', (err) => rej(err));
  });
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
