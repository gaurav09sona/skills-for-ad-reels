// motion.js: MO = pure time -> value functions (never read a clock). p is 0..1 progress, t/lt are seconds.
//   MO.seg/at/anim/step, easings (smooth, sineInOut, cubic*, quart/quint, expo*, backOut, elasticOut, bezier(x1,y1,x2,y2),
//   softOut, emphasized, k75, easyEase, longTail), springs (spring, smoothSpring, snappy, bouncy, springHz, settle),
//   MO.float (idle bob), MO.wiggle, MO.lagged (staggered starts), MO.beat/onBeat (beat-grid helpers).
//   Motion tokens: MO.EASE (enter/move/exit/pop/linear), MO.DUR + MO.STAGGER (seconds), MO.springZ(t, zeta, f) and
//   MO.ZETA (springs by damping ratio), MO.dampingRatio(d, k, m). Rules: references/animation/code-animation-engine.md section 5.
// Also U.onStage(fn) / U.setStage(w, h) so size-aware libraries follow a non-1920x1080 canvas.
// Picking an easing: explanations -> smooth / sineInOut (settle at both ends); UI reveals -> softOut or a spring;
// kinetic type -> expoOut + spring; slow camera -> sineInOut or longTail.
(() => {
const { clamp, lerp } = U;
const MO = window.MO = {};

const stageHooks = [];
window.STAGE = { W: 1920, H: 1080 };
U.onStage = f => { stageHooks.push(f); };
U.setStage = (w, h) => { window.STAGE = { W: w, H: h }; stageHooks.forEach(f => f(w, h)); };

MO.seg = (t, a, b) => clamp((t - a) / (b - a));                          // [a,b] → 0..1
MO.at = (t, t0, dur) => clamp((t - t0) / dur);                           // [t0, t0+dur] → 0..1
MO.anim = (lt, start, dur, ease = MO.smooth) => ease(clamp((lt - start) / dur));
MO.step = (t, fps = 12) => Math.floor(t * fps + 1e-6) / fps;

MO.smooth = t => { t = clamp(t); return t * t * t * (10 - 15 * t + 6 * t * t); };
const sig = x => 1 / (1 + Math.exp(-x));
MO.smoothCE = (t, inflection = 10) => { const e = sig(-inflection / 2); return clamp((sig(inflection * (t - 0.5)) - e) / (1 - 2 * e)); };
MO.thereAndBack = t => MO.smooth(t < 0.5 ? 2 * t : 2 * (1 - t));
MO.rushInto = t => 2 * MO.smooth(t / 2);
MO.rushFrom = t => 2 * MO.smooth(t / 2 + 0.5) - 1;
MO.doubleSmooth = t => t < 0.5 ? 0.5 * MO.smooth(2 * t) : 0.5 * (1 + MO.smooth(2 * t - 1));
MO.wiggle = (t, wiggles = 2) => MO.thereAndBack(t) * Math.sin(wiggles * Math.PI * t);
MO.lagged = (i, n, p, r = 0.05) => clamp(p * (1 + (n - 1) * r) - i * r);

MO.linear = p => p;
MO.sineInOut = p => -(Math.cos(Math.PI * p) - 1) / 2;
MO.cubicIn = p => p * p * p;
MO.cubicOut = p => 1 - Math.pow(1 - p, 3);
MO.cubicInOut = p => p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
MO.quartOut = p => 1 - Math.pow(1 - p, 4);
MO.quintOut = p => 1 - Math.pow(1 - p, 5);
MO.quintInOut = p => p < .5 ? 16 * p ** 5 : 1 - Math.pow(-2 * p + 2, 5) / 2;
MO.expoIn = p => p <= 0 ? 0 : Math.pow(2, 10 * p - 10);
MO.expoOut = p => p >= 1 ? 1 : 1 - Math.pow(2, -10 * p);
MO.expoInOut = p => p <= 0 ? 0 : p >= 1 ? 1 : p < .5 ? Math.pow(2, 20 * p - 10) / 2 : (2 - Math.pow(2, -20 * p + 10)) / 2;
MO.backOut = (p, s = 1.70158) => { const q = p - 1; return 1 + (s + 1) * q * q * q + s * q * q; };
MO.elasticOut = p => p <= 0 ? 0 : p >= 1 ? 1 : Math.pow(2, -10 * p) * Math.sin((p * 10 - 0.75) * (2 * Math.PI / 3)) + 1;

MO.bezier = (x1, y1, x2, y2) => {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const X = s => ((ax * s + bx) * s + cx) * s, Y = s => ((ay * s + by) * s + cy) * s, dX = s => (3 * ax * s + 2 * bx) * s + cx;
  return p => {
    if (p <= 0) return 0; if (p >= 1) return 1;
    let s = p; for (let k = 0; k < 8; k++) { const e = X(s) - p, d = dX(s); if (Math.abs(e) < 1e-6 || Math.abs(d) < 1e-6) break; s -= e / d; }
    s = clamp(s); return Y(s);
  };
};
MO.softOut = MO.bezier(0.25, 0.1, 0.25, 1);
MO.emphasized = MO.bezier(0.2, 0, 0, 1);
MO.k75 = MO.bezier(0.75, 0, 0.25, 1);
MO.easyEase = MO.bezier(0.333, 0, 0.667, 1);
MO.longTail = MO.bezier(0.33, 0, 0.2, 1);

MO.spring = (t, { duration = 0.5, bounce = 0, v0 = 0 } = {}) => {
  if (t <= 0) return 0;
  const w = 2 * Math.PI / duration, z = 1 - bounce;
  let x;
  if (Math.abs(z - 1) < 1e-4) x = Math.exp(-w * t) * (1 + (w - v0) * t);
  else if (z < 1) { const wd = w * Math.sqrt(1 - z * z); x = Math.exp(-z * w * t) * (Math.cos(wd * t) + ((z * w - v0) / wd) * Math.sin(wd * t)); }
  else { const r = Math.sqrt(z * z - 1), a = -w * (z - r), b = -w * (z + r); const A = (-v0 - b) / (a - b); x = A * Math.exp(a * t) + (1 - A) * Math.exp(b * t); }
  return 1 - x;
};
MO.smoothSpring = t => MO.spring(t, { duration: 0.5, bounce: 0 });
MO.snappy = t => MO.spring(t, { duration: 0.5, bounce: 0.15 });
MO.bouncy = t => MO.spring(t, { duration: 0.5, bounce: 0.3 });
MO.springHz = (t, freq = 2.5, decay = 9) => t <= 0 ? 0 : 1 - Math.exp(-decay * t) * Math.cos(2 * Math.PI * freq * t);
MO.settle = (t, amp, freq = 3, decay = 5) => t <= 0 ? 0 : amp * Math.sin(2 * Math.PI * freq * t) / Math.exp(decay * t);

// Motion tokens. Enter = ease-out, exit = ease-in and 40-50% shorter,
// move = in-out; pop overshoots (scale/position only). Linear only for rotation, progress bars and loop phase.
MO.EASE = {
  enter: MO.bezier(0.16, 1, 0.3, 1),
  move: MO.bezier(0.76, 0, 0.24, 1),
  exit: MO.bezier(0.7, 0, 0.84, 0),
  pop: MO.bezier(0.34, 1.56, 0.64, 1),
  linear: MO.linear,
};
MO.DUR = { feedback: [0.1, 0.2], ui: [0.2, 0.5], hero: [0.6, 0.9] };          // seconds; exits = 0.5-0.6 x the entrance
MO.STAGGER = { letter: 1 / 24, word: [0.06, 0.12], item: [0.04, 0.08] };    // letter = 1 frame at 24 fps
// Springs by damping ratio zeta = d / (2 * sqrt(k * m)): 1 = no bounce, 0.7-0.85 premium, 0.4-0.6 playful,
// < 0.3 cartoon. f = natural frequency in Hz (higher = faster). Closed form, so any frame renders on its own.
// Same maths as MO.spring with duration = 1 / f, bounce = 1 - zeta (snappy = zeta 0.85, bouncy = zeta 0.7).
// Bounce position, scale and rotation only; opacity and colour use MO.EASE.enter / exit and never overshoot.
MO.ZETA = { none: 1, premium: 0.8, playful: 0.5, cartoon: 0.25 };
MO.dampingRatio = (d, k, m = 1) => d / (2 * Math.sqrt(k * m));
MO.springZ = (t, zeta = MO.ZETA.premium, f = 2) => MO.spring(t, { duration: 1 / f, bounce: 1 - zeta });

MO.float = (t, amp = 6, period = 4, ph = 0) => amp * (0.75 * Math.sin(2 * Math.PI * t / period + ph) + 0.25 * Math.sin(2 * Math.PI * t / (period * 0.53) + ph * 1.7));

MO.invert = (ease, y, iters = 30) => { let a = 0, b = 1; for (let i = 0; i < iters; i++) { const m = (a + b) / 2; if (ease(m) < y) a = m; else b = m; } return (a + b) / 2; };
MO.beat = (n, bpm = 120) => n * 60 / bpm;
MO.onBeat = (barTime, revealP, trDur) => barTime - revealP * trDur;
})();
