#!/usr/bin/env node
// clip-measure.mjs <clip.mp4> [--gate | --clip | --best <secs>] -> one JSON line: measured picture properties of a clip (11-13, kit-look gate + builder self-check).
// ffmpeg decodes 2 frames/s at 160 px wide grayscale; plain pixel statistics, no model.
//   luma      mean brightness 0-1 (median over frames)       contrast  luma std 0-1 (median)
//   flat      share of 8x8 blocks with no detail (median)    motion    mean abs pixel change over 2 s, 0-1 (median)
//   f0        detail (non-flat share) of frame 0 / clip median detail
//   dead      longest run of 1 s steps with no visible change (2 = 3 neighbouring seconds the same)
//   dur       seconds decoded                                blank     longest run of frames with almost no luma spread (black, white, one colour)
//   empty     longest run of frames with far less detail than the clip median (a line on blank paper)
//   A run of 1 (0.5 s) is a flash or dip cut: 3 clips the judge scored 8 have one (sketch-explainer, three-procedural, topo-contour).
// Calibration 11-13 on all 181 site samples vs catalog/showcase.json: only f0 and dead separate. Gate fails 2 of the 11
// clips scored <= 4 (16:9 and 9:16 counted apart; also the frozen low judge anchor), 2 of 55 scored 5-6, 0 of 112 scored >= 7. luma/contrast/flat/motion overlap
// between good and bad samples, so they are targets for the builder (FILM.md), never a fail.
// --gate: also prints "FAIL <metric> <value> (target ...)" lines, exit 1 on any. Used on whole films (a dip to black there is a real cut).
// --clip: the --gate checks plus the 8 s site-clip checks (dur, blank, empty). 12-14 clip-refresh pilot: a plain re-cut at 1 s gave a 5 s
//   primal-toon clip with a black frame and a whiteboard clip on almost empty paper, and --gate passed both.
// --best <secs>: for a whole film, the start (s) of the cleanest window of that length: no blank or empty frame, no dead hold, a full first
//   frame, highest median motion (if no window is that clean: one with no run over 1 frame, as --clip allows); the last 3 s (end card) of a
//   film over 16 s are left out. Prints {"best":s,...}; exit 1 when no window passes.
import { spawnSync } from "node:child_process";
const [f, flag, arg] = process.argv.slice(2);
if (!f) { console.error("usage: clip-measure.mjs <clip.mp4> [--gate | --clip | --best <secs>]"); process.exit(2); }
if (flag === "--best" && !(Number(arg) > 0)) { console.error("--best needs a window length in seconds"); process.exit(2); }
const GATE = { f0: [0.5, Infinity], dead: [0, 1] };
const CLIP = { ...GATE, dur: [7.5, Infinity], blank: [0, 1], empty: [0, 1] };
const BLANK = 0.03, EMPTY = 0.35, EMPTY_ABS = 0.05;   // luma std under 0.03 = blank; detail under 35% of the median (or 0.05) = empty
const W = 160, FPS = 2;
const pr = spawnSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f], { encoding: "utf8" });
const [sw, sh] = (pr.stdout || "").trim().split(",").map(Number);
if (!sw) { console.error("ffprobe failed: " + f); process.exit(2); }
const H = Math.round(W * sh / sw / 2) * 2;
const buf = spawnSync("ffmpeg", ["-v", "error", "-i", f, "-vf", `fps=${FPS},scale=${W}:${H},format=gray`, "-f", "rawvideo", "-"], { maxBuffer: 1 << 30 }).stdout;
const n = buf ? Math.floor(buf.length / (W * H)) : 0;
if (!n) { console.error("no frames: " + f); process.exit(2); }
const frames = Array.from({ length: n }, (_, i) => buf.subarray(i * W * H, (i + 1) * W * H));
const med = a => { const s = [...a].sort((x, y) => x - y); return s.length ? s[s.length >> 1] : 0; };
const per = frames.map(p => {
  let s = 0, s2 = 0; for (const v of p) { s += v; s2 += v * v; }
  const m = s / p.length, sd = Math.sqrt(Math.max(0, s2 / p.length - m * m));
  let flat = 0, blocks = 0; // 8x8 block std < 4/255 = no detail there
  for (let by = 0; by + 8 <= H; by += 8) for (let bx = 0; bx + 8 <= W; bx += 8) {
    let a = 0, a2 = 0; for (let y = by; y < by + 8; y++) for (let x = bx; x < bx + 8; x++) { const v = p[y * W + x]; a += v; a2 += v * v; }
    blocks++; if (a2 / 64 - (a / 64) ** 2 < 16) flat++;
  }
  return { luma: m / 255, contrast: sd / 255, flat: flat / blocks };
});
const diff = (a, b) => { let d = 0; for (let i = 0; i < a.length; i++) d += Math.abs(a[i] - b[i]); return d / a.length / 255; };
const detail = per.map(x => 1 - x.flat), r3 = x => Math.round(x * 1000) / 1000;
const isBlank = i => per[i].contrast < BLANK;
// frames i0..i1-1: the classic numbers plus blank/empty counts, measured against this span's own median detail
const span = (i0, i1) => {
  const idx = Array.from({ length: i1 - i0 }, (_, k) => i0 + k), md = med(idx.map(i => detail[i]));
  const motion = []; for (let i = i0; i + 2 * FPS < i1; i++) motion.push(diff(frames[i], frames[i + 2 * FPS]));
  let dead = 0, run = 0; for (let i = i0; i + FPS < i1; i += FPS) { run = diff(frames[i], frames[i + FPS]) < 0.004 ? run + 1 : 0; dead = Math.max(dead, run); }
  const runs = test => { let best = 0, r = 0, all = 0; for (const i of idx) { r = test(i) ? r + 1 : 0; all += r ? 1 : 0; best = Math.max(best, r); } return [best, all]; };
  const [blank, nb] = runs(isBlank), [empty, ne] = runs(i => !isBlank(i) && detail[i] < Math.max(EMPTY_ABS, EMPTY * md));
  return { motion: med(motion), f0: detail[i0] / Math.max(1e-3, md), dead, blank, empty, clean: !nb && !ne };
};
if (flag === "--best") {
  const L = Math.round(Number(arg) * FPS), endCut = n / FPS > 16 ? 3 * FPS : 0;
  let best = null, ok = 0;
  for (let s = 0; s + L <= n - endCut; s++) {
    const m = span(s, s + L);
    if (m.blank > 1 || m.empty > 1 || m.dead > 1 || m.f0 < 0.6) continue;
    ok++; if (!best || (m.clean && !best.clean) || (m.clean === best.clean && m.motion > best.motion)) best = { s, ...m };
  }
  console.log(JSON.stringify({ file: f, dur: n / FPS, windows: ok, best: best ? best.s / FPS : null, clean: best ? best.clean : null, motion: best ? r3(best.motion) : null }));
  process.exit(best ? 0 : 1);
}
const all = span(0, n);
const out = { file: f, luma: r3(med(per.map(x => x.luma))), contrast: r3(med(per.map(x => x.contrast))), flat: r3(med(per.map(x => x.flat))),
  motion: r3(all.motion), f0: r3(all.f0), dead: all.dead, dur: n / FPS, blank: all.blank, empty: all.empty };
console.log(JSON.stringify(out));
if (flag === "--gate" || flag === "--clip") {
  const rules = flag === "--clip" ? CLIP : GATE;
  const fails = Object.entries(rules).filter(([k, [lo, hi]]) => out[k] < lo || out[k] > hi).map(([k, [lo, hi]]) => `FAIL ${k} ${out[k]} (target ${lo}-${hi})`);
  fails.forEach(l => console.log(l)); process.exit(fails.length ? 1 : 0);
}
