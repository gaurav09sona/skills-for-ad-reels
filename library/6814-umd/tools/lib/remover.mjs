// Background removal: what is installed on this machine. Looks only; installs and downloads nothing.
import { existsSync, readdirSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import { hasBinary } from './run.mjs';

export async function findRemover() {
  if (await hasBinary('rembg')) {
    const dir = process.env.U2NET_HOME || join(homedir(), '.u2net');
    const modelReady = existsSync(dir) && readdirSync(dir).some((f) => f.endsWith('.onnx'));
    return { name: 'rembg', modelReady, note: modelReady ? null : 'rembg downloads its model on first use; ask the user before that' };
  }
  if (await hasBinary('backgroundremover')) return { name: 'backgroundremover', modelReady: false, note: 'may download its model on first use; ask the user before that' };
  return { name: null };
}

// How the picture sits on its background, read from a small copy: none (already clear), plain, or busy.
export async function readBackground(file) {
  const W = 64; const H = 64;
  const { spawn } = await import('node:child_process');
  const px = await new Promise((ok, no) => {
    const p = spawn('ffmpeg', ['-v', 'error', '-i', file, '-frames:v', '1', '-vf', `scale=${W}:${H}:flags=area,format=rgba`, '-f', 'rawvideo', '-'], { stdio: ['ignore', 'pipe', 'ignore'] });
    const c = []; p.stdout.on('data', (d) => c.push(d)); p.on('error', no); p.on('close', () => ok(Buffer.concat(c)));
  });
  if (px.length < W * H * 4) return { background: 'unreadable', clearShare: 0 };
  let clear = 0;
  const edge = [];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4;
    if (px[i + 3] < 40) clear++;
    if (x < 2 || y < 2 || x >= W - 2 || y >= H - 2) edge.push([px[i], px[i + 1], px[i + 2]]);
  }
  const clearShare = clear / (W * H);
  if (clearShare > 0.03) return { background: 'none', clearShare };
  const mid = [0, 1, 2].map((k) => edge.map((e) => e[k]).sort((a, b) => a - b)[edge.length >> 1]);
  const same = edge.filter((e) => Math.max(...e.map((v, k) => Math.abs(v - mid[k]))) < 14).length / edge.length;
  return { background: same > 0.9 ? 'plain' : 'busy', clearShare, ground: mid };
}
