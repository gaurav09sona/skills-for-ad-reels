// Shot-plan helpers. You write a film as a list of SHOTS: which set, when it starts, where the camera goes, what the
// set's switches are, and who stands where. These helpers turn that into the Seg list the compositor needs.
import type { CActor, K5, Seg, SetDef, Plan, Sub } from "./types";
import type { HOutfit, HOpts } from "./rig";

export type K4 = [number, number, number, number];
/** camera position: x, y (world px, 960/540 = centre), zoom (1 = the whole 1920x1080 set), roll in degrees */
export const P = (x: number, y: number, z: number, r = 0): K4 => [x, y, z, r];
/** a slow eased move a -> b over len frames with a tiny drift so no shot is ever locked off */
export const mv = (len: number, a: K4, b: K4, seed = 0): K5[] => {
  const d = (i: number) => ((b[i] - a[i]) * 20) / Math.max(len, 1);
  const keys: K5[] = [[-20, a[0] - d(0), a[1] - d(1), a[2] - d(2), a[3] - d(3)], [0, ...a]];
  const n = Math.max(1, Math.round(len / 40));
  for (let i = 1; i < n; i++) { const t = i / n, z = a[2] + (b[2] - a[2]) * t, k = 1 / z;
    keys.push([len * t, a[0] + (b[0] - a[0]) * t + Math.sin(i * 1.7 + seed) * 9 * k, a[1] + (b[1] - a[1]) * t + Math.cos(i * 1.3 + seed * 0.7) * 6 * k,
      z * (1 + 0.006 * Math.sin(i * 1.1 + seed)), a[3] + (b[3] - a[3]) * t + Math.sin(i * 0.9 + seed * 1.3) * 0.35]); }
  return [...keys, [len, ...b], [len + 20, b[0] + d(0), b[1] + d(1), b[2] + d(2), b[3] + d(3)]];
};
const hh = (i: number, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return x - Math.floor(x); };
/** natural blinks: deterministic per character (no Math.random anywhere, so renders never flicker) */
export const blinkAt = (f: number, who: number) => { let s = Math.round(-50 * hh(who, 9));
  for (let n = 0; s <= f && n < 900; n++) { const k = f - s; if (k >= 0 && k < 4) return [0.5, 1, 1, 0.5][k]; s += Math.round(18 + 54 * hh(who * 31 + n, 13)); } return 0; };
/** place a character: slot = cast layer name in the set, (x, y) = where the feet are, h = height in px */
export const act = (slot: string, o: HOutfit, x: number, y: number, h: number, s: Seg, op: HOpts = {}): CActor =>
  ({ slot, o, x, y, h, op: { light: s.light, rim: 0.7, key: s.look.key, look: 0, ...op } });

export type CastFn = (f: number, s: Seg) => CActor[];
export type Shot = { set: string; a: number; from?: K4; to?: K4; ctx?: Record<string, unknown>; cast?: CastFn; grade?: string };
const WIDE = P(960, 540, 1.0), PUSH = P(960, 535, 1.07);

/** shots must be in time order; each ends where the next begins (hard cuts), the last ends at total */
export const buildPlan = (sets: Record<string, SetDef>, shots: Shot[], total: number, audio: [string, number][], subs: Sub[]): Plan => {
  const casts: Record<string, CastFn | undefined> = {};
  const SEGS: Seg[] = shots.map((sh, i) => {
    const d = sets[sh.set]; if (!d) throw new Error(`unknown set "${sh.set}"`);
    const b = i < shots.length - 1 ? shots[i + 1].a : total;
    if (b <= sh.a) throw new Error(`shot ${i} (${sh.set}) has no length`);
    const id = `${i}_${sh.set}`; casts[id] = sh.cast;
    return { id, a: sh.a, b, set: d.set, bg: d.bg, light: d.light, look: d.look, ctx: sh.ctx, grade: sh.grade, keys: mv(b - sh.a, sh.from ?? WIDE, sh.to ?? PUSH, i) };
  });
  return { SEGS, TOTAL: total, AUDIO: audio, SUBS: subs, cast: (s, f) => casts[s.id]?.(f, s) ?? [] };
};

/** Timing file written by scripts/timeline.py from your voiceover: every line with its start frame and word onsets. */
export type Line = { id: string; text: string; src: string; at: number; end: number; words: number[]; wt: string[] };
export type Timing = { fps: number; total: number; lines: Line[]; subs: Sub[] };
/** helpers bound to a timing file: C(id) = cut just before a line starts, W(id, word) = the frame a word is spoken */
export const timingHelpers = (T: Timing) => {
  const L = Object.fromEntries(T.lines.map((l) => [l.id, l]));
  const get = (id: string) => { const l = L[id]; if (!l) throw new Error(`no line ${id}`); return l; };
  const norm = (x: string) => x.toLowerCase().replace(/[^a-z0-9']/g, "");
  return {
    C: (id: string) => Math.max(0, get(id).at - 3),
    E: (id: string) => get(id).end,
    W: (id: string, w: string, k = 0) => { const l = get(id), t = norm(w);
      for (const exact of [true, false]) { let m = 0; for (let i = 0; i < l.wt.length; i++) { const x = norm(l.wt[i]); if (exact ? x === t : x.startsWith(t)) { if (m === k) return l.words[i]; m++; } } }
      throw new Error(`word "${w}" not in ${id}: ${l.text}`); },
    audio: T.lines.map((l) => [l.src, l.at] as [string, number]),
  };
};
