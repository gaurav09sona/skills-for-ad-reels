import { Easing, interpolate } from 'remotion';
import { TIMING } from './vox-theme';

/**
 * Motion grammar utilities — contract §1 (12fps cadence) and §5 (easing table).
 * Everything is deterministic: seeded PRNG only, no Math.random.
 */

/** Hard ease-OUT for element entrances (12–20 frames). Reads as designed. */
export const voxEaseOut = Easing.bezier(0.16, 1, 0.3, 1);

/** Camera punch: ease in AND out — a zoom is a gesture with a beginning and an end. */
export const punchEase = Easing.inOut(Easing.cubic);

/** Quantize a frame number to the 12fps boil cadence (§1, §4). */
export const q12 = (frame: number, fps: number): number =>
  Math.floor(frame / (fps / TIMING.boilFps));

/** Deterministic PRNG (mulberry32). Same seed → same sequence, every render. */
export const seededRandom = (seed: number): (() => number) => {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};

/** One deterministic value in [-1, 1] for a given (seed, index). */
export const jitter = (seed: number, index: number): number => {
  const r = seededRandom(seed * 7919 + index * 104729)();
  return r * 2 - 1;
};

/**
 * Element entrance progress: 0→1 over `dur` frames from `startAt`, hard ease-out,
 * clamped. Land, then DEAD STILL (contract: elements never idle-drift).
 */
export const enter = (
  frame: number,
  startAt: number,
  dur: number = TIMING.elementIn,
): number =>
  interpolate(frame, [startAt, startAt + dur], [0, 1], {
    easing: voxEaseOut,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

/**
 * Ambient comp drift (§6b): 1–2% LINEAR scale over the whole hold. Never stops,
 * never eases. Apply to the comp wrapper only — never to landed elements.
 */
export const ambientDrift = (
  frame: number,
  durationInFrames: number,
  pct: number = TIMING.ambientDriftPct,
): number => 1 + (pct / 100) * (frame / Math.max(1, durationInFrames));

/**
 * Punch-in (§5c): scale toward a region, ease in+out, blur peaking at max velocity.
 * Returns { scale, blur, tx, ty } — translate targets the region, not frame center.
 */
export const punchIn = (opts: {
  frame: number;
  fps: number;
  startAt: number;
  fromScale?: number;
  toScale: number;
  /** region center in composition px; defaults to frame center (plain zoom) */
  cx?: number;
  cy?: number;
  width: number;
  height: number;
  durSec?: number;
}) => {
  const {
    frame, fps, startAt, toScale, width, height,
    fromScale = 1, cx = opts.width / 2, cy = opts.height / 2,
    durSec = TIMING.punchSec,
  } = opts;
  const dur = Math.round(durSec * fps);
  const t = interpolate(frame, [startAt, startAt + dur], [0, 1], {
    easing: punchEase,
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const scale = fromScale + (toScale - fromScale) * t;
  // motion blur peaks exactly at peak velocity (t=0.5), absent at both ends
  const blur = Math.sin(Math.PI * Math.min(1, Math.max(0, t))) *
    (frame > startAt && frame < startAt + dur ? 3 : 0);
  const tx = (width / 2 - cx) * (scale - 1);
  const ty = (height / 2 - cy) * (scale - 1);
  return { scale, blur, tx, ty };
};
