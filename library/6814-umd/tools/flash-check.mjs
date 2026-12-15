// Screens a finished file for flashing that may trigger photosensitive seizures. Modelled on the WCAG 2.3.1 and
// ITU-R BT.1702 definitions: a flash is a pair of opposing changes in relative luminance of 10 percent or more where
// the darker state is below 0.80, or a pair of changes to and from saturated red; more than three in one second fails.
// This is a SCREEN on a coarse grid, not a certified test. It can miss fine patterns and stripes. If in doubt, have it tested.
import { spawn } from 'node:child_process';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { ffprobeJson } from './lib/run.mjs';

const W = 32; const H = 18; const CELLS = W * H;
const MAX_FLASHES = 3; // in any one second
const STEP = 0.1; // relative luminance
const DARK = 0.8;
const FAIL_AREA = 0.25; // share of the frame flashing together (the broadcast limit)
const WARN_AREA = 0.06; // smaller but still worth a look (starting value)
const LIN = Float32Array.from({ length: 256 }, (_, i) => { const c = i / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
const round = (n) => Math.round(n * 100) / 100;

async function eachFrame(input, fps, fn) {
  const size = CELLS * 3;
  const p = spawn('ffmpeg', ['-v', 'error', '-i', input, '-an', '-vf', `fps=${fps},scale=${W}:${H}:flags=area,format=rgb24`, '-f', 'rawvideo', '-'], { stdio: ['ignore', 'pipe', 'pipe'] });
  let err = ''; p.stderr.on('data', (d) => { err += d; });
  const done = new Promise((ok, no) => { p.on('error', no); p.on('close', ok); });
  let rest = Buffer.alloc(0); let n = 0;
  for await (const chunk of p.stdout) {
    rest = rest.length ? Buffer.concat([rest, chunk]) : chunk;
    let o = 0;
    for (; o + size <= rest.length; o += size) fn(rest.subarray(o, o + size), n++);
    rest = rest.subarray(o);
  }
  if ((await done) !== 0 || !n) throw new Error(`flash-check could not read ${input}: ${err.trim().slice(0, 200)}`);
  return n;
}

// Follows one value and reports each time it has turned round by at least `step`: up and down again is one flash.
const turner = (counts) => ({ lo: null, hi: null, dir: 0, push(v) {
  if (this.lo === null) { this.lo = this.hi = v; return false; }
  if (v > this.hi) this.hi = v;
  if (v < this.lo) this.lo = v;
  if (this.dir <= 0 && counts(this.lo, v)) { this.dir = 1; this.hi = this.lo = v; return true; }
  if (this.dir >= 0 && counts(v, this.hi)) { this.dir = -1; this.hi = this.lo = v; return true; }
  return false;
} });

export async function flashCheck({ input }) {
  const v = (await ffprobeJson(input)).streams.find((s) => s.codec_type === 'video');
  if (!v) throw new Error(`no video stream in ${input}`);
  const [a, b] = String(v.avg_frame_rate).split('/').map(Number);
  const fps = Math.min(60, Math.max(10, b ? a / b : 30));
  const general = Array.from({ length: CELLS }, () => ({ t: turner((dark, light) => light - dark >= STEP && dark < DARK), at: [] }));
  const red = Array.from({ length: CELLS }, () => ({ t: turner((low, high) => high - low > 20), at: [] }));
  const win = Math.round(fps);
  const worst = { general: { area: 0, at: 0, flashes: 0 }, red: { area: 0, at: 0, flashes: 0 } };
  const bad = [];
  const frames = await eachFrame(input, fps, (px, n) => {
    for (const [kind, cells] of [['general', general], ['red', red]]) {
      let over = 0; let most = 0;
      for (let i = 0; i < CELLS; i++) {
        const r = LIN[px[i * 3]]; const g = LIN[px[i * 3 + 1]]; const bl = LIN[px[i * 3 + 2]];
        const sum = r + g + bl;
        const value = kind === 'general' ? 0.2126 * r + 0.7152 * g + 0.0722 * bl : (sum > 0 && r / sum >= 0.8 ? Math.max(0, (r - g - bl) * 320) : 0);
        const c = cells[i];
        if (c.t.push(value)) c.at.push(n);
        while (c.at.length && c.at[0] <= n - win) c.at.shift();
        const flashes = Math.floor(c.at.length / 2); // two opposing changes make one flash
        if (flashes > MAX_FLASHES) over++;
        if (flashes > most) most = flashes;
      }
      const area = over / CELLS;
      if (area > worst[kind].area) worst[kind] = { area, at: n / fps, flashes: most };
      if (area >= WARN_AREA) bad.push({ kind, t: n / fps, area });
    }
  });
  // one finding per stretch
  const runs = [];
  for (const x of bad) {
    const last = runs.filter((r) => r.kind === x.kind).at(-1);
    if (last && x.t - last.end < 0.5) { last.end = x.t; last.area = Math.max(last.area, x.area); } else runs.push({ kind: x.kind, start: Math.max(0, x.t - 1), end: x.t, area: x.area });
  }
  const findings = runs.map((r) => ({
    id: 'flashing', severity: r.area >= FAIL_AREA ? 4 : 3,
    message: `more than ${MAX_FLASHES} ${r.kind === 'red' ? 'saturated red ' : ''}flashes in a second over up to ${Math.round(r.area * 100)}% of the frame, ${round(r.start)}s to ${round(r.end)}s: a seizure risk; hold, slow, dim or replace this stretch`,
    evidence: `tools/flash-check.mjs ${round(r.start)}s to ${round(r.end)}s`,
  }));
  return { ok: !findings.some((f) => f.severity >= 4), fps: round(fps), frames, worst: { general: { ...worst.general, area: round(worst.general.area), at: round(worst.general.at) }, red: { ...worst.red, area: round(worst.red.area), at: round(worst.red.at) } }, findings };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const input = process.argv[2];
  if (!input) { console.error('usage: flash-check.mjs <video>'); process.exit(2); }
  try { const r = await flashCheck({ input }); console.log(JSON.stringify(r, null, 1)); process.exit(r.ok ? 0 : 1); }
  catch (e) { console.error(e.message); process.exit(2); }
}
