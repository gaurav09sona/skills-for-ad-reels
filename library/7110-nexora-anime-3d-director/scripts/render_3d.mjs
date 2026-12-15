#!/usr/bin/env node
/**
 * NEXORA 3D frame renderer.
 * Three.js renders the authored scene/motion plan in Chromium; FFmpeg muxes the required master audio.
 */
import fs from 'node:fs/promises';
import fssync from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import os from 'node:os';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright';
import { parseArgs } from './render_args.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const WEB = path.join(ROOT, 'web');
const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png',
  '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.vrm': 'model/gltf-binary', '.vrma': 'model/gltf-binary', '.vrm': 'model/gltf-binary', '.vrma': 'model/gltf-binary', '.bin': 'application/octet-stream',
  '.wasm': 'application/wasm', '.css': 'text/css; charset=utf-8'
};

// Parse CLI options in a separately testable module.


async function ensureRuntimeModules() {
  const threeBuild = path.join(ROOT, 'node_modules', 'three', 'build', 'three.module.js');
  const addonsRoot = path.join(ROOT, 'node_modules', 'three', 'examples', 'jsm');
  const loaderSrc = path.join(addonsRoot, 'loaders', 'GLTFLoader.js');
  const geometryUtilsSrc = path.join(addonsRoot, 'utils', 'BufferGeometryUtils.js');
  const vrmSrc = path.join(ROOT, 'node_modules', '@pixiv', 'three-vrm', 'lib', 'three-vrm.module.js');
  const vrmMinSrc = path.join(ROOT, 'node_modules', '@pixiv', 'three-vrm', 'lib', 'three-vrm.module.min.js');
  const vrmaSrc = path.join(ROOT, 'node_modules', '@pixiv', 'three-vrm-animation', 'lib', 'three-vrm-animation.module.js');
  const vrmaMinSrc = path.join(ROOT, 'node_modules', '@pixiv', 'three-vrm-animation', 'lib', 'three-vrm-animation.module.min.js');
  const vrmFile = fssync.existsSync(vrmSrc) ? vrmSrc : vrmMinSrc;
  const vrmaFile = fssync.existsSync(vrmaSrc) ? vrmaSrc : vrmaMinSrc;
  if (!fssync.existsSync(threeBuild) || !fssync.existsSync(loaderSrc) || !fssync.existsSync(geometryUtilsSrc) || !fssync.existsSync(vrmFile) || !fssync.existsSync(vrmaFile)) {
    throw new Error('Three.js/VRM runtime is incomplete. Run scripts/setup_runtime.sh from the NEXORA project root.');
  }
  await fs.mkdir(path.join(WEB, 'lib', 'examples', 'jsm', 'loaders'), { recursive: true });
  await fs.mkdir(path.join(WEB, 'lib', 'examples', 'jsm', 'utils'), { recursive: true });
  await fs.copyFile(threeBuild, path.join(WEB, 'lib', 'three.module.js'));
  await fs.copyFile(loaderSrc, path.join(WEB, 'lib', 'examples', 'jsm', 'loaders', 'GLTFLoader.js'));
  await fs.copyFile(geometryUtilsSrc, path.join(WEB, 'lib', 'examples', 'jsm', 'utils', 'BufferGeometryUtils.js'));
  await fs.copyFile(vrmFile, path.join(WEB, 'lib', 'three-vrm.module.js'));
  await fs.copyFile(vrmaFile, path.join(WEB, 'lib', 'three-vrm-animation.module.js'));
}

async function copyCharacterAssets(project, projectDir) {
  const assetsRoot = path.join(WEB, 'assets', 'models');
  const motionRoot = path.join(WEB, 'assets', 'motions');
  await fs.mkdir(assetsRoot, { recursive: true });
  await fs.mkdir(motionRoot, { recursive: true });
  for (const c of project.characters ?? []) {
    const safeId = String(c.characterId || 'character').replace(/[^a-z0-9_-]/gi, '_');
    const modelRef = c.modelPath || c.modelUrl;
    if (modelRef && /^https?:\/\//i.test(modelRef)) {
      c.modelUrl = modelRef;
    } else if (modelRef) {
      const source = path.isAbsolute(modelRef) ? modelRef : path.resolve(projectDir, modelRef);
      if (!fssync.existsSync(source)) throw new Error(`Character model asset missing: ${source}`);
      const stat = await fs.stat(source);
      const folder = path.join(assetsRoot, safeId);
      await fs.rm(folder, { recursive: true, force: true });
      await fs.mkdir(folder, { recursive: true });
      if (stat.isDirectory()) {
        await fs.cp(source, folder, { recursive: true });
        const gltf = await findFirstModel(folder);
        if (!gltf) throw new Error(`No .vrm/.glb/.gltf model found in ${source}`);
        c.modelUrl = `./assets/models/${safeId}/${path.relative(folder, gltf).split(path.sep).join('/')}`;
      } else {
        await fs.copyFile(source, path.join(folder, path.basename(source)));
        // A standalone .gltf references sibling buffers and textures; copy only safe local dependencies.
        if (/\.gltf$/i.test(source)) {
          const doc = JSON.parse(await fs.readFile(source, 'utf8'));
          const refs = [...(doc.buffers || []), ...(doc.images || [])].map(x => x.uri).filter(Boolean);
          for (const uri of refs) {
            if (/^(data:|https?:\/\/)/i.test(uri)) continue;
            const relative = decodeURIComponent(uri.split(/[?#]/, 1)[0]);
            const dependency = path.resolve(path.dirname(source), relative);
            const base = path.resolve(path.dirname(source)) + path.sep;
            if (!dependency.startsWith(base)) throw new Error(`GLTF dependency escapes model directory: ${uri}`);
            if (!fssync.existsSync(dependency)) throw new Error(`GLTF dependency missing: ${dependency}`);
            const target = path.join(folder, relative);
            await fs.mkdir(path.dirname(target), { recursive: true });
            await fs.copyFile(dependency, target);
          }
        }
        c.modelUrl = `./assets/models/${safeId}/${path.basename(source)}`;
      }
    }
    // Copy VRMA action clips independently of the avatar path, so an external motion library can be used.
    if (c.motionAssets && typeof c.motionAssets === 'object') {
      const motionFolder = path.join(motionRoot, safeId);
      await fs.mkdir(motionFolder, { recursive: true });
      const copied = {};
      for (const [actionName, motionRef] of Object.entries(c.motionAssets)) {
        if (!motionRef || typeof motionRef !== 'string') continue;
        if (/^https?:\/\//i.test(motionRef)) { copied[actionName] = motionRef; continue; }
        const motionSource = path.isAbsolute(motionRef) ? motionRef : path.resolve(projectDir, motionRef);
        if (!fssync.existsSync(motionSource)) throw new Error(`VRMA motion asset missing for ${actionName}: ${motionSource}`);
        const motionName = path.basename(motionSource);
        await fs.copyFile(motionSource, path.join(motionFolder, motionName));
        copied[actionName] = `./assets/motions/${safeId}/${motionName}`;
      }
      c.motionAssets = copied;
    }
  }
}
async function findFirstModel(folder) {
  const entries = await fs.readdir(folder, { withFileTypes: true });
  for (const e of entries) {
    const p = path.join(folder, e.name);
    if (e.isDirectory()) { const nested = await findFirstModel(p); if (nested) return nested; }
    else if (/\.(glb|gltf|vrm)$/i.test(e.name)) return p;
  }
  return null;
}

async function prepareWebData(projectPath) {
  const projectDir = path.dirname(projectPath);
  const project = JSON.parse(await fs.readFile(projectPath, 'utf8'));
  await copyCharacterAssets(project, projectDir);
  const dataDir = path.join(WEB, 'data');
  await fs.rm(dataDir, { recursive: true, force: true });
  await fs.mkdir(dataDir, { recursive: true });
  const motionPath = path.join(projectDir, 'animation', 'motion_plan.json');
  const audioMotionPath = path.join(projectDir, 'animation', 'audio_motion.json');
  const visemePath = path.join(projectDir, 'animation', 'visemes.json');
  const fallback = { schemaVersion: '1.0.0', fps: project.production?.fps || 24, scenes: [] };
  const motion = fssync.existsSync(motionPath) ? JSON.parse(await fs.readFile(motionPath, 'utf8')) : fallback;
  const audioMotion = fssync.existsSync(audioMotionPath) ? JSON.parse(await fs.readFile(audioMotionPath, 'utf8')) : { frames: [] };
  const visemes = fssync.existsSync(visemePath) ? JSON.parse(await fs.readFile(visemePath, 'utf8')) : { events: [] };
  await fs.writeFile(path.join(dataDir, 'project.json'), JSON.stringify(project));
  await fs.writeFile(path.join(dataDir, 'motion_plan.json'), JSON.stringify(motion));
  await fs.writeFile(path.join(dataDir, 'audio_motion.json'), JSON.stringify(audioMotion));
  await fs.writeFile(path.join(dataDir, 'visemes.json'), JSON.stringify(visemes));
  return { project, projectDir, motion, audioMotion, visemes };
}

function startServer(root) {
  const server = http.createServer(async (req, res) => {
    try {
      const pathname = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
      const requested = path.resolve(root, `.${pathname}`);
      if (requested !== root && !requested.startsWith(root + path.sep)) { res.writeHead(403); return res.end('Forbidden'); }
      const file = pathname === '/' ? path.join(root, 'index.html') : requested;
      const stat = await fs.stat(file);
      if (!stat.isFile()) { res.writeHead(404); return res.end('Not found'); }
      res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fssync.createReadStream(file).pipe(res);
    } catch { res.writeHead(404); res.end('Not found'); }
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve(server)));
}

function run(command, args, opts = {}) {
  const p = spawnSync(command, args, { encoding: 'utf8', ...opts });
  if (p.error) throw p.error;
  if (p.status !== 0) throw new Error(`${command} failed (${p.status}): ${(p.stderr || p.stdout || '').slice(-2500)}`);
  return p.stdout;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const projectPath = path.resolve(args.project);
  const { project } = await prepareWebData(projectPath);
  const projectDir = path.dirname(projectPath);
  const audioPath = path.join(projectDir, 'audio', 'audio_master.wav');
  if (!fssync.existsSync(audioPath) || (await fs.stat(audioPath)).size < 2048) {
    throw new Error(`Required master audio missing or empty: ${audioPath}. No silent-video fallback is permitted.`);
  }
  await ensureRuntimeModules();
  const width = args.width || Number(project.production?.width || 1080);
  const height = args.height || Number(project.production?.height || 1920);
  const fps = args.fps || Number(project.production?.fps || 24);
  const duration = Number(project.production?.targetDurationSeconds || 0);
  if (!(duration > 0) || !(fps >= 12 && fps <= 60)) throw new Error('Invalid project duration or frame rate.');
  const totalFrames = Math.ceil(duration * fps);
  const output = path.resolve(args.output || path.join(projectDir, 'renders', `${project.projectId}-3d-preview.mp4`));
  const framesDir = path.resolve(args.framesDir || path.join(projectDir, 'renders', 'frames'));
  await fs.mkdir(path.dirname(output), { recursive: true });
  await fs.mkdir(framesDir, { recursive: true });
  if (!args.resume) await fs.rm(framesDir, { recursive: true, force: true }).then(() => fs.mkdir(framesDir, { recursive: true }));

  const server = await startServer(WEB);
  const address = server.address();
  let browser;
  try {
    const launch = { headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage'] };
    if (process.env.CHROME_BIN) launch.executablePath = process.env.CHROME_BIN;
    browser = await chromium.launch(launch);
    const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
    page.on('console', msg => { if (msg.type() === 'error') process.stderr.write(`[browser] ${msg.text()}\n`); });
    page.on('pageerror', err => process.stderr.write(`[browser pageerror] ${err.message}\n`));
    await page.goto(`http://127.0.0.1:${address.port}/index.html`, { waitUntil: 'load' });
    await page.waitForFunction(() => window.ready === true || Boolean(window.err), null, { timeout: 180000 });
    const pageError = await page.evaluate(() => window.err || null);
    if (pageError) throw new Error(`Three.js scene initialization failed: ${pageError}`);
    const canvasInfo = await page.evaluate(() => ({ width: document.querySelector('#c')?.width, height: document.querySelector('#c')?.height }));
    const runtimeInfo = await page.evaluate(() => window.runtimeInfo || { characters: [] });
    if (canvasInfo.width !== width || canvasInfo.height !== height) throw new Error(`Canvas size mismatch: ${JSON.stringify(canvasInfo)}`);

    const t0 = Date.now();
    for (let frame = 0; frame < totalFrames; frame++) {
      const target = path.join(framesDir, `f${String(frame).padStart(6, '0')}.jpg`);
      if (args.resume && fssync.existsSync(target) && (await fs.stat(target)).size > 1000) continue;
      await page.evaluate(f => window.renderFrame(f), frame);
      const bytes = await page.locator('#c').screenshot({ type: 'jpeg', quality: args.quality });
      await fs.writeFile(target, bytes);
      if (frame % 24 === 0 || frame === totalFrames - 1) {
        const elapsed = (Date.now() - t0) / 1000;
        process.stdout.write(`[NEXORA 3D] frame ${frame + 1}/${totalFrames}; elapsed ${elapsed.toFixed(1)}s\n`);
      }
    }
    await browser.close(); browser = null;
  } finally {
    if (browser) await browser.close().catch(() => {});
    await new Promise(resolve => server.close(resolve));
  }

  const sheetPath = path.join(path.dirname(output), 'contact_sheet.jpg');
  run(process.env.PYTHON_BIN || 'python3', [path.join(ROOT, 'scripts', 'contact_sheet.py'), '--frames', framesDir, '--out', sheetPath, '--count', '12']);

  const ffmpeg = process.env.FFMPEG_BIN || 'ffmpeg';
  const pattern = path.join(framesDir, 'f%06d.jpg');
  run(ffmpeg, ['-y','-hide_banner','-loglevel','error','-framerate',String(fps),'-start_number','0','-i',pattern,'-i',audioPath,
    '-map','0:v:0','-map','1:a:0','-t',String(duration),'-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-ar','48000','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-shortest','-movflags','+faststart',output]);
  const probe = JSON.parse(run(process.env.FFPROBE_BIN || 'ffprobe', ['-v','error','-show_entries','stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels','-show_entries','format=duration,size','-of','json',output]));
  const streams = probe.streams || [];
  if (!streams.some(s => s.codec_type === 'video')) throw new Error('Final MP4 has no video stream.');
  if (!streams.some(s => s.codec_type === 'audio')) throw new Error('Final MP4 has no audio stream.');
  const vrmCount = (runtimeInfo.characters || []).filter(c => c.type === 'vrm').length;
  const riggedCount = (runtimeInfo.characters || []).filter(c => c.type === 'gltf-rigged').length;
  const report = { status: 'rendered-and-verified', renderer: 'threejs-headless-chromium',
    renderType: vrmCount > 0 ? 'vrm-anime-3d' : riggedCount > 0 ? 'rigged-gltf-3d' : 'procedural-placeholder-3d',
    runtimeInfo, vrmCharacterCount: vrmCount, riggedGltfCharacterCount: riggedCount, projectId: project.projectId,
    video: output, audio: audioPath, contactSheet: sheetPath, frameCount: totalFrames, fps, resolution: `${width}x${height}`, durationSeconds: Number(probe.format?.duration || duration),
    bytes: Number(probe.format?.size || 0), hasVideo: true, hasAudio: true, streams };
  await fs.writeFile(path.join(path.dirname(output), 'render_report.json'), JSON.stringify(report, null, 2) + '\n');
  console.log(JSON.stringify(report, null, 2));
}

main().catch(err => { console.error(`[NEXORA 3D RENDER ERROR] ${err.stack || err}`); process.exitCode = 1; });
